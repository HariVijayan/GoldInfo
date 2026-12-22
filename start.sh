#!/usr/bin/env bash
# Starts the backend and the frontend.
#
#   ./start.sh                 install what is needed, then start both
#   ./start.sh --skip-install  start without installing anything
#   ./start.sh --force-install reinstall the requirements even if unchanged
#   ./start.sh --no-backend    start only the frontend
#   ./start.sh --no-frontend   start only the backend
#   ./start.sh --follow        afterwards, show the logs live (Ctrl+C leaves the servers running)
#   ./start.sh --status        show what is running and exit
#
# Settings (folders, ports, commands, timeouts) are in app.conf.

set -u
# shellcheck source=app-common.sh
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/app-common.sh"

SKIP_INSTALL=false; FORCE_INSTALL=false; FOLLOW=false; SHOW_STATUS=false

for argument in "$@"; do
  case "$argument" in
    --skip-install) SKIP_INSTALL=true ;;
    --force-install) FORCE_INSTALL=true ;;
    --no-backend) START_BACKEND=false ;;
    --no-frontend) START_FRONTEND=false ;;
    --follow | -f) FOLLOW=true ;;
    --status) SHOW_STATUS=true ;;
    -h | --help) sed -n '2,12p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) fail "Unknown option: $argument (try --help)"; exit 2 ;;
  esac
done

BACKEND_URL="http://$BACKEND_HOST:$BACKEND_PORT"
FRONTEND_URL="http://localhost:$FRONTEND_PORT"
STARTED_NOW=()

show_status() {
  local name port url
  for name in backend frontend; do
    if [ "$name" = backend ]; then port="$BACKEND_PORT"; url="$BACKEND_URL"; else port="$FRONTEND_PORT"; url="$FRONTEND_URL"; fi
    if component_is_running "$name"; then
      ok "$name is running (process $(read_pid "$name"), $url)"
    elif port_is_open "$port"; then
      warn "$name is not ours, but something is listening on port $port"
    else
      echo "    $name is not running"
    fi
  done
}

# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

find_python() {
  local candidate
  for candidate in ${PYTHON_COMMAND:+"$PYTHON_COMMAND"} python3 python; do
    if command -v "$candidate" >/dev/null 2>&1 && "$candidate" -c 'import sys' >/dev/null 2>&1; then
      echo "$candidate"; return 0
    fi
  done
  return 1
}

check_python() {
  SYSTEM_PYTHON="$(find_python)" || { fail "Python was not found. Install Python $MINIMUM_PYTHON or newer, or set PYTHON_COMMAND in app.conf."; return 1; }
  if [ -n "$MINIMUM_PYTHON" ]; then
    local major="${MINIMUM_PYTHON%%.*}" minor="${MINIMUM_PYTHON#*.}"
    "$SYSTEM_PYTHON" -c "import sys; sys.exit(0 if sys.version_info >= ($major, $minor) else 1)" \
      || { fail "$SYSTEM_PYTHON is $("$SYSTEM_PYTHON" -c 'import sys; print(sys.version.split()[0])'); this project needs Python $MINIMUM_PYTHON or newer."; return 1; }
  fi
  ok "Python: $("$SYSTEM_PYTHON" --version 2>&1)"
}

check_node() {
  command -v node >/dev/null 2>&1 && command -v npm >/dev/null 2>&1 \
    || { fail "Node.js and npm were not found. Install Node.js $MINIMUM_NODE_MAJOR or newer."; return 1; }
  local major; major="$(node -p 'process.versions.node.split(".")[0]' 2>/dev/null)"
  if [ -n "$MINIMUM_NODE_MAJOR" ] && [ "${major:-0}" -lt "$MINIMUM_NODE_MAJOR" ]; then
    fail "Node.js $(node --version) is too old; this project needs Node.js $MINIMUM_NODE_MAJOR or newer."; return 1
  fi
  ok "Node: $(node --version), npm $(npm --version)"
}

check_port_is_free() { # name port
  if port_is_open "$2"; then
    fail "Port $2 is already in use by something else, so the $1 cannot start. Free the port or change it in app.conf."
    return 1
  fi
}

# ---------------------------------------------------------------------------
# Backend
# ---------------------------------------------------------------------------

prepare_backend() {
  [ -d "$BACKEND_PATH" ] || { fail "Backend folder not found: $BACKEND_PATH"; return 1; }
  check_python || return 1

  BACKEND_PYTHON="$SYSTEM_PYTHON"
  if [ "$USE_VENV" = true ]; then
    if [ -x "$VENV_PATH/bin/python" ]; then BACKEND_PYTHON="$VENV_PATH/bin/python"
    elif [ -x "$VENV_PATH/Scripts/python.exe" ]; then BACKEND_PYTHON="$VENV_PATH/Scripts/python.exe"
    else
      say "Creating the Python virtual environment in $VENV_PATH"
      "$SYSTEM_PYTHON" -m venv "$VENV_PATH" || { fail "Could not create the virtual environment."; return 1; }
      if [ -x "$VENV_PATH/bin/python" ]; then BACKEND_PYTHON="$VENV_PATH/bin/python"; else BACKEND_PYTHON="$VENV_PATH/Scripts/python.exe"; fi
    fi
  fi

  [ "$INSTALL_BACKEND_REQUIREMENTS" = true ] && [ "$SKIP_INSTALL" = false ] || { say "Skipping the backend install"; return 0; }

  local requirements="$BACKEND_PATH/$BACKEND_REQUIREMENTS_FILE" fingerprint
  [ -f "$requirements" ] || { fail "Requirements file not found: $requirements"; return 1; }
  fingerprint="$(fingerprint_of "$requirements")-$BACKEND_PYTHON"
  if [ "$FORCE_INSTALL" = false ] && install_is_current backend "$fingerprint"; then
    ok "Backend requirements are already installed (unchanged)"; return 0
  fi
  say "Installing the backend requirements ($BACKEND_REQUIREMENTS_FILE)"
  "$BACKEND_PYTHON" -m pip install --disable-pip-version-check -r "$requirements" \
    || { fail "pip install failed. See the messages above. If it says 'externally-managed-environment', set USE_VENV=true in app.conf."; return 1; }
  record_install backend "$fingerprint"
  ok "Backend requirements installed"
}

start_backend() {
  component_is_running backend && { ok "backend is already running ($BACKEND_URL)"; return 0; }
  check_port_is_free backend "$BACKEND_PORT" || return 1
  prepare_backend || return 1

  local command=("$BACKEND_PYTHON" -m uvicorn "$BACKEND_APP" --host "$BACKEND_HOST" --port "$BACKEND_PORT")
  [ "$BACKEND_RELOAD" = true ] && command+=(--reload)

  say "Starting the backend: ${command[*]}"
  start_detached backend "$BACKEND_PATH" "${command[@]}"
  STARTED_NOW+=(backend)

  if command -v curl >/dev/null 2>&1; then
    wait_for_http "$BACKEND_URL/api/health" "$WAIT_FOR_READY_SECONDS" && BACKEND_READY=true || BACKEND_READY=false
  else
    wait_for_port "$BACKEND_PORT" "$WAIT_FOR_READY_SECONDS" && BACKEND_READY=true || BACKEND_READY=false
  fi
  if [ "$BACKEND_READY" = true ] && component_is_running backend; then ok "Backend is ready: $BACKEND_URL"; return 0; fi
  fail "The backend did not become ready. Last lines of $(log_file backend):"; tail -n 15 "$(log_file backend)" >&2
  return 1
}

# ---------------------------------------------------------------------------
# Frontend
# ---------------------------------------------------------------------------

prepare_frontend() {
  [ -d "$FRONTEND_PATH" ] || { fail "Frontend folder not found: $FRONTEND_PATH"; return 1; }
  check_node || return 1

  [ "$INSTALL_FRONTEND_REQUIREMENTS" = true ] && [ "$SKIP_INSTALL" = false ] || { say "Skipping the frontend install"; return 0; }

  local fingerprint
  fingerprint="$(fingerprint_of "$FRONTEND_PATH/package.json" "$FRONTEND_PATH/package-lock.json")"
  if [ "$FORCE_INSTALL" = false ] && [ -d "$FRONTEND_PATH/node_modules" ] && install_is_current frontend "$fingerprint"; then
    ok "Frontend packages are already installed (unchanged)"; return 0
  fi
  say "Installing the frontend packages: $FRONTEND_INSTALL_COMMAND (exact versions from package-lock.json)"
  if ! (cd "$FRONTEND_PATH" && eval "$FRONTEND_INSTALL_COMMAND"); then
    warn "'$FRONTEND_INSTALL_COMMAND' failed (often a package.json and package-lock.json out of step). Trying npm install."
    (cd "$FRONTEND_PATH" && npm install) || { fail "npm install failed. See the messages above."; return 1; }
  fi
  record_install frontend "$(fingerprint_of "$FRONTEND_PATH/package.json" "$FRONTEND_PATH/package-lock.json")"
  ok "Frontend packages installed"
}

start_frontend() {
  component_is_running frontend && { ok "frontend is already running ($FRONTEND_URL)"; return 0; }
  check_port_is_free frontend "$FRONTEND_PORT" || return 1
  prepare_frontend || return 1

  say "Starting the frontend: $FRONTEND_START_COMMAND"
  # --strictPort makes the dev server fail instead of silently moving to another port.
  start_detached frontend "$FRONTEND_PATH" bash -c "$FRONTEND_START_COMMAND -- --port $FRONTEND_PORT --strictPort"
  STARTED_NOW+=(frontend)

  if wait_for_port "$FRONTEND_PORT" "$WAIT_FOR_READY_SECONDS" && component_is_running frontend; then
    ok "Frontend is ready: $FRONTEND_URL"; return 0
  fi
  fail "The frontend did not become ready. Last lines of $(log_file frontend):"; tail -n 15 "$(log_file frontend)" >&2
  return 1
}

# ---------------------------------------------------------------------------
# Go
# ---------------------------------------------------------------------------

if [ "$SHOW_STATUS" = true ]; then show_status; exit 0; fi

[ "$START_BACKEND" = true ] || [ "$START_FRONTEND" = true ] || { fail "Nothing to start (both are off)."; exit 2; }

if [ "$START_BACKEND" = true ] && ! start_backend; then
  for name in "${STARTED_NOW[@]}"; do stop_component "$name"; done
  exit 1
fi
if [ "$START_FRONTEND" = true ] && ! start_frontend; then
  fail "Stopping what was started, so nothing is left half running."
  for name in "${STARTED_NOW[@]}"; do stop_component "$name"; done
  exit 1
fi

# The AI Overview needs Ollama. It is optional, so this is only a hint.
if [ "$START_BACKEND" = true ] && ! port_is_open 11434; then
  warn "Ollama does not seem to be running (port 11434). Everything works, but the AI Overview will be unavailable until it is started."
fi

echo
ok "${C_BOLD}Running.${C_RESET}"
[ "$START_FRONTEND" = true ] && echo "    App:      $FRONTEND_URL"
[ "$START_BACKEND" = true ] && echo "    API:      $BACKEND_URL   (docs: $BACKEND_URL/docs)"
echo "    Logs:     $RUN_PATH/*.log   (system log: $BACKEND_PATH/logs/systemlog.txt)"
echo "    Stop:     ./stop.sh        Restart: ./restart.sh        Status: ./start.sh --status"

[ "$OPEN_BROWSER" = true ] && [ "$START_FRONTEND" = true ] && open_in_browser "$FRONTEND_URL"

if [ "$FOLLOW" = true ]; then
  echo; say "Following the logs. Ctrl+C stops following; the servers keep running."
  tail -n 0 -F "$(log_file backend)" "$(log_file frontend)" 2>/dev/null
fi
