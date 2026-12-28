# Durable Retry Report

Each version has its own worker-owned outbox SQLite ledger (WAL, synchronous=FULL, file+dir fsync after persist). Before sending TICK, worker persists complete original request JSON, event_sequence, idempotency_key, payload_hash, request_id. New business events are blocked while an unconfirmed request exists.

ACK timeout/disconnect/Writer restart marks UNKNOWN and pauses that worker's writes. Recovery resends the exact original TICK (same request_id, sequence, key, payload), never QUERY_REQUEST and never a new UUID. Writer COMMITTED returns stored original result with duplicate=true; CLAIMED/RECOVERABLE safely retries same key. Unresolvable state remains UNKNOWN/manual-review; success/failure is never guessed.

End-to-end fault injection: Writer commits then withholds ACK, Worker SIGKILL, Writer killed/restarted, Worker restarts and resends exact TICK. Verified one order, one fill, one position, one cash change, result dict identical to first committed result. Counts in TEST_REPORT.md (D=100, E=100, F=25, C=20).
