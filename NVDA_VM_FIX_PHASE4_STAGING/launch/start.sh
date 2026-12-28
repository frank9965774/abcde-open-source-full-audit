#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
pid=""
[ -f supervisor/supervisor.pid ] && pid=$(cat supervisor/supervisor.pid 2>/dev/null)
if [ -n "$pid" ] && [ -d "/proc/$pid" ] && tr '\0' ' ' < "/proc/$pid/cmdline" 2>/dev/null | grep -q "supervisor/supervisor.py"; then
  echo "ALREADY_RUNNING supervisor pid=$pid (no second supervisor started)"; cat supervisor/*.pid; exit 0
fi
nohup python3 supervisor/supervisor.py >> audit_logs/supervisor.out 2>&1 &
echo $! > supervisor/supervisor.pid
sleep 3; cat supervisor/*.pid
