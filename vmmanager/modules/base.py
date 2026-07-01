"""Shared base for modules that shell out to VBoxManage."""

import subprocess
from typing import List


class VBoxBase:
    """Base class providing a single VBoxManage command runner."""

    def __init__(self, vboxmanage: str):
        self.vboxmanage = vboxmanage

    def _run_command(self, args: List[str]) -> subprocess.CompletedProcess:
        """Run a VBoxManage command with the given arguments."""
        try:
            return subprocess.run(
                [self.vboxmanage] + args,
                capture_output=True,
                text=True,
                check=False,
            )
        except Exception as e:
            raise RuntimeError(f"Failed to execute VBoxManage: {str(e)}") from e
