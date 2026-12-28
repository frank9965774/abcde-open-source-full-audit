# Identity Isolation Report

## Design
- Writer UID/GID 61001/61001. Workers: V36 61011, V361 61012, V362 61013, V37A 61014 (UID=GID per version).
- Numeric IDs need no passwd entry. Privileged launcher drops irreversibly via setgroups/setgid/setuid before worker code runs; WorkerClient spawns a fresh dropped-identity helper per IPC request when launcher is root (no fork from threaded launcher; initial fork design deadlocked under threaded concurrency and was replaced). Production should use long-lived dropped worker processes, not one-shot spawns.
- Writer primary UID/GID 61001; supplementary worker GIDs only so it can chgrp each socket to that worker group.
- DB dirs 0700 writer-owned; DB files 0600 writer-owned. Workers cannot append or open SQLite write connections to any of four DBs (test A evidence).
- Runtime dir 0711 writer-owned. Per-version sockets V36.sock etc: owner writer, group that worker, mode 0660. A worker can connect only its own socket.
- Writer checks endpoint version and SO_PEERCRED peer UID exactly equals mapped worker UID; claimed worker_id/version_id alone prove nothing. Impersonation rejected 100/100 (test B) plus endpoint attacks in test A.
- Outbox dirs 0700 owned by respective worker; outbox DB 0600.

## Limits / NOT VERIFIED
- Formal deployment BLOCKED: formal supervisor/workers were not changed. Production needs systemd User=/Group=/SupplementaryGroups= or equivalent privileged launcher, plus unit hardening review.
- Root/CAP_DAC_OVERRIDE bypass is inherent and not denied.
- No cgroup CPU/memory/IO isolation, seccomp, Landlock, or mount namespace was deployed; resource-exhaustion isolation NOT VERIFIED.
- Numeric UID allocation collision with future platform users must be governed before deployment.
