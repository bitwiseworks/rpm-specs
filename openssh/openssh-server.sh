#!/@unixroot/usr/bin/sh
# Control the OpenSSH listener; stop-all also terminates its connections.

set -ef

SSHD=/@unixroot/usr/sbin/sshd.exe
PSTAT=/@system_root/pstat
GAWK=/@unixroot/usr/bin/gawk
INETWAIT=inetwait
WAIT_SECONDS=10

PIDFILE=/@unixroot/var/run/sshd.pid
LOGFILE=/@unixroot/var/log/sshd.log

pause_on_error()
{
  status=$1
  trap - 0
  if [ "$status" != 0 ] && [ "$status" != 3 ] && [ -t 0 ] && [ -t 2 ]; then
    printf '%s\n' 'Press Enter to continue...' >&2
    IFS= read -r _ || :
  fi
  exit "$status"
}
trap 'pause_on_error "$?"' 0

SSHD_REALPATH=$(realpath2 "$SSHD") || SSHD_REALPATH=
[ -n "$SSHD_REALPATH" ] || {
  echo "Unable to resolve the sshd executable path." >&2
  exit 1
}

read_pid()
{
  pid=
  [ -r "$PIDFILE" ] || return 1
  IFS= read -r pid < "$PIDFILE" || [ -n "$pid" ] || return 1
  case $pid in
    ''|*[!0-9]*|0*) return 1 ;;
  esac
  [ "$pid" != 1 ]
}

is_running()
{
  read_pid && kill -0 "$pid" 2>/dev/null || return 1
  # Validate the process identity
  pid_hex=$(printf '%04X' "$pid") || return 1
  process=$("$PSTAT" "/p:$pid_hex") || {
    echo "Unable to query sshd process with $PSTAT." >&2
    # Exit as is_running result is unreliable now
    exit 1
  }
  # shellcheck disable=SC2016
  printf '%s\n' "$process" | sshd_path="$SSHD_REALPATH" "$GAWK" -v pid_hex="$pid_hex" '
    toupper($1) == pid_hex && $2 ~ /^[[:xdigit:]]+$/ &&
      $3 ~ /^[[:xdigit:]]+$/ && toupper($4) == toupper(ENVIRON["sshd_path"]) {
      matched = 1
      exit
    }
    END { exit (matched ? 0 : 1) }
  '
}

start_server()
{
  if is_running; then
    echo "sshd is already running (PID $pid)."
    return 0
  fi
  # Make sure PIDFILE dir exists
  mkdir -p "${PIDFILE%/*}" || return 1
  # Check config
  config=$("$SSHD" -T) || return 1
  pidfile=$(printf '%s\n' "$config" | "$GAWK" '/^pidfile / { sub(/^pidfile /, ""); print; exit }')
  case $pidfile in
    "$PIDFILE")
      ;;
    ''|none)
      echo "sshd configuration does not specify a usable PID file." >&2
      exit 1
      ;;
    *)
      echo "Configured sshd PID file mismatch: $pidfile" >&2
      exit 1
      ;;
  esac
  # Make sure TCP/IP is up
  "$INETWAIT" || {
    echo "Unable wait until the TCP/IP stack is up with $INETWAIT." >&2
    return 1
  }
  log_opts=
  if [ "$log" != "none" ]; then
    mkdir -p "${LOGFILE%/*}" || return 1
    log_opts=" -E $LOGFILE"
    [ -n "$log" ] && log_opts="$log_opts -o LogLevel=$log"
    echo "Logging to $LOGFILE${log:+ ($log)}"
  fi
  # Detach the server
  # shellcheck disable=SC2086
  output=$(cmd /c detach "$SSHD_REALPATH"$log_opts 2>&1) || {
    echo "$output" >&2
    return 1
  }
  count=0
  while [ "$count" -lt "$WAIT_SECONDS" ]; do
    sleep 1
    if is_running; then
      echo "sshd started (PID $pid)."
      return 0
    fi
    count=$((count + 1))
  done
  echo "sshd failed to start in $WAIT_SECONDS s: no running PID in PID file." >&2
  return 1
}

stop_server()
{
  if ! is_running; then
    echo "sshd is not running."
    return 0
  fi
  echo "sshd is running (PID $pid)."
  connections=$(get_active_connections) || exit 1
  # shellcheck disable=SC2086
  show_active_connections $connections
  stopped_pid=$pid
  kill -TERM "$stopped_pid" || return 1
  count=0
  while kill -0 "$stopped_pid" 2>/dev/null; do
    if [ "$count" -ge "$WAIT_SECONDS" ]; then
      echo "sshd did not stop within $WAIT_SECONDS seconds (PID $stopped_pid)." >&2
      return 1
    fi
    sleep 1
    count=$((count + 1))
  done
  [ -n "$connections" ] && connections="; active connections may remain"
  echo "sshd stopped$connections."
}

# Return one connection per line: root PID followed by descendant SSHD PIDs,
# separated by colons. Every process must match the server executable path.
get_active_connections()
{
  listener_pid=$pid
  processes=$("$PSTAT" /c) || {
    echo "Unable to query active connections with $PSTAT." >&2
    return 1
  }
  # Pass the path through the environment so awk preserves OS/2 backslashes.
  # shellcheck disable=SC2016
  printf '%s\n' "$processes" | sshd_path="$SSHD_REALPATH" "$GAWK" -v listener="$listener_pid" '
    BEGIN { executable = toupper(ENVIRON["sshd_path"]) }
    function hex(value, result, i) {
      value = toupper(value)
      result = 0
      for (i = 1; i <= length(value); i++)
        result = result * 16 + index("0123456789ABCDEF", substr(value, i, 1)) - 1
      return result
    }
    # Ignore headers until the process table starts, then stop at its end.
    /^[[:space:]]*$/ {
      if (in_processes)
        exit
      next
    }
    # Thread continuation lines are indented further than process rows.
    !/^ [[:xdigit:]]+[[:space:]]/ { next }
    {
      in_processes = 1
      if (toupper($4) != executable)
        next
      process_pid = hex($1)
      parent_pid = hex($2)
      if (seen[process_pid]++)
        next
      if (parent_pid == listener)
        roots[++root_count] = process_pid
      if (last_child[parent_pid])
        next_sibling[last_child[parent_pid]] = process_pid
      else
        first_child[parent_pid] = process_pid
      last_child[parent_pid] = process_pid
    }
    function descendants(parent, child) {
      for (child = first_child[parent]; child; child = next_sibling[child]) {
        if (visited[child]++)
          continue
        printf ":%d", child
        descendants(child)
      }
    }
    END {
      for (i = 1; i <= root_count; i++) {
        visited[roots[i]] = 1
        printf "%d", roots[i]
        descendants(roots[i])
        printf "\n"
      }
    }
  '
}

show_active_connections()
{
  active=0
  pid_list=
  separator=
  for connection in "$@"; do
    pid_list="$pid_list$separator$connection"
    separator=", "
    active=$((active + 1))
  done
  if [ "$active" -gt 0 ]; then
    [ "$active" -eq 1 ] && plural= || plural="s"
    printf '%s active connection%s (PID %s).\n' "$active" "$plural" "$pid_list"
  else
    echo "No active connections."
  fi
}


stop_all()
{
  stop_server || return 1
  processes=$("$PSTAT" /c) || {
    echo "Unable to query remaining sshd processes with $PSTAT." >&2
    return 1
  }
  # shellcheck disable=SC2016
  remaining_pids=$(printf '%s\n' "$processes" | sshd_path="$SSHD_REALPATH" "$GAWK" '
    BEGIN { executable = toupper(ENVIRON["sshd_path"]) }
    /^[[:space:]]*$/ {
      if (in_processes)
        exit
      next
    }
    !/^ [[:xdigit:]]+[[:space:]]/ { next }
    {
      in_processes = 1
      if (toupper($4) != executable)
        next
      value = toupper($1)
      process_pid = 0
      for (i = 1; i <= length(value); i++)
        process_pid = process_pid * 16 + index("0123456789ABCDEF", substr(value, i, 1)) - 1
      if (!seen[process_pid]++)
        printf "%d\n", process_pid
    }
  ') || return 1
  stop_result=0
  for process_pid in $remaining_pids; do
    # Processes can exit between the PSTAT query and signaling.
    if kill -0 "$process_pid" 2>/dev/null; then
      if ! kill -TERM "$process_pid" 2>/dev/null; then
        if kill -0 "$process_pid" 2>/dev/null; then
          echo "Unable to send TERM to sshd PID $process_pid." >&2
          stop_result=1
        fi
      fi
    fi
  done
  count=0
  while :; do
    waiting_pids=
    for process_pid in $remaining_pids; do
      if kill -0 "$process_pid" 2>/dev/null; then
        waiting_pids="${waiting_pids:+$waiting_pids, }$process_pid"
      fi
    done
    [ -n "$waiting_pids" ] || break
    if [ "$count" -ge "$WAIT_SECONDS" ]; then
      echo "sshd processes did not stop within $WAIT_SECONDS seconds (PID $waiting_pids)." >&2
      return 1
    fi
    sleep 1
    count=$((count + 1))
  done
  if [ -n "$remaining_pids" ] && [ "$stop_result" -eq 0 ]; then
    echo "All remaining sshd processes stopped."
  fi
  return "$stop_result"
}

usage()
{
  echo "Usage: $0 { start | stop[-all] | restart[-all] | status[-quiet] } [--log[=LEVEL]]" >&2
  exit 2
}

case $1 in
  start|stop|stop-all|restart|restart-all|status) ;;
  *) usage ;;
esac

log="none"
if [ $# = 2 ]; then
  case $2 in
    --log) log= ;;
    --log=*) log="${2#--log=*}" ;;
    *) usage ;;
  esac
  case $log in
    ''|none|QUIET|FATAL|ERROR|INFO|VERBOSE|DEBUG|DEBUG1|DEBUG2|DEBUG3) ;;
    *) echo "Invalid log level: $log" >&2; exit 2 ;;
  esac
elif [ $# != 1 ]; then
  usage
fi

echo "Using PID file $PIDFILE"

case $1 in
  start) start_server ;;
  stop) stop_server ;;
  stop-all) stop_all ;;
  restart) stop_server && start_server ;;
  restart-all) stop_all && start_server ;;
  status)
    if is_running; then
      echo "sshd is running (PID $pid)."
      connections=$(get_active_connections) || exit 1
      # shellcheck disable=SC2086
      show_active_connections $connections
    else
      echo "sshd is not running."
      exit 3
    fi
    ;;
esac
