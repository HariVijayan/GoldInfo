#!/usr/bin/env bash
# Stops what start.sh started.
#
#   ./stop.sh            stop the backend and the frontend
#   ./stop.sh --force    also end whatever else is listening on their ports
#
# Settings (ports, grace period) are in app.conf.

set -u
# shellcheck source=app-common.sh
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/app-common.sh"

FORCE=false
for argument in "$@"; do
  case "$argument" in
    --force) FORCE=true ;;
    -h | --help) sed -n '2,8p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) fail "Unknown option: $argument (try --help)"; exit 2 ;;
  esac
done

# The frontend first: it depends on the backend.
for name in frontend backend; do stop_component "$name"; done

# Something else may still hold a port, for example a server started by hand.
for entry in "frontend:$FRONTEND_PORT" "backend:$BACKEND_PORT"; do
  name="${entry%%:*}"; port="${entry##*:}"
  sleep 0.3
  if port_is_open "$port"; then
    if [ "$FORCE" = true ]; then
      found_listener=false
      for pid in $(listeners_on_port "$port"); do
        found_listener=true
        warn "Ending process $pid that still listens on port $port"
        signal_tree "$pid" KILL
      done
      [ "$found_listener" = true ] || warn "Could not find which process uses port $port (lsof, ss or netstat is needed). End it by hand."
    else
      warn "Port $port ($name) is still in use by a process this script did not start. Use ./stop.sh --force to end it."
    fi
  fi
done

ok "Done"
