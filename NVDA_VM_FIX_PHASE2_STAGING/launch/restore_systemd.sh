#!/bin/bash
# NVDA SYSTEM RECOVERY (hardened): idempotent systemd restore from workspace source of truth.
# SAFETY_GATE=BLOCKED broker_orders=FORBIDDEN. Local simulation only; no broker order path.
# Component ownership: systemd starts ONLY the Supervisor; Supervisor owns/restarts
# Collector + V36/V361/V362/V37A (poll loop, backoff <=30s, flock single-instance).
# This script NEVER starts Collector/Workers directly and never starts a second Supervisor.
# Test overrides (production defaults unchanged): NVDA_RESTORE_DEST, NVDA_RESTORE_SYSTEMCTL,
# NVDA_RESTORE_WAIT_SEC, NVDA_RESTORE_POLL_SEC.
set -Eeuo pipefail
LAUNCH="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(dirname "$LAUNCH")"
DEST="${NVDA_RESTORE_DEST:-/etc/systemd/system}"
SYSTEMCTL="${NVDA_RESTORE_SYSTEMCTL:-systemctl}"
WAIT_SEC="${NVDA_RESTORE_WAIT_SEC:-45}"
POLL_SEC="${NVDA_RESTORE_POLL_SEC:-1}"
DESIRED="$LAUNCH/desired_state.json"
STATE="$ROOT/audit_logs/runtime_state.json"
LOG="$ROOT/audit_logs/recovery.log"
mkdir -p "$ROOT/audit_logs"
exec 9>"$LAUNCH/.restore.lock"
if ! flock -n 9; then echo "restore already running, exit (no restore_done written by this run)"; exit 0; fi
NOW=$(date -u +%FT%TZ); BOOT=$(cat /proc/sys/kernel/random/boot_id)
fail() { # reason exitcode
  echo "$(date -u +%FT%TZ) restore_failed reason=$1 exit=$2" | tee -a "$LOG" >&2
  exit "$2"
}
trap 'fail "ERR line=$LINENO cmd=$BASH_COMMAND" $?' ERR
run_systemctl() { "$SYSTEMCTL" "$@" 9>&-; }  # never leak restore lock fd to children
# desired state must exist and keep safety boundary
[ -f "$DESIRED" ] || fail "desired_state_missing" 3
grep -q '"safety_gate": *"BLOCKED"' "$DESIRED" || fail "safety_gate_not_BLOCKED" 3
grep -q '"broker_orders": *"FORBIDDEN"' "$DESIRED" || fail "broker_orders_not_FORBIDDEN" 3
echo "desired_state: $(cat "$DESIRED")"
# boot_id / GAP record (never backfill)
PREV_BOOT=""; LAST_SEEN=""
if [ -f "$STATE" ]; then
  PREV_BOOT=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1])).get('boot_id',''))" "$STATE" 2>/dev/null || true)
  LAST_SEEN=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1])).get('last_seen_utc',''))" "$STATE" 2>/dev/null || true)
fi
if [ -n "$PREV_BOOT" ] && [ "$PREV_BOOT" != "$BOOT" ]; then
  echo "$NOW CELL_REPLACED prev_boot=$PREV_BOOT boot=$BOOT last_seen=$LAST_SEEN" | tee -a "$LOG"
  echo "$NOW GAP from=$LAST_SEEN to=$NOW data_not_backfilled" | tee -a "$LOG"
fi
# --- component detection (status check only; recovery action noted per case) ---
# Patterns anchored to this ROOT so other checkouts/test copies are not confused.
declare -A PAT=(
 [supervisor]="$ROOT/supervisor/supervisor.py$"
 [collector]="$ROOT/common_market_data/market_collector.py$"
 [V36]="$ROOT/supervisor/worker.py V36$"
 [V361]="$ROOT/supervisor/worker.py V361$"
 [V362]="$ROOT/supervisor/worker.py V362$"
 [V37A]="$ROOT/supervisor/worker.py V37A$"
)
count_of() { { pgrep -f -- "$1" 2>/dev/null || true; } | grep -c . || true; }
pids_of() { pgrep -f -- "$1" 2>/dev/null | tr '\n' ' ' || true; }
declare -A CNT=()
for c in supervisor collector V36 V361 V362 V37A; do
  CNT[$c]=$(count_of "${PAT[$c]}")
  echo "component $c count=${CNT[$c]} pids=$(pids_of "${PAT[$c]}")"
  [ "${CNT[$c]}" -le 1 ] || fail "duplicate_component_$c count=${CNT[$c]} manual_intervention_required_no_kill" 4
done
if [ "${CNT[supervisor]}" -eq 0 ]; then CASE=A_supervisor_missing_systemd_will_start_supervisor
elif [ "${CNT[collector]}" -eq 0 ]; then CASE=B_supervisor_present_collector_missing_supervisor_owns_restart
elif [ "${CNT[V36]}" -eq 0 ] || [ "${CNT[V361]}" -eq 0 ] || [ "${CNT[V362]}" -eq 0 ] || [ "${CNT[V37A]}" -eq 0 ]; then CASE=C_supervisor_present_worker_missing_supervisor_owns_restart
else CASE=D_all_six_present_no_start_no_restart; fi
echo "reconcile_case=$CASE"
# --- SHA256 verify BEFORE any install; any mismatch/missing aborts ---
declare -A SHA=(
 [nvda-experiment.service]=1f344f8f79cfb022e8a554cd9e80ccf636e592c55e05f8cb64b07121b3e899b6
 [nvda-preopen-0915.service]=07d2d947a0becd85d23d6a6ea3ae4e0c22f839e11dfca436339deacddbaaa5d8
 [nvda-preopen-0915.timer]=91e384d571212e05b74bf49b89c945f00892db917d7f95d7933739bdfa9ffa86
 [nvda-preopen-0920.service]=cf37e8f837448cf0569b8b0b79dd20b39bf33788342b43260d2c8b3d84b87d58
 [nvda-preopen-0920.timer]=9b29c1973abab6543e90260550cca74065ea697ccbbe67641521478ded202aa2
 [nvda-preopen-0925.service]=f3837a65533e6d7060b32875d431f54bcc33e8766f85ee00ec23639ae1685e81
 [nvda-preopen-0925.timer]=b9fc57cae4a44c1012073e0ab9140912632f031f9fe73e8197351be1a5448bb4
 [nvda-preopen-0929.service]=d9ae637637181d50c58d66de06239a595010323b7d809a60ec431ec6e8503418
 [nvda-preopen-0929.timer]=0313f4ce0a4d77240401505aa328af4e434042748d5cc004f940d9b785c7abf1
)
for f in "${!SHA[@]}"; do
  [ -f "$LAUNCH/$f" ] || fail "unit_source_missing_$f" 2
  actual=$(sha256sum "$LAUNCH/$f" | cut -d' ' -f1)
  [ "$actual" = "${SHA[$f]}" ] || fail "sha_mismatch_$f expected=${SHA[$f]} actual=$actual not_installing" 2
done
echo "SHA256 verified: 9/9 unit sources OK"
# --- install units; any failure aborts ---
mkdir -p "$DEST" || fail "dest_mkdir_failed_$DEST" 5
for f in "${!SHA[@]}"; do
  if cmp -s "$LAUNCH/$f" "$DEST/$f" 2>/dev/null; then echo "unchanged $f"
  else install -m 0644 "$LAUNCH/$f" "$DEST/$f" || fail "unit_install_failed_$f" 5; echo "installed $f"; fi
  cmp -s "$LAUNCH/$f" "$DEST/$f" || fail "unit_verify_failed_$f" 5
done
# --- systemd: reload/enable/start, every failure aborts ---
run_systemctl daemon-reload || fail "daemon_reload_failed" 6
run_systemctl enable nvda-experiment.service nvda-preopen-0915.timer nvda-preopen-0920.timer nvda-preopen-0925.timer nvda-preopen-0929.timer || fail "systemctl_enable_failed" 6
if [ "${CNT[supervisor]}" -eq 1 ]; then
  # Supervisor already running: starting the service would spawn a second Supervisor
  # (flock would reject it and Restart=always could loop). Never do that.
  if run_systemctl is-active --quiet nvda-experiment.service; then
    echo "service active and supervisor present: no start, no restart"
  else
    fail "supervisor_present_but_service_inactive manual_reconcile_required_not_starting_second_supervisor" 7
  fi
else
  if run_systemctl is-active --quiet nvda-experiment.service; then
    echo "service active but supervisor not yet visible: waiting, not starting again"
  else
    run_systemctl start nvda-experiment.service || fail "systemctl_start_service_failed" 6
    echo "started nvda-experiment.service (systemd->supervisor->collector+workers)"
  fi
fi
run_systemctl start nvda-preopen-0915.timer nvda-preopen-0920.timer nvda-preopen-0925.timer nvda-preopen-0929.timer || fail "systemctl_start_timers_failed" 6
[ "$(run_systemctl is-enabled nvda-experiment.service)" = "enabled" ] || fail "service_not_enabled" 6
run_systemctl is-active --quiet nvda-experiment.service || fail "service_not_active_after_start" 6
# --- wait for Supervisor-owned reconcile of collector/workers; no direct starts here ---
deadline=$(( $(date +%s) + WAIT_SEC ))
while :; do
  missing=""
  for c in supervisor collector V36 V361 V362 V37A; do
    n=$(count_of "${PAT[$c]}")
    [ "$n" -le 1 ] || fail "duplicate_component_${c}_during_wait count=$n" 4
    [ "$n" -eq 1 ] || missing="$missing $c"
  done
  [ -z "$missing" ] && break
  [ "$(date +%s)" -lt "$deadline" ] || fail "components_still_missing_after_${WAIT_SEC}s missing=$missing supervisor_reconcile_did_not_recover" 8
  echo "waiting supervisor reconcile missing=$missing"
  sleep "$POLL_SEC"
done
for c in supervisor collector V36 V361 V362 V37A; do echo "component $c count=1 pids=$(pids_of "${PAT[$c]}")"; done
run_systemctl list-timers 'nvda-preopen-*' --no-pager || fail "list_timers_failed" 6
python3 -c "import json,sys;json.dump({'boot_id':sys.argv[2],'last_seen_utc':sys.argv[3]},open(sys.argv[1],'w'))" "$STATE" "$BOOT" "$NOW" || fail "runtime_state_write_failed" 9
echo "$(date -u +%FT%TZ) restore_done boot=$BOOT case=$CASE" | tee -a "$LOG"
