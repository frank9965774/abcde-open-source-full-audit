# Four DB Recovery Report

Four independent SQLite DBs; no shared account and no claim of cross-DB atomicity. Writer serializes requests but each version commits in its own DB transaction.

- One DB corrupt: Writer refuses start/fail-closed; other three integrity ok (Phase6 regression I, 100/100).
- One worker crash: other workers continue (Phase6 O; Phase7 identity/retry tests).
- Writer crash: all workers pause writes, no DB fallback; pending exact requests recover after restart (Phase7 writer-crash test 4/4).
- Recovery: Writer validates schema/account/integrity/safety/fees per DB, converts CLAIMED to RECOVERABLE only where business+COMMITTED atomicity proves non-commit, workers resend exact pending TICKs.
- Backup: SQLite Backup API per DB, SHA256 + integrity; restore drill via Backup API to isolated DB and full-table equality (H 4/4; Phase6 J 100 each). No cross-version restore API. Running DB file copy is not used as backup.
- Formal DB backup/restore and migration: NOT VERIFIED / not performed.
