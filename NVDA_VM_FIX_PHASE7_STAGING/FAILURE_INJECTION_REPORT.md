# Failure Injection Report

Phase7: identity attacks A, impersonation B=100, ACK-loss+Worker SIGKILL+Writer restart D=100, Writer restart E=100, pending-before-Writer C=20, simultaneous crash F=25, Writer crash all-pause/recover 4/4.

Retained Phase6 regression: unique Writer 100, four workers 100 rounds/400, cross-version 100, idempotent duplicate 100, ACK loss 100, mid-txn SIGKILL 100, worker crash resend 100, isolation 100, corrupt-one 100, backup 400, socket/illegal, lock/disk-full simulation, stale/gap, strategy signals, guards, normal exit/socket residual/one-worker close.

Real VM/Cell crash, real disk-full, cross-Cell split-brain: NOT VERIFIED.
