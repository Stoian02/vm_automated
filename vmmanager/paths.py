"""Resolve user-facing config and log directories.

Data lives under the platform's standard user directories (via platformdirs)
rather than inside the installed package, so the tool works when installed as
a wheel and keeps user data across upgrades.
"""

import os
import shutil

from platformdirs import user_config_dir, user_state_dir

APP_NAME = "vmmanager"

# Legacy location: <repo>/config and <repo>/logs, used before the move to
# platform directories. Kept only for one-time migration.
_LEGACY_ROOT = os.path.dirname(os.path.dirname(__file__))
_LEGACY_CONFIG = os.path.join(_LEGACY_ROOT, "config")
_LEGACY_LOGS = os.path.join(_LEGACY_ROOT, "logs")


def config_dir() -> str:
    """Return the config directory, creating it if needed."""
    path = user_config_dir(APP_NAME)
    os.makedirs(path, exist_ok=True)
    _migrate(_LEGACY_CONFIG, path, ("presets.json", "vm_configs.json", "settings.json"))
    return path


def log_dir() -> str:
    """Return the log directory, creating it if needed."""
    path = os.path.join(user_state_dir(APP_NAME), "logs")
    os.makedirs(path, exist_ok=True)
    _migrate(_LEGACY_LOGS, path, ("sessions.json", "activity.log"))
    return path


def _migrate(legacy_dir: str, new_dir: str, filenames) -> None:
    """Copy known data files from a legacy dir into new_dir if absent there.

    Runs once in practice: after the first copy the destination files exist and
    are skipped. Never overwrites, so a re-run can't clobber current data.
    """
    if not os.path.isdir(legacy_dir):
        return
    for name in filenames:
        src = os.path.join(legacy_dir, name)
        dst = os.path.join(new_dir, name)
        if os.path.exists(src) and not os.path.exists(dst):
            try:
                shutil.copy2(src, dst)
            except OSError:
                pass
