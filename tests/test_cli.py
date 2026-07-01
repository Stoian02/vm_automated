"""CLI flow tests using a fake service layer (no VirtualBox required).

These exercise command wiring: listing, skip-already-running, preset
expansion, and the low-memory warning/abort path.
"""

from unittest import mock

from click.testing import CliRunner

import vmmanager.cli as cli_mod


class FakeVM:
    def __init__(self, vms, running):
        self._vms = list(vms)
        self._running = set(running)
        self.started = []
        self.stopped = []

    def list_vms(self):
        return [{'name': n, 'uuid': f'uuid-{n}'} for n in self._vms]

    def list_running_vms(self):
        return list(self._running)

    def get_vm_state(self, name):
        return 'running' if name in self._running else 'poweroff'

    def start_vm(self, name, headless=False):
        self.started.append(name)
        self._running.add(name)

    def stop_vm(self, name, force=False):
        self.stopped.append(name)
        self._running.discard(name)


class FakeConfig:
    def __init__(self, presets=None):
        self._presets = presets or {}

    def get_preset(self, name):
        return self._presets.get(name)

    def get_settings(self):
        return {}


class FakeApp:
    """Stand-in for VMManagerApp with the surface the CLI touches."""

    def __init__(self, vms=(), running=(), presets=None):
        self.vm = FakeVM(vms, running)
        self.config = FakeConfig(presets)
        self.snapshots = None
        self.network = None
        self.resources = None
        self.logger = mock.Mock()
        self._available = 1_000_000.0
        self._required = 512

    def running_vms(self):
        return set(self.vm.list_running_vms())

    def available_memory_mb(self):
        return self._available

    def required_memory_mb(self, name):
        return self._required

    def start(self, name, headless=False):
        self.vm.start_vm(name, headless)

    def stop(self, name, force=False):
        self.vm.stop_vm(name, force)


def run(fake, args, **kwargs):
    with mock.patch.object(cli_mod, 'VMManagerApp', return_value=fake):
        return CliRunner().invoke(cli_mod.cli, args, **kwargs)


def test_list_shows_vms_and_state():
    fake = FakeApp(vms=['Kali', 'Meta'], running=['Kali'])
    result = run(fake, ['list'])
    assert result.exit_code == 0
    assert 'Kali' in result.output
    assert 'Meta' in result.output
    assert 'running' in result.output


def test_start_starts_stopped_vm():
    fake = FakeApp(vms=['Kali'], running=[])
    result = run(fake, ['start', 'Kali'])
    assert result.exit_code == 0
    assert fake.vm.started == ['Kali']


def test_start_skips_already_running_vm():
    fake = FakeApp(vms=['Kali'], running=['Kali'])
    result = run(fake, ['start', 'Kali'])
    assert result.exit_code == 0
    assert 'already running' in result.output
    assert fake.vm.started == []


def test_start_all_skips_running():
    fake = FakeApp(vms=['A', 'B'], running=['A'])
    result = run(fake, ['start', 'all'])
    assert result.exit_code == 0
    assert fake.vm.started == ['B']


def test_start_preset_expands_and_skips_running():
    presets = {'lab': {'description': 'demo', 'vms': ['A', 'B']}}
    fake = FakeApp(vms=['A', 'B'], running=['A'], presets=presets)
    result = run(fake, ['start', 'lab'])
    assert result.exit_code == 0
    assert fake.vm.started == ['B']


def test_start_warns_and_aborts_on_low_memory():
    fake = FakeApp(vms=['Kali'], running=[])
    fake._available = 100.0
    fake._required = 4096
    result = run(fake, ['start', 'Kali'], input='n\n')
    assert 'Warning' in result.output
    assert fake.vm.started == []


def test_stop_skips_not_running_in_preset():
    presets = {'lab': {'description': 'demo', 'vms': ['A', 'B']}}
    fake = FakeApp(vms=['A', 'B'], running=['A'], presets=presets)
    result = run(fake, ['stop', 'lab'])
    assert result.exit_code == 0
    assert fake.vm.stopped == ['A']
    assert 'Skipped (not running): B' in result.output
