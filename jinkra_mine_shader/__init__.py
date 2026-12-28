# SPDX-License-Identifier: GPL-3.0-or-later
"""JinkraMineShader：在 Blender 中加载 Minecraft 光影包。"""

if "bpy" in locals():
    import importlib

    for _module in (parser, shader_settings, look, adapters, translator, mineimator_compat, blocks, sky, demo, settings_ui, bridge, ui):
        importlib.reload(_module)

import bpy

from . import adapters, blocks, bridge, demo, look, mineimator_compat, parser, settings_ui, shader_settings, sky, translator, ui


def register():
    for cls in settings_ui.CLASSES:
        bpy.utils.register_class(cls)
    settings_ui.register_scene_properties()
    bridge.register()
    ui.register()


def unregister():
    ui.unregister()
    bridge.unregister()
    settings_ui.unregister_scene_properties()
    for cls in reversed(settings_ui.CLASSES):
        bpy.utils.unregister_class(cls)
