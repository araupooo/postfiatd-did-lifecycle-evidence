# CI Evidence Archive

Repository: https://github.com/araupooo/postfiatd-did-lifecycle-evidence
Evidence directory: `evidence/2026-12-23-did-lifecycle/`
Pinned upstream: postfiatorg/postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`

Cited runs executed at commit `5ba676ac4c6eafd2f423a0e14df0e4f2f4cb91b9`
(HEAD before this archive was added). Adding this file triggers a further
`evidence` run at that final commit.

## Evidence workflow run (success)

- Run #2, ID 51201135770: https://github.com/araupooo/postfiatd-did-lifecycle-evidence/actions/runs/51201135770
- Commit `5ba676ac4c6eafd2f423a0e14df0e4f2f4cb91b9`, Success, 14s total / 6s job
- Steps all succeeded: Set up job; checkout; Run harness; Verify upstream
  pin; Verify manifest; Tamper detection; Clean-clone at exact commit;
  Post checkout; Complete job. Run #1 at `7918c73` also Success (9s).

Ordering: manifest check after harness; harness writes only root
`harness-output.json`, evidence files unmodified. Clean-clone re-clones,
checks out exact commit, reruns harness + manifest.

## Tamper-abort run (expected failure)

- Run #1, ID 51201478651: https://github.com/araupooo/postfiatd-did-lifecycle-evidence/actions/runs/51201478651
- Failure (expected), 21s total / 6s job, failing step "Tamper one byte then
  verify manifest (expected to FAIL)"

```
REPORT.md: FAILED
INDEX.md: OK
harness/model.py: OK
scripts/verify-upstream-pin.sh: OK
logs/harness.json: OK
logs/harness.log: OK
sha256sum: WARNING: 1 computed checksum did NOT match
clean-clone-transcript.txt: OK
Error: Process completed with exit code 1.
```

## Mutation

Append `X` to copy of REPORT.md: 12324 -> 12325 bytes.
Expected `b9bcc9980ddccaaf291e2187f83b7e7d0a61d68f45a121068d849500b41fb680`;
altered `f401fe810d72dc8490b8fe3ecd236b3e75fac1f4438da95e7c71e2cbc2d3e815`.
REPORT.md FAILED, six OK, exit 1.

## Harness

38/38 passed, overall_pass true, digest
`57b696cab26de6e2fd48659a32656b2b3ee0b050ba49b7a67e711f5e8f49c60a`.
Logs in `evidence/2026-12-23-did-lifecycle/logs/`.
