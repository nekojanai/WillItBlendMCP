#!/usr/bin/env bash
# Start (or report) the headless Blender that serves MCP for Blender.
#
# Blender must run with a GUI event loop: the addon drains MCP commands on
# Blender's main thread through bpy.app.timers, which never tick in `blender -b`.
# Under a virtual display (Xvfb + Mesa llvmpipe, OpenGL 4.5 core) that works and
# the addon auto-starts its socket server on 127.0.0.1:9876.
set -u

DISPLAY_NUM="${BLENDER_MCP_DISPLAY:-:99}"
LOG="${BLENDER_MCP_LOG:-$HOME/logs/blender-mcp.log}"
XVFB_LOG="${XVFB_LOG:-$HOME/logs/xvfb-blender.log}"
BLENDER_BIN="${BLENDER_BIN:-$HOME/bin/blender}"
SCREEN="${BLENDER_MCP_SCREEN:-1920x1080x24}"

mkdir -p "$(dirname "${LOG}")" "$(dirname "${XVFB_LOG}")"

if ! pgrep -f "Xvfb ${DISPLAY_NUM} " >/dev/null 2>&1; then
  echo "starting Xvfb ${DISPLAY_NUM}"
  setsid nohup Xvfb "${DISPLAY_NUM}" -screen 0 "${SCREEN}" +extension GLX +render -noreset \
    >"${XVFB_LOG}" 2>&1 &
  sleep 1
fi

if pgrep -f "${BLENDER_BIN}" >/dev/null 2>&1; then
  echo "blender already running (pid $(pgrep -f "${BLENDER_BIN}" | head -1))"
else
  echo "starting blender on DISPLAY=${DISPLAY_NUM}"
  DISPLAY="${DISPLAY_NUM}" setsid nohup "${BLENDER_BIN}" >"${LOG}" 2>&1 &
fi

# Wait for the addon's socket server.
for _ in $(seq 1 40); do
  if (exec 3<>/dev/tcp/127.0.0.1/9876) 2>/dev/null; then
    echo "blender MCP socket is up on 127.0.0.1:9876"
    exit 0
  fi
  sleep 1
done

echo "timed out waiting for 127.0.0.1:9876; see ${LOG}" >&2
exit 1
