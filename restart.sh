#!/usr/bin/env bash
# Stops, then starts again. Accepts the options of start.sh
# (for example ./restart.sh --skip-install), and --force from stop.sh.
#
# Settings are in app.conf.

set -u
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

STOP_ARGUMENTS=(); START_ARGUMENTS=()
for argument in "$@"; do
  if [ "$argument" = "--force" ]; then STOP_ARGUMENTS+=("$argument"); else START_ARGUMENTS+=("$argument"); fi
done

"$HERE/stop.sh" "${STOP_ARGUMENTS[@]+"${STOP_ARGUMENTS[@]}"}" || exit $?
exec "$HERE/start.sh" "${START_ARGUMENTS[@]+"${START_ARGUMENTS[@]}"}"
