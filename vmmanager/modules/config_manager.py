"""Configuration and preset management module."""

import json
import os
import shutil
from datetime import datetime
from typing import Dict, List, Optional


def _load_json(path: str, default):
    """Load JSON from path, backing up (not discarding) a corrupt file."""
    if not os.path.exists(path):
        return default
    try:
        with open(path, 'r') as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError) as e:
        backup = f"{path}.corrupt-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        try:
            shutil.copy2(path, backup)
            print(f"Warning: {path} is unreadable ({e}); backed up to {backup}")
        except OSError:
            print(f"Warning: {path} is unreadable ({e}) and could not be backed up")
        return default


class ConfigManager:
    """Manage VM configurations and lab presets."""
    
    def __init__(self, config_dir: str = None):
        if config_dir is None:
            config_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'config')
        
        self.config_dir = config_dir
        os.makedirs(self.config_dir, exist_ok=True)
        self.presets_file = os.path.join(self.config_dir, 'presets.json')
        self.vm_configs_file = os.path.join(self.config_dir, 'vm_configs.json')
        self.settings_file = os.path.join(self.config_dir, 'settings.json')
    
    # Preset Management
    def create_preset(self, name: str, description: str, vms: List[str]) -> bool:
        """Create a lab preset."""
        presets = self._load_presets()
        presets[name] = {
            'description': description,
            'vms': vms
        }
        self._save_presets(presets)
        return True
    
    def get_preset(self, name: str) -> Optional[Dict]:
        """Get a preset by name."""
        presets = self._load_presets()
        return presets.get(name)
    
    def list_presets(self) -> Dict[str, Dict]:
        """List all presets."""
        return self._load_presets()
    
    def delete_preset(self, name: str) -> bool:
        """Delete a preset."""
        presets = self._load_presets()
        if name in presets:
            del presets[name]
            self._save_presets(presets)
            return True
        return False
    
    def _load_presets(self) -> Dict:
        """Load presets from JSON file."""
        if not os.path.exists(self.presets_file):
            # Create default presets
            default_presets = {
                'pentest-basic': {
                    'description': 'Basic penetration testing lab (Kali + Metasploitable2)',
                    'vms': ['Kali-Linux', 'Metasploitable2']
                },
                'network-analysis': {
                    'description': 'Network analysis lab (Kali + Parrot OS)',
                    'vms': ['Kali-Linux', 'Parrot-OS']
                },
                'full-lab': {
                    'description': 'Full ethical hacking lab (All VMs)',
                    'vms': ['Kali-Linux', 'Parrot-OS', 'Metasploitable2', 'Windows-VM']
                }
            }
            self._save_presets(default_presets)
            return default_presets

        return _load_json(self.presets_file, {})
    
    def _save_presets(self, presets: Dict) -> None:
        """Save presets to JSON file."""
        with open(self.presets_file, 'w') as f:
            json.dump(presets, f, indent=2)
    
    # VM Configuration Management
    def save_vm_config(self, vm_name: str, config: Dict) -> bool:
        """Save VM configuration."""
        configs = self._load_vm_configs()
        configs[vm_name] = config
        self._save_vm_configs(configs)
        return True
    
    def get_vm_config(self, vm_name: str) -> Optional[Dict]:
        """Get VM configuration."""
        configs = self._load_vm_configs()
        return configs.get(vm_name)
    
    def _load_vm_configs(self) -> Dict:
        """Load VM configurations from JSON file."""
        return _load_json(self.vm_configs_file, {})
    
    def _save_vm_configs(self, configs: Dict) -> None:
        """Save VM configurations to JSON file."""
        with open(self.vm_configs_file, 'w') as f:
            json.dump(configs, f, indent=2)
    
    # Settings Management
    def get_settings(self) -> Dict:
        """Get application settings."""
        if not os.path.exists(self.settings_file):
            default_settings = {
                'default_memory': 2048,
                'default_cpus': 2,
                'default_disk_size': 50,
                'default_network_mode': 'nat',
                'headless_mode': False,
                'auto_snapshot': True
            }
            self.save_settings(default_settings)
            return default_settings

        return _load_json(self.settings_file, {})
    
    def save_settings(self, settings: Dict) -> bool:
        """Save application settings."""
        with open(self.settings_file, 'w') as f:
            json.dump(settings, f, indent=2)
        return True
    
    def update_setting(self, key: str, value) -> bool:
        """Update a single setting."""
        settings = self.get_settings()
        settings[key] = value
        return self.save_settings(settings)
