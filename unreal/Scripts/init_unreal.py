"""Unreal runs this by itself every time the editor opens the project. It does the one-time MARA setup, then stays out
of the way. To run the setup again: in the Python console, `import mara_first_run; mara_first_run.run()`."""
import unreal

import mara_first_run

_handle = None


def _when_ready(_delta):
    if unreal.AssetRegistryHelpers.get_asset_registry().is_loading_assets():
        return
    unreal.unregister_slate_post_tick_callback(_handle)
    mara_first_run.run()


if mara_first_run.needed():
    _handle = unreal.register_slate_post_tick_callback(_when_ready)
