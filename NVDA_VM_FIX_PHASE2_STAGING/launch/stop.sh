#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
pid=""
[ -f supervisor/supervisor.pid ] && pid=$(cat supervisor/supervisor.pid 2>/dev/null)
if [ -n "$pid" ] && [ -d "/proc/$pid" ]; then
  kill -TERM "$pid" 2>/dev/null || true
  for i in $(seq 1 30); do [ -d "/proc/$pid" ] || break; sleep 1; done
  if [ -d "/proc/$pid" ]; then echo "FAIL supervisor pid=$pid still running after SIGTERM wait"; exit 1; fi
fi
# Verify children really exited; only ordered SIGTERM fallback, never kill -9 first.
fail=0
for name in V36 V361 V362 V37A collector; do
  f="supervisor/$name.pid"; [ -f "$f" ] || continue; p=$(cat "$f")
  if [ -n "$p" ] && [ -d "/proc/$p" ]; then kill -TERM "$p" 2>/dev/null || true; fi
done
sleep 2
for name in V36 V361 V362 V37A collector supervisor; do
  f="supervisor/$name.pid"; [ -f "$f" ] || continue; p=$(cat "$f")
  if [ -n "$p" ] && [ -d "/proc/$p" ]; then echo "FAIL $name pid=$p still running"; fail=1; else echo "EXITED $name pid=$p"; fi
done
[ "$fail" = 0 ] && echo stopped
exit $fail
