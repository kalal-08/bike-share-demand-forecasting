param([Parameter(Mandatory=$true)][string]$PlanPath,
      [Parameter(Mandatory=$true)][string]$AuthorizationPath,
      [Parameter(Mandatory=$true)][string]$ResultPath,
      [ValidateSet('stage5','stage6')][string]$Stage = 'stage5')
$ErrorActionPreference = 'Stop'
$plan = Get-Content -LiteralPath $PlanPath -Raw | ConvertFrom-Json
$authority = Get-Content -LiteralPath $AuthorizationPath -Raw | ConvertFrom-Json
$repo = Split-Path -Parent $PSScriptRoot
$expectedRoot = [IO.Path]::GetFullPath((Join-Path $repo "data/v2/$Stage"))
if (-not $expectedRoot.Equals($plan.root,[StringComparison]::OrdinalIgnoreCase)) { throw 'Unexpected cleanup root' }
if ($plan.status -ne ('DRY_RUN_APPROVED_AFTER_' + $Stage.ToUpperInvariant() + '_ACCEPTANCE')) { throw 'Cleanup plan not accepted' }
$owned = if ($Stage -eq 'stage6') { '^(batch1_synthetic_v1/tests/)' } else { '^(batch1_synthetic_v1/tests/|batch2_february_v1/test_[^/]+/|batch3_cached_v1/test_[^/]+/)' }

function Assert-ExactOwnedPath([string]$Target) {
    $absolute = [IO.Path]::GetFullPath($Target)
    if (-not $absolute.StartsWith($expectedRoot + [IO.Path]::DirectorySeparatorChar,[StringComparison]::OrdinalIgnoreCase)) {
        throw 'Cleanup target escapes approved stage'
    }
    $relative = [IO.Path]::GetRelativePath($expectedRoot,$absolute).Replace('\','/')
    if ($relative -notmatch $owned) {
        # A directory itself may match without the trailing separator.
        if (($relative + '/') -notmatch $owned) { throw 'Unknown scratch ownership' }
    }
    $current = $absolute
    while ($current) {
        $item = Get-Item -LiteralPath $current -Force
        if (($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) { throw 'Reparse point refused' }
        if ($current.Equals($expectedRoot,[StringComparison]::OrdinalIgnoreCase)) { break }
        $current = Split-Path -Parent $current
    }
    return $absolute
}

function Assert-Resources {
    $elapsed = [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds()/1000.0 - $authority.activated_epoch
    if ($elapsed -ge $authority.max_seconds) { throw 'Closeout clock exhausted' }
    $drive = [IO.DriveInfo]::new([IO.Path]::GetPathRoot($expectedRoot))
    if ($drive.AvailableFreeSpace -lt 10GB) { throw 'Free disk reserve' }
    if ((Get-Process -Id $PID).WorkingSet64 -ge 2GB) { throw 'Cleanup RSS ceiling' }
    $memory = Get-CimInstance Win32_OperatingSystem
    if ([int64]$memory.FreePhysicalMemory * 1024 -lt 512MB) { throw 'Available RAM reserve' }
}

$results = [Collections.Generic.List[object]]::new()
try {
    Assert-Resources
    foreach ($entry in $plan.files) {
        $target = Assert-ExactOwnedPath $entry.path
        $item = Get-Item -LiteralPath $target -Force
        if ($item.PSIsContainer -or $item.Length -ne $entry.bytes) { throw 'Scratch changed since inventory' }
        if ((Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash.ToLowerInvariant() -ne $entry.sha256) { throw 'Scratch hash changed' }
        if (([DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds()/1000.0 - $authority.activated_epoch) -ge $authority.max_seconds) { throw 'Closeout clock exhausted' }
        Remove-Item -LiteralPath $target -Force
        $results.Add([pscustomobject]@{path=$target;bytes=$entry.bytes;status='DELETED'})
    }
    foreach ($directory in $plan.directories) {
        if (Test-Path -LiteralPath $directory) {
            $target = Assert-ExactOwnedPath $directory
            if (@(Get-ChildItem -LiteralPath $target -Force).Count -eq 0) { Remove-Item -LiteralPath $target -Force }
        }
    }
    Assert-Resources
} finally {
    [pscustomobject]@{items=$results.ToArray();bytes_freed=($results | Measure-Object bytes -Sum).Sum;count=$results.Count} |
        ConvertTo-Json -Depth 6 | Set-Content -LiteralPath $ResultPath -Encoding utf8
}
