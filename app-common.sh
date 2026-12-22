#!/usr/bin/env bash
# Shared by start.sh, stop.sh and restart.sh. Not meant to be run by itself.
# Everything you may want to change is in app.conf.

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=app.conf
source "$ROOT_DIR/app.conf"

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

absolute_path() {
  case "$1" in
    /* | [A-Za-z]:*) echo "$1" ;;
    *) echo "$ROOT_DIR/$1" ;;
  esac
}

BACKEND_PATH="$(absolute_path "$BACKEND_DIR")"
FRONTEND_PATH="$(absolute_path "$FRONTEND_DIR")"
RUN_PATH="$(absolute_path "$RUN_DIR")"
VENV_PATH="$BACKEND_PATH/$VENV_DIR"

# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------

if [ -t 1 ]; then
  C_RESET=$'\033[0m'; C_RED=$'\033[31m'; C_GREEN=$'\033[32m'; C_YELLOW=$'\033[33m'; C_BLUE=$'\033[34m'; C_BOLD=$'\033[1m'
else
  C_RESET=""; C_RED=""; C_GREEN=""; C_YELLOW=""; C_BLUE=""; C_BOLD=""
fi

say()  { echo "${C_BLUE}==>${C_RESET} $*"; }
ok()   { echo "${C_GREEN} ok${C_RESET} $*"; }
warn() { echo "${C_YELLOW}warn${C_RESET} $*" >&2; }
fail() { echo "${C_RED}fail${C_RESET} $*" >&2; }

# ---------------------------------------------------------------------------
# Platform
# ---------------------------------------------------------------------------

case "$(uname -s 2>/dev/null)" in
  MINGW* | MSYS* | CYGWIN*) IS_WINDOWS=true ;;
  *) IS_WINDOWS=false ;;
esac

# ---------------------------------------------------------------------------
# Ports and servers
# ---------------------------------------------------------------------------

# True when something accepts connections on the port (works in bash everywhere).
port_is_open() {
  (exec 3<>"/dev/tcp/localhost/$1") >/dev/null 2>&1
}

wait_for_http() { # url seconds   (needs curl; without it, wait for the port instead)
  local url="$1" seconds="$2" waited=0
  while [ "$waited" -lt "$seconds" ]; do
    curl -fsS -o /dev/null --max-time 2 "$url" 2>/dev/null && return 0
    sleep 1; waited=$((waited + 1))
  done
  return 1
}

wait_for_port() { # port seconds
  local port="$1" seconds="$2" waited=0
  while [ "$waited" -lt "$seconds" ]; do
    port_is_open "$port" && return 0
    sleep 1; waited=$((waited + 1))
  done
  return 1
}

# ---------------------------------------------------------------------------
# Processes (tracked by pid files in RUN_DIR)
# ---------------------------------------------------------------------------

pid_file() { echo "$RUN_PATH/$1.pid"; }
log_file() { echo "$RUN_PATH/$1.log"; }

read_pid() { [ -f "$(pid_file "$1")" ] && cat "$(pid_file "$1")"; }

process_is_alive() { [ -n "${1:-}" ] && kill -0 "$1" 2>/dev/null; }

component_is_running() { # name
  local pid
  pid="$(read_pid "$1" 2>/dev/null)" || return 1
  process_is_alive "$pid"
}

# Start a command detached from this terminal, in its own process group where
# the platform allows it, so stop.sh can end the whole tree.
start_detached() { # name directory command...
  local name="$1" directory="$2"; shift 2
  mkdir -p "$RUN_PATH"
  : >"$(log_file "$name")"
  (
    cd "$directory" || exit 1
    if command -v setsid >/dev/null 2>&1; then
      setsid nohup "$@" >>"$(log_file "$name")" 2>&1 &
    else
      nohup "$@" >>"$(log_file "$name")" 2>&1 &
    fi
    echo $! >"$(pid_file "$name")"
  )
}

descendants_of() { # pid -> prints child pids, deepest last
  local child
  for child in $(pgrep -P "$1" 2>/dev/null); do
    echo "$child"; descendants_of "$child"
  done
}

windows_pid_of() { ps -p "$1" 2>/dev/null | awk 'NR==2 {print $4}'; }

signal_tree() { # pid signal(TERM|KILL)
  local pid="$1" signal="$2" child
  if $IS_WINDOWS; then
    local winpid; winpid="$(windows_pid_of "$pid")"
    if [ -n "$winpid" ]; then
      if [ "$signal" = "KILL" ]; then taskkill //PID "$winpid" //T //F >/dev/null 2>&1
      else taskkill //PID "$winpid" //T >/dev/null 2>&1; fi
      return
    fi
  fi
  # A process we started with setsid leads its own group: signal the whole group.
  if [ "$(ps -o pgid= -p "$pid" 2>/dev/null | tr -d ' ')" = "$pid" ]; then
    kill "-$signal" -- "-$pid" 2>/dev/null
  fi
  for child in $(descendants_of "$pid"); do kill "-$signal" "$child" 2>/dev/null; done
  kill "-$signal" "$pid" 2>/dev/null
}

stop_component() { # name
  local name="$1" pid waited=0
  pid="$(read_pid "$name" 2>/dev/null)" || { rm -f "$(pid_file "$name")"; return 0; }
  if ! process_is_alive "$pid"; then
    rm -f "$(pid_file "$name")"; warn "$name was not running (stale process id removed)"; return 0
  fi
  say "Stopping $name (process $pid)"
  signal_tree "$pid" TERM
  while process_is_alive "$pid" && [ "$waited" -lt "$STOP_GRACE_SECONDS" ]; do sleep 1; waited=$((waited + 1)); done
  if process_is_alive "$pid"; then
    warn "$name did not stop in ${STOP_GRACE_SECONDS}s, forcing it"
    signal_tree "$pid" KILL; sleep 1
  fi
  rm -f "$(pid_file "$name")"
  ok "$name stopped"
}

# Pids listening on a port, for stop.sh --force. Uses lsof, ss or netstat, or
# on Linux reads /proc directly, so it works on a bare system too.
listeners_on_port() {
  if command -v lsof >/dev/null 2>&1; then lsof -t -iTCP:"$1" -sTCP:LISTEN 2>/dev/null
  elif command -v ss >/dev/null 2>&1; then ss -ltnp "sport = :$1" 2>/dev/null | sed -n 's/.*pid=\([0-9]*\).*/\1/p'
  elif $IS_WINDOWS; then netstat -ano 2>/dev/null | awk -v p=":$1" '$2 ~ p"$" && $4=="LISTENING" {print $5}'
  elif [ -r /proc/net/tcp ]; then
    local hex_port inode descriptor
    hex_port="$(printf '%04X' "$1")"
    for inode in $(awk -v suffix=":$hex_port" '$2 ~ suffix"$" && $4=="0A" {print $10}' /proc/net/tcp /proc/net/tcp6 2>/dev/null); do
      for descriptor in /proc/[0-9]*/fd/*; do
        [ "$(readlink "$descriptor" 2>/dev/null)" = "socket:[$inode]" ] && echo "$descriptor" | cut -d/ -f3
      done
    done | sort -u
  fi
}

# ---------------------------------------------------------------------------
# Fingerprints: skip an install when its inputs have not changed
# ---------------------------------------------------------------------------

fingerprint_of() { # files...
  if command -v sha256sum >/dev/null 2>&1; then cat "$@" 2>/dev/null | sha256sum | cut -d' ' -f1
  elif command -v shasum >/dev/null 2>&1; then cat "$@" 2>/dev/null | shasum -a 256 | cut -d' ' -f1
  else cat "$@" 2>/dev/null | cksum | cut -d' ' -f1; fi
}

install_is_current() { # stamp-name fingerprint
  [ -f "$RUN_PATH/$1.stamp" ] && [ "$(cat "$RUN_PATH/$1.stamp")" = "$2" ]
}

record_install() { mkdir -p "$RUN_PATH"; echo "$2" >"$RUN_PATH/$1.stamp"; }

open_in_browser() {
  if command -v xdg-open >/dev/null 2>&1; then xdg-open "$1" >/dev/null 2>&1 &
  elif command -v open >/dev/null 2>&1; then open "$1" >/dev/null 2>&1 &
  elif $IS_WINDOWS; then start "" "$1" >/dev/null 2>&1 &
  fi
}
