"""Unit tests for VBoxManage output parsers.

These test the pure parsing logic only, so no VirtualBox install is required.
Run with:  ./venv/bin/python -m pytest
"""

from vmmanager.modules.vm_core import VMManager
from vmmanager.modules.snapshots import SnapshotManager
from vmmanager.modules.resources import ResourceManager


class TestParseVmList:
    def test_parses_name_and_uuid(self):
        output = (
            '"Kali-Linux" {12345678-1234-1234-1234-1234567890ab}\n'
            '"Metasploitable2" {abcdef00-0000-0000-0000-000000000000}'
        )
        vms = VMManager._parse_vm_list(output)
        assert vms == [
            {'name': 'Kali-Linux', 'uuid': '12345678-1234-1234-1234-1234567890ab'},
            {'name': 'Metasploitable2', 'uuid': 'abcdef00-0000-0000-0000-000000000000'},
        ]

    def test_handles_names_with_spaces(self):
        output = '"Windows 10 Pro" {11111111-2222-3333-4444-555555555555}'
        vms = VMManager._parse_vm_list(output)
        assert vms[0]['name'] == 'Windows 10 Pro'

    def test_empty_output(self):
        assert VMManager._parse_vm_list('') == []

    def test_skips_malformed_lines(self):
        output = 'garbage line without braces\n"Good" {aaaa}'
        vms = VMManager._parse_vm_list(output)
        assert vms == [{'name': 'Good', 'uuid': 'aaaa'}]


class TestParseSnapshotList:
    def test_parses_multiple_snapshots(self):
        output = (
            'SnapshotName="clean-install"\n'
            'SnapshotUUID="uuid-1"\n'
            'SnapshotDescription="fresh"\n'
            'SnapshotTime="2026-01-01T00:00:00Z"\n'
            'SnapshotName-1="post-update"\n'
            'SnapshotUUID-1="uuid-2"\n'
        )
        snaps = SnapshotManager._parse_snapshot_list(output)
        assert len(snaps) == 2
        assert snaps[0] == {
            'name': 'clean-install',
            'uuid': 'uuid-1',
            'description': 'fresh',
            'time': '2026-01-01T00:00:00Z',
        }
        assert snaps[1]['name'] == 'post-update'
        assert snaps[1]['uuid'] == 'uuid-2'

    def test_empty_output(self):
        assert SnapshotManager._parse_snapshot_list('') == []


class TestParseVmResources:
    def test_parses_memory_cpus_vram(self):
        output = (
            'memory=4096\n'
            'cpus=2\n'
            'vram=128\n'
            'name="Kali-Linux"\n'
        )
        res = ResourceManager._parse_vm_resources(output)
        assert res == {'memory': 4096, 'cpus': 2, 'vram': 128}

    def test_missing_fields_default_to_zero(self):
        res = ResourceManager._parse_vm_resources('memory=2048')
        assert res == {'memory': 2048, 'cpus': 0, 'vram': 0}

    def test_non_integer_values_ignored(self):
        res = ResourceManager._parse_vm_resources('memory=notanumber\ncpus=1')
        assert res['memory'] == 0
        assert res['cpus'] == 1
