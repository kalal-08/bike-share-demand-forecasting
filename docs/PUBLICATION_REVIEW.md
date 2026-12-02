# GitHub publication preparation

Reviewed 2026-12-02. This is local publication preparation, not a commit, push, deployment or full V2 CI certification. The root README now leads with completed V2 results; the original V1 write-up is preserved in `docs/V1_REFERENCE.md`, with its relative links rebased.

Subsequent owner instruction, 2026-12-02: check status and push the reviewed work. Publication targets the existing `stage/0-admission` branch; `main` is not merged or overwritten by that instruction. The no-staging/no-push statements below describe the earlier preparation checkpoint, not the later authorization. Actual publication is established by the Git commit and remote branch, not by this authorization note. Evidence under `artifacts/v2/` is exempt from text normalization so its recorded local-byte hashes remain checkable after publication.

Owner clarification: retain documentation, planning history and compact factual evidence for publication. The initial blanket exclusions for new V2 artifacts and internal plans were too broad and have been removed. No document was deleted. Publication eligibility is distinct from the final content/rights review before pushing.

## Review coverage

The initial review covered all 587 tracked or untracked Git-visible files: 74 tracked files and 513 new candidates, including 312 research artifacts. The detailed inventory also covers local artifact/plan metadata after exclusions. All 231 candidate Python files parsed successfully. Static local-import resolution found no unresolved internal module candidates. Scripts remain entry points even when they have no importers; absence of an importer is not proof that a file is disposable.

No .NET project or executable file was found among publication candidates. Ignored environments, authentic data/runtime contents and Git history were not scanned. The real `.env` was checked for presence only; its values were not read. A limited high-confidence credential-pattern scan of candidate content found no matches. This is not a guarantee that no secret exists anywhere in repository history.

No files were deleted. V1, V2, accepted data, dependencies, accounting, recovery helpers and local previews remain intact. The root README was revised with explicit preservation of its complete original V1 narrative. Existing modified and untracked work remains unstaged.

## Include and retain

| Material | Treatment |
|---|---|
| V1 source, SQL, tests, figures and existing public prediction output | Preserved; V1 results are labelled separately in the updated README and reference. |
| Root README and `docs/V1_REFERENCE.md` | Current V2 presentation plus preserved complete V1 methods, metrics, charts and setup. |
| `src/v2/`, relevant controllers in `scripts/`, `tests/v2/` and root admission tests | Retain. Imported older helpers and standalone recovery entry points are not deleted. |
| Canonical plan, amendments, ADRs, configuration examples and repository instructions | Retain for scientific/architecture context; historical sections are not fresh execution authority. |
| `docs/superpowers/` historical plans | Retain and keep eligible; do not treat an old approved plan as a new execution grant. |
| Compact reports, historical verdicts, validation receipts, counters and manifests under `artifacts/v2/` | Retain and keep eligible, except explicitly private inputs. Do not discard failure evidence or earlier decisions. |
| `docs/results/V2_RESULTS.md` | New human-readable scope, result and limitation summary. |
| `docs/results/v2_results_receipt.json` | New machine-readable aggregate receipt with exact counts and evidence fingerprints, without private absolute paths or trip rows. |
| Existing Windows V2 environment lock | Retain as historical environment evidence; it is not a proven Linux dependency recipe. |

The V2 summary distinguishes 2,674 historical recorded IDs from 100 forecast IDs, physical source occurrences from eligible trips, and MAE reductions from V1 validation WAPE. It does not claim deployment or successful rebalancing. The accepted July V2 rebalancing outcome is zero transfers and no demonstrated improvement.

## Exclude without deleting local work

Ignore rules cover local environment variants, key files, databases and journals, ZIP archives, root monthly extraction directories, scratch and disposable editor copies (`.bak`, `.tmp`, `.orig`, trailing `~`). Existing exclusions continue to cover raw data, `data/v2/`, the explicit Stage 0 private directory, model binaries, Python caches and generated outputs. `.env.example`, code, tests, all project documentation/history, compact public evidence and the historical V2 lock remain eligible.

Raw source data, full runtime datasets, database/WAL files and executed-copy backups stay local. Their original private manifests and accounting remain protected under local runtime storage; corresponding compact reports and documentary history under `artifacts/v2/` are eligible. A document is not excluded merely because it describes a failure, earlier stage or superseded decision. The compact public receipt alone cannot reproduce the full private experiment. Historical controllers still require the correct inputs and a new bounded authorization; do not run them merely because their source or old grant description is present.

The earlier content scan identified machine-specific paths in some historical evidence. Restoring eligibility does not sanitize those contents. Review private paths, source samples and any rights-sensitive fields before the actual publication; do not modify hash-bound original evidence casually or claim the full working tree is already cleared for upload.

### Existing history remains intact

**31 historical artifact files, besides the retained environment lock, are already tracked and are retained.** Some are referenced by existing source, including the Stage 0 archive-member manifest. They have not been deleted, removed from the index or altered by this preparation. The owner's documentation-first clarification also retains the new compact evidence. Do not blanket-remove the artifact directory or its dependency proofs.

Likewise, ignore rules do not suppress changes to already tracked status/handoff files. Use an explicit publication file list at the later staging step; do not use `git add .` against the entire research workspace. No staging/index mutation is authorized or performed by this review.

## CI changes and actual validation

The previous unrestricted pytest discovery would collect pending V2 tests even though the public dependency file does not provide the full V2 environment. The workflow now names the six existing V1/admission test files explicitly, retaining their checks without silently collecting real experiment controllers. A separate, clearly named V2 job parses Python syntax without imports, native solves, model fitting, external access or data processing.

Local verification of the selected legacy/admission command: **24 passed in 11.53 seconds**. The workflow's V2 syntax command parsed **217 files**; the wider source inventory independently parsed all **231 candidate Python files**. Those passing code checks were not repeated for the subsequent ignore/documentation correction. Current ignore probes check that secrets/databases remain excluded while documentation, historical plans and compact evidence remain eligible. Relative summary links, receipt values, calculation rounding and scoped whitespace were checked.

Full V2 behavioral CI remains **NOT_CONFIGURED**; GitHub-hosted execution and Actions schema validation remain **NOT_VERIFIED**. This review did not install packages, change dependency pins, rerun completed scientific suites, scan authentic trip rows or launch source-processing jobs.

## Next publication step

The README update is complete locally: completed V2 results, evidence links, separate V1/PostgreSQL results, scoped verification and honest rebalancing limitations are included. Before an actual push, review the exact publication diff and the contents/rights of newly included evidence. Only then stage/commit/push the explicitly approved paths. No staging, commit, push or public release has occurred here.

The detailed per-file inventory, hashes, import references and local review results are retained under ignored `data/v2/publication_review_20261202_v1/`; they are intentionally not a public file dump.
