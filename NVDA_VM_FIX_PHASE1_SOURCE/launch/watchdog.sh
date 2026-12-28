#!/bin/bash
# Idempotent watchdog: revive supervisor after VM/systemd reboot or supervisor death.
cd "$(dirname "$0")/.." || exit 1
pid=""; [ -f supervisor/supervisor.pid ] && pid=$(cat supervisor/supervisor.pid 2>/dev/null)
if [ -n "$pid" ] && [ -d "/proc/$pid" ] && tr '\0' ' ' < "/proc/$pid/cmdline" 2>/dev/null | grep -q "supervisor/supervisor.py"; then
  echo "OK supervisor pid=$pid"; exit 0
fi
echo "$(date -Is) ALERT supervisor dead/missing pid=$pid reviving" >> audit_logs/alerts.log
exec "$(dirname "$0")/start.sh"
