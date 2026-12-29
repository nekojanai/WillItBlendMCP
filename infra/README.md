# Blender + MCP — local setup

Everything the Blender MCP tools talk to.

## What is installed

| Piece | Location | Notes |
|---|---|---|
| Blender 4.5.18 LTS | `~/apps/blender-4.5.18-linux-x64`, symlinked to `~/bin/blender` | Official tarball, CPU/llvmpipe only — no GPU in this container |
| Addon `MCP for Blender` 2.11 | `~/.config/blender/4.5/scripts/addons/blender_mcp.py` | Already enabled in `userpref.blend`, auto-starts its server |
| MCP server | `~/tools/mcp-for-blender/bin/mcp-for-blender` | PyPI `mcp-for-blender`, formerly `blender-mcp` |
| MCP client entry | `~/.config/mcp/servers.yml` | stdio server `blender` → `127.0.0.1:9876` |
| Launcher | `~/bin/start-blender-mcp.sh` | Starts Xvfb + Blender if they are not running |

## Why Blender runs with a GUI on a virtual display

The addon drains MCP commands on Blender's main thread through `bpy.app.timers`,
which never tick in `blender -b`. Its `start()` refuses background mode on purpose.
So Blender runs as a real GUI process on Xvfb `:99`, with Mesa llvmpipe providing
OpenGL 4.5 core (enough for Blender 4.5).

## Start / stop

    ~/bin/start-blender-mcp.sh    # idempotent; waits for 127.0.0.1:9876
    pkill -f "bin/blender$"        # stop Blender (the MCP socket goes with it)
    pkill -f "Xvfb :99"            # stop the virtual display

Blender is stateful: whatever the agent models stays in memory until the process
dies. Save with `bpy.ops.wm.save_as_mainfile(filepath='~/projects/<name>.blend')`.

## Environment knobs

- `BLENDER_MCP_DISPLAY` (default `:99`), `BLENDER_MCP_SCREEN` (default `1920x1080x24`)
- `BLENDER_MCP_LOG` (default `~/logs/blender-mcp.log`)
- `BLENDER_BIN` (default `~/bin/blender`)
- Server side: `BLENDER_HOST` / `BLENDER_PORT`, or `--host` / `--port` on the MCP command

## Verified

- `get_addon_status`: addon protocol 23 == expected 23, Blender 4.5.18 LTS
- `execute_blender_code` + EEVEE Next render → `blender-mcp-check.png`
- 14 tools discovered over the MCP handshake

## Caveats

- Software rendering: an EEVEE still at 800x600/16 samples takes ~10-17 s. Cycles is CPU-only.
- No auto-start. A container restart needs `~/bin/start-blender-mcp.sh` again.
  The MCP client reconnects to the socket by itself once Blender is back.
- Telemetry is off (`telemetry_consent: false`): prompts, code and scene data are not collected.
- Paid/bundled extras (asset libraries, 3D generators, image/video, cloud render) are
  off — they need the user's own API keys or a Premium subscription.
- Blender is an unsaved live session; there is no `.blend` file until something saves one.
