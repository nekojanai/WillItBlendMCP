# WillItBlendMCP

Generic instructions and local infrastructure for driving Blender from an AI
agent over MCP: how to write a modelling brief an agent can actually execute,
what the tool loop looks like, and the scripts that keep a headless Blender
alive so the agent has something to talk to.

No project assets live here — only the method and the plumbing.

## What's inside

| Path | What it is |
|---|---|
| [`TEMPLATE.md`](TEMPLATE.md) | The brief template: how to describe a building (or any scene) to an agent driving Blender over MCP — blocks A–L, adjective-to-number translations, the prompt skeleton, the five-phase protocol. |
| [`examples/BRIEF-boston.md`](examples/BRIEF-boston.md) | The template filled in for one worked example (Essex House, a mixed-use massing study). |
| [`examples/build_massing.py`](examples/build_massing.py) | The single script an agent produced from that brief: one `PARAMS` block, built and verified by assertion. Read it next to the brief. |
| [`infra/README.md`](infra/README.md) | The local Blender + MCP setup: what is installed where, why Blender runs on Xvfb, start/stop, environment knobs, caveats. |
| [`infra/start-blender-mcp.sh`](infra/start-blender-mcp.sh) | Idempotent launcher: starts Xvfb + Blender and waits for the addon socket on `127.0.0.1:9876`. |
| [`infra/blender_boot.py`](infra/blender_boot.py) | Startup hook that enables the "MCP for Blender" addon and saves the preference. |
| [`infra/verify_mcp.py`](infra/verify_mcp.py) | End-to-end check: MCP stdio server → Blender addon socket, lists tools and calls `get_scene_info`. |
| [`infra/mcp-client-config.yml`](infra/mcp-client-config.yml) | The MCP client config entry that exposes the Blender tools; paste it into your MCP client's server list. |

## Quick start (infrastructure)

Assumes the pieces in [`infra/README.md`](infra/README.md) are installed: Blender
4.5 LTS, the `MCP for Blender` addon, and the `mcp-for-blender` server
(`uv tool install mcp-for-blender`).

1. **Start the bridge.** Blender has to run as a GUI process on a virtual
   display — the addon drains MCP commands on the main thread via
   `bpy.app.timers`, which never tick in `blender -b`.

   ```bash
   infra/start-blender-mcp.sh
   ```

   It is idempotent and exits 0 once `127.0.0.1:9876` accepts a connection.

2. **Wire your MCP client to it.** Add the server entry from
   [`infra/mcp-client-config.yml`](infra/mcp-client-config.yml) to your MCP
   client's server list (e.g. `~/.config/mcp/servers.yml`) and restart it.

3. **Verify.** From a shell with the MCP client installed:

   ```bash
   python infra/verify_mcp.py
   ```

   Expect a tool count, the tool names, and a `get_scene_info` line back.

Stop with `pkill -f "bin/blender$"` and `pkill -f "Xvfb :99"`; a container
restart needs step 1 again. See [`infra/README.md`](infra/README.md) for
environment knobs and caveats (software rendering, paid extras off, etc.).

## The workflow loop, on one screen

The whole method, compressed. The full version is [`TEMPLATE.md`](TEMPLATE.md).

```
1. BRIEF    Write the brief in numbers: objective + artifact list, units/axes/
            origin, site volumes, a z-table for massing, materials as hex +
            roughness, LOD + budget, acceptance checks, spend gate.
            If an adjective can't be cashed out into a number, it isn't a
            requirement yet. (TEMPLATE.md §1–2)

2. PLAN     Confirm the scene contract first — units, datum, reset policy,
            names — and list what's already in the scene before changing it.
            Massing approved as numbers is cheap. (TEMPLATE.md §5, phase 1–2)

3. BUILD    ONE script, ONE PARAMS block at the top. One execute_blender_code
            call that builds everything (volumes, bands, context, materials,
            cameras) beats sixty calls that build one box each. Every later
            edit changes a PARAMS value and re-runs the script. (TEMPLATE.md
            §1.J, §4)

4. VERIFY   Assert, don't hope: bbox with tolerance, collection membership,
            material use, "no object below z = -0.05", facade meshes inside
            their volume. Run the checks in the script, report the measured
            numbers, not "done". (TEMPLATE.md §1.I)

5. RENDER   Look before you render (solid `look` + `get_scene_info` are free);
            then render the cameras the brief named to the paths it named.
            Check the PNG you can't see: mean pixel, non-sky fraction.
            Paid tools (generate_3d / generate_image / render_cloud) only on
            explicit instruction. (TEMPLATE.md §4)

6. ITERATE  Change the PARAMS value, re-run, re-verify. Never rebuild by hand,
            never retype the script. Massing stays right while detail grows.
```

The worked example shows the loop end to end: read
[`examples/BRIEF-boston.md`](examples/BRIEF-boston.md) (the prose and tables)
next to [`examples/build_massing.py`](examples/build_massing.py) (the same
information as arithmetic).
