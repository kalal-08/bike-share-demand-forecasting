param(
    [Parameter(Mandatory=$true)][string]$Plan,
    [Parameter(Mandatory=$true)][string]$ExpectedPlanSha256,
    [switch]$DryRun
)
$ErrorActionPreference = 'Stop'
$repo = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..'))
$work = Join-Path $repo 'data\v2\stage2\full_stage_20261101_v3'
$planPath = [IO.Path]::GetFullPath($Plan)
if ((Get-FileHash -LiteralPath $planPath -Algorithm SHA256).Hash.ToLowerInvariant() -ne $ExpectedPlanSha256) { throw 'Cleanup plan hash differs' }
$inventory = Get-Content -LiteralPath $planPath -Raw | ConvertFrom-Json
$gate = Get-Content -LiteralPath (Join-Path $work 'stage2_admission_validation.json') -Raw | ConvertFrom-Json
if ($gate.status -ne 'PASS_RESEARCH_SCOPE' -or @($gate.gates.PSObject.Properties | Where-Object { $_.Value -ne $true }).Count) { throw 'Stage 2 admission is not complete' }
$manifestPath = Join-Path $work 'accepted\manifest.json'
if ((Get-FileHash -LiteralPath $manifestPath -Algorithm SHA256).Hash.ToLowerInvariant() -ne $inventory.accepted_manifest.sha256) { throw 'Accepted manifest changed' }
$allowed = @(
    (Join-Path $repo 'data\v2\stage2\full_stage_20261031_v1'),
    (Join-Path $repo 'data\v2\stage2\full_stage_20261101_v2'),
    (Join-Path $work 'training'),
    (Join-Path $work 'failed_source_202410_attempt1'),
    (Join-Path $work 'failed_source_202410_attempt2'),
    (Join-Path $work 'failed_labels_202606_attempt4')
)
if ($inventory.allowed_roots.Count -ne $allowed.Count) { throw 'Cleanup ownership roots differ' }
foreach ($directory in $inventory.allowed_roots) { if ($allowed -notcontains [IO.Path]::GetFullPath($directory)) { throw 'Unapproved ownership root' } }
$protected = New-Object 'System.Collections.Generic.HashSet[string]' ([StringComparer]::OrdinalIgnoreCase)
foreach ($item in $inventory.protected) { [void]$protected.Add([IO.Path]::GetFullPath($item.path)) }
$manifest = Get-Content -LiteralPath $manifestPath -Raw | ConvertFrom-Json
foreach ($item in $manifest.outputs.PSObject.Properties) { [void]$protected.Add([IO.Path]::GetFullPath($item.Value.path)) }
[void]$protected.Add([IO.Path]::GetFullPath($manifest.lineage.quality_ledger.path))

function Assert-SafePath([string]$path,[string]$owner) {
    $full = [IO.Path]::GetFullPath($path)
    $base = [IO.Path]::GetFullPath($owner)
    if ($allowed -notcontains $base -or -not $full.StartsWith($base + [IO.Path]::DirectorySeparatorChar,[StringComparison]::OrdinalIgnoreCase)) { throw "Path escapes its approved owner: $full" }
    if ($protected.Contains($full)) { throw "Protected reader dependency: $full" }
    $part = $full
    while ($part -and $part.StartsWith($repo,[StringComparison]::OrdinalIgnoreCase)) {
        if (Test-Path -LiteralPath $part) {
            if ((Get-Item -LiteralPath $part -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) { throw "Reparse point: $part" }
        }
        if ($part -eq $repo) { break }
        $part = [IO.Path]::GetDirectoryName($part)
    }
    return $full
}

function Assert-Identity($row) {
    $path = Assert-SafePath $row.path $row.owner_root
    if ([IO.Path]::GetExtension($path) -ne '.parquet') { throw 'Only exact Parquet bulk is admitted' }
    $info = Get-Item -LiteralPath $path -Force
    if ($info.PSIsContainer -or $info.Length -ne [long]$row.bytes) { throw "Object type/size changed: $path" }
    $unixNs = ([long]$info.LastWriteTimeUtc.Ticks - 621355968000000000L) * 100L
    if ($unixNs -ne [long]$row.mtime_ns) { throw "Modification time changed: $path" }
    return $path
}

foreach ($row in $inventory.files) { [void](Assert-Identity $row) }
if ($DryRun) {
    @{status='PASS_CLEANUP_DRY_RUN';files=$inventory.total_files;bytes=$inventory.total_bytes;deleted_files=0} | ConvertTo-Json -Compress
    return
}
$authorityPath = Join-Path $work 'cleanup_authorization.json'
$authority = Get-Content -LiteralPath $authorityPath -Raw | ConvertFrom-Json
if ($authority.plan_sha256 -ne $ExpectedPlanSha256 -or $authority.status -ne 'OWNER_APPROVED_POSTPASS_CLEANUP') { throw 'Cleanup execution authority differs' }
foreach ($name in @('writer.lock','gate_verification.lock','cleanup.lock')) {
    if (Test-Path -LiteralPath (Join-Path $work $name)) { throw "An active or unresolved lease exists: $name" }
}
foreach ($base in $allowed) {
    foreach ($name in @('writer.lock','worker.lock')) {
        if (Test-Path -LiteralPath (Join-Path $base $name)) { throw 'An unresolved target worker lease exists' }
    }
}
$lockPath = Join-Path $work 'cleanup.lock'
$lease = New-Object IO.FileStream($lockPath,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
$lease.Dispose()
$journalPath = Join-Path $work 'cleanup_events.jsonl'
$journal = New-Object IO.FileStream($journalPath,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
$encoding = New-Object Text.UTF8Encoding($false)
$started = [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds()/1000.0
$deleted = 0L; $deletedBytes = 0L; $hashed = 0L; $peak = 0L; $minimumFree = [long]::MaxValue
$status = 'BLOCKED'; $failure = $null
function Write-Event($event) {
    $line = ($event | ConvertTo-Json -Compress -Depth 8) + "`n"
    $bytes = $encoding.GetBytes($line)
    $journal.Write($bytes,0,$bytes.Length)
    $journal.Flush($true)
}
function Assert-Resources {
    $elapsed = [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds()/1000.0 - [double]$authority.created_epoch
    if ($elapsed -ge [double]$authority.execution_seconds) { throw 'Cleanup runtime ceiling' }
    $process = [Diagnostics.Process]::GetCurrentProcess();$process.Refresh()
    $script:peak = [Math]::Max($script:peak,$process.PeakWorkingSet64)
    if ($process.PeakWorkingSet64 -ge 2147483648L-16777216L) { throw 'Cleanup RSS ceiling' }
    $drive = New-Object IO.DriveInfo([IO.Path]::GetPathRoot($work))
    $script:minimumFree = [Math]::Min($script:minimumFree,$drive.AvailableFreeSpace)
    if ($drive.AvailableFreeSpace -lt 10737418240L+16777216L) { throw 'Cleanup free-space reserve' }
    $os = Get-CimInstance Win32_OperatingSystem
    if ([long]$os.FreePhysicalMemory*1024L -lt 536870912L) { throw 'Cleanup available-RAM reserve' }
}
try {
    Assert-Resources
    foreach ($row in $inventory.files) {
        if ($deleted % 32 -eq 0) { Assert-Resources }
        $path = Assert-Identity $row
        if ([long]$authority.base_hash_bytes + $hashed + [long]$row.bytes -gt [long]$authority.aggregate_hash_ceiling) { throw 'Aggregate authentication allowance exhausted' }
        # Exclusive read confirms no reader owns the object while its retirement hash is captured.
        $stream = [IO.File]::Open($path,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::None)
        $sha = [Security.Cryptography.SHA256]::Create()
        try { $hash = ([BitConverter]::ToString($sha.ComputeHash($stream))).Replace('-','').ToLowerInvariant() }
        finally { $sha.Dispose();$stream.Dispose() }
        $hashed += [long]$row.bytes
        [void](Assert-Identity $row)
        Write-Event @{status='DELETE_INTENT';path=$path;bytes=[long]$row.bytes;sha256=$hash;observed_epoch=[DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds()/1000.0}
        Remove-Item -LiteralPath $path -Force -ErrorAction Stop
        $deleted++;$deletedBytes += [long]$row.bytes
        Write-Event @{status='DELETED';path=$path;deleted_bytes=[long]$row.bytes;sha256=$hash;observed_epoch=[DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds()/1000.0}
    }
    Assert-Resources
    $status='PASS_EXACT_FILE_RETIREMENT'
} catch {
    $failure=$_.Exception.Message
    Write-Event @{status='STOPPED';reason=$failure;deleted_files=$deleted;deleted_bytes=$deletedBytes}
} finally {
    $journal.Dispose()
    $result=@{status=$status;deleted_files=$deleted;deleted_bytes=$deletedBytes;cleanup_hash_bytes=$hashed;
        aggregate_hash_bytes=[long]$authority.base_hash_bytes+$hashed;peak_rss_bytes=$peak;minimum_free_bytes=$minimumFree;
        elapsed_seconds=[DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds()/1000.0-$started;failure=$failure;plan_sha256=$ExpectedPlanSha256}
    $result | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $work 'cleanup_deletion_result.json') -Encoding UTF8
    if ($status -eq 'PASS_EXACT_FILE_RETIREMENT') { Remove-Item -LiteralPath $lockPath -ErrorAction Stop }
}
$result | ConvertTo-Json -Compress
if ($status -ne 'PASS_EXACT_FILE_RETIREMENT') { throw $failure }
