"""Startup hook: enable the "MCP for Blender" addon and persist the preference.

Loaded with `blender --python ~/tools/blender-mcp/blender_boot.py`.  The addon
registers a timer that starts its socket server ~0.5 s after registration
(auto_start_server defaults to true), so enabling is all that is needed.
"""

import addon_utils
import bpy

ADDON_MODULE = "blender_mcp"


def main():
    if ADDON_MODULE not in bpy.context.preferences.addons:
        addon_utils.enable(ADDON_MODULE, default_set=True, persistent=True)
        bpy.ops.wm.save_userpref()
        print("blender-mcp: enabled addon and saved user preferences")
    else:
        print("blender-mcp: addon already enabled")


main()
