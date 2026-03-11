"""Main GUI window for VM Manager."""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext
import threading
from typing import Dict, List
from ..modules.vm_core import VMManager
from ..modules.snapshots import SnapshotManager
from ..modules.network import NetworkManager, NetworkMode
from ..modules.resources import ResourceManager
from ..modules.logging_manager import SessionLogger
from ..modules.config_manager import ConfigManager


class VMManagerGUI:
    """Main GUI application for VM Manager."""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("EthicalHack VM Manager")
        self.root.geometry("1200x800")
        
        # Initialize managers
        try:
            self.vm_manager = VMManager()
            self.snapshot_manager = SnapshotManager(self.vm_manager.vboxmanage)
            self.network_manager = NetworkManager(self.vm_manager.vboxmanage)
            self.resource_manager = ResourceManager(self.vm_manager.vboxmanage)
            self.logger = SessionLogger()
            self.config_manager = ConfigManager()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to initialize VM Manager:\n{str(e)}")
            self.root.destroy()
            return
        
        self.setup_ui()
        self.refresh_vm_list()
        self.update_resource_monitor()
        
    def setup_ui(self):
        """Set up the user interface."""
        # Status bar must be created first so tabs can reference it during setup
        self.status_bar = tk.Label(self.root, text="Ready", bd=1, relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

        # Create notebook (tabs)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Create tabs
        self.create_dashboard_tab()
        self.create_vm_management_tab()
        self.create_snapshot_tab()
        self.create_preset_tab()
        self.create_logs_tab()
    
    def create_dashboard_tab(self):
        """Create dashboard tab."""
        dashboard = ttk.Frame(self.notebook)
        self.notebook.add(dashboard, text="Dashboard")
        
        # Top frame - Resource monitor
        resource_frame = ttk.LabelFrame(dashboard, text="System Resources", padding=10)
        resource_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.resource_labels = {}
        labels = ['CPU Usage', 'Memory', 'Disk', 'Running VMs']
        for i, label in enumerate(labels):
            ttk.Label(resource_frame, text=f"{label}:", font=('Arial', 10, 'bold')).grid(row=i, column=0, sticky=tk.W, pady=2)
            self.resource_labels[label] = ttk.Label(resource_frame, text="Loading...", font=('Arial', 10))
            self.resource_labels[label].grid(row=i, column=1, sticky=tk.W, pady=2, padx=10)
        
        # VM List frame
        vm_list_frame = ttk.LabelFrame(dashboard, text="Virtual Machines", padding=10)
        vm_list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # VM Treeview
        columns = ('name', 'state', 'memory', 'cpus')
        self.vm_tree = ttk.Treeview(vm_list_frame, columns=columns, show='headings', height=10)
        
        self.vm_tree.heading('name', text='VM Name')
        self.vm_tree.heading('state', text='State')
        self.vm_tree.heading('memory', text='Memory (MB)')
        self.vm_tree.heading('cpus', text='CPUs')
        
        self.vm_tree.column('name', width=250)
        self.vm_tree.column('state', width=100)
        self.vm_tree.column('memory', width=120)
        self.vm_tree.column('cpus', width=80)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(vm_list_frame, orient=tk.VERTICAL, command=self.vm_tree.yview)
        self.vm_tree.configure(yscroll=scrollbar.set)
        
        self.vm_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Control buttons
        button_frame = ttk.Frame(dashboard)
        button_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Button(button_frame, text="Start VM", command=self.start_selected_vm).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Stop VM", command=self.stop_selected_vm).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Pause VM", command=self.pause_selected_vm).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Resume VM", command=self.resume_selected_vm).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Refresh", command=self.refresh_vm_list).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Start All", command=self.start_all_vms).pack(side=tk.RIGHT, padx=5)
        ttk.Button(button_frame, text="Stop All", command=self.stop_all_vms).pack(side=tk.RIGHT, padx=5)
    
    def create_vm_management_tab(self):
        """Create VM management tab."""
        vm_mgmt = ttk.Frame(self.notebook)
        self.notebook.add(vm_mgmt, text="VM Management")
        
        # Create VM section
        create_frame = ttk.LabelFrame(vm_mgmt, text="Create New VM", padding=10)
        create_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Form fields
        ttk.Label(create_frame, text="VM Name:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.vm_name_entry = ttk.Entry(create_frame, width=30)
        self.vm_name_entry.grid(row=0, column=1, pady=5, padx=5)
        
        ttk.Label(create_frame, text="OS Type:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.os_type_combo = ttk.Combobox(create_frame, width=28, state='readonly')
        self.os_type_combo['values'] = ('Linux_64', 'Ubuntu_64', 'Windows10_64', 'Windows7_64', 'Debian_64')
        self.os_type_combo.current(0)
        self.os_type_combo.grid(row=1, column=1, pady=5, padx=5)
        
        ttk.Label(create_frame, text="Memory (MB):").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.memory_entry = ttk.Entry(create_frame, width=30)
        self.memory_entry.insert(0, "2048")
        self.memory_entry.grid(row=2, column=1, pady=5, padx=5)
        
        ttk.Label(create_frame, text="CPUs:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.cpus_entry = ttk.Entry(create_frame, width=30)
        self.cpus_entry.insert(0, "2")
        self.cpus_entry.grid(row=3, column=1, pady=5, padx=5)
        
        ttk.Label(create_frame, text="Disk Size (GB):").grid(row=4, column=0, sticky=tk.W, pady=5)
        self.disk_entry = ttk.Entry(create_frame, width=30)
        self.disk_entry.insert(0, "50")
        self.disk_entry.grid(row=4, column=1, pady=5, padx=5)
        
        ttk.Label(create_frame, text="ISO Path:").grid(row=5, column=0, sticky=tk.W, pady=5)
        iso_frame = ttk.Frame(create_frame)
        iso_frame.grid(row=5, column=1, pady=5, padx=5, sticky=tk.W)
        self.iso_path_entry = ttk.Entry(iso_frame, width=25)
        self.iso_path_entry.pack(side=tk.LEFT)
        ttk.Button(iso_frame, text="Browse", command=self.browse_iso).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(create_frame, text="Create VM", command=self.create_vm).grid(row=6, column=1, pady=10)
        
        # Delete VM section
        delete_frame = ttk.LabelFrame(vm_mgmt, text="Delete VM", padding=10)
        delete_frame.pack(fill=tk.X, padx=10, pady=5)
        
        delete_inner = ttk.Frame(delete_frame)
        delete_inner.pack()
        
        ttk.Label(delete_inner, text="VM Name:").pack(side=tk.LEFT, padx=5)
        self.delete_vm_combo = ttk.Combobox(delete_inner, width=28, state='readonly')
        self.delete_vm_combo.pack(side=tk.LEFT, padx=5)
        
        self.delete_files_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(delete_inner, text="Delete files", variable=self.delete_files_var).pack(side=tk.LEFT, padx=5)
        ttk.Button(delete_inner, text="Delete VM", command=self.delete_vm).pack(side=tk.LEFT, padx=5)
        
        self.refresh_delete_combo()
    
    def create_snapshot_tab(self):
        """Create snapshot management tab."""
        snapshot = ttk.Frame(self.notebook)
        self.notebook.add(snapshot, text="Snapshots")
        
        # VM selection
        select_frame = ttk.Frame(snapshot)
        select_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(select_frame, text="Select VM:").pack(side=tk.LEFT, padx=5)
        self.snapshot_vm_combo = ttk.Combobox(select_frame, width=30, state='readonly')
        self.snapshot_vm_combo.pack(side=tk.LEFT, padx=5)
        self.snapshot_vm_combo.bind('<<ComboboxSelected>>', lambda e: self.refresh_snapshots())
        ttk.Button(select_frame, text="Refresh", command=self.refresh_snapshots).pack(side=tk.LEFT, padx=5)
        
        # Snapshot list
        list_frame = ttk.LabelFrame(snapshot, text="Snapshots", padding=10)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        columns = ('name', 'description', 'time')
        self.snapshot_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=10)
        
        self.snapshot_tree.heading('name', text='Snapshot Name')
        self.snapshot_tree.heading('description', text='Description')
        self.snapshot_tree.heading('time', text='Created Time')
        
        self.snapshot_tree.column('name', width=200)
        self.snapshot_tree.column('description', width=300)
        self.snapshot_tree.column('time', width=200)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.snapshot_tree.yview)
        self.snapshot_tree.configure(yscroll=scrollbar.set)
        
        self.snapshot_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Snapshot controls
        control_frame = ttk.Frame(snapshot)
        control_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Button(control_frame, text="Create Snapshot", command=self.create_snapshot_dialog).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Restore Snapshot", command=self.restore_snapshot).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Delete Snapshot", command=self.delete_snapshot).pack(side=tk.LEFT, padx=5)
        
        self.refresh_snapshot_vm_combo()
    
    def create_preset_tab(self):
        """Create preset management tab."""
        preset = ttk.Frame(self.notebook)
        self.notebook.add(preset, text="Lab Presets")
        
        # Preset list
        list_frame = ttk.LabelFrame(preset, text="Available Presets", padding=10)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        columns = ('name', 'description', 'vms')
        self.preset_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=10)
        
        self.preset_tree.heading('name', text='Preset Name')
        self.preset_tree.heading('description', text='Description')
        self.preset_tree.heading('vms', text='VMs')
        
        self.preset_tree.column('name', width=200)
        self.preset_tree.column('description', width=300)
        self.preset_tree.column('vms', width=300)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.preset_tree.yview)
        self.preset_tree.configure(yscroll=scrollbar.set)
        
        self.preset_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Preset controls
        control_frame = ttk.Frame(preset)
        control_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Button(control_frame, text="Create Preset", command=self.create_preset_dialog).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Run Preset", command=self.run_preset).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Delete Preset", command=self.delete_preset).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Refresh", command=self.refresh_presets).pack(side=tk.LEFT, padx=5)
        
        self.refresh_presets()
    
    def create_logs_tab(self):
        """Create logs tab."""
        logs = ttk.Frame(self.notebook)
        self.notebook.add(logs, text="Session Logs")
        
        # Logs display
        log_frame = ttk.LabelFrame(logs, text="Recent Activity", padding=10)
        log_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=25, width=100, state='disabled')
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        # Control buttons
        control_frame = ttk.Frame(logs)
        control_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Button(control_frame, text="Refresh Logs", command=self.refresh_logs).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Clear Display", command=self.clear_logs).pack(side=tk.LEFT, padx=5)
        
        self.refresh_logs()
    
    # VM Management Methods
    def refresh_vm_list(self):
        """Refresh the VM list."""
        try:
            # Clear current items
            for item in self.vm_tree.get_children():
                self.vm_tree.delete(item)
            
            # Get VMs
            vms = self.vm_manager.list_vms()
            for vm in vms:
                try:
                    state = self.vm_manager.get_vm_state(vm['name'])
                    resources = self.resource_manager.get_vm_resources(vm['name'])
                    
                    self.vm_tree.insert('', tk.END, values=(
                        vm['name'],
                        state,
                        resources.get('memory', 'N/A'),
                        resources.get('cpus', 'N/A')
                    ))
                except:
                    self.vm_tree.insert('', tk.END, values=(vm['name'], 'unknown', 'N/A', 'N/A'))
            
            self.status_bar.config(text=f"Loaded {len(vms)} VMs")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to refresh VM list:\n{str(e)}")
    
    def get_selected_vm(self):
        """Get the selected VM from the tree."""
        selection = self.vm_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a VM first")
            return None
        
        item = self.vm_tree.item(selection[0])
        return item['values'][0]
    
    def start_selected_vm(self):
        """Start the selected VM."""
        vm_name = self.get_selected_vm()
        if vm_name:
            self.start_vm_thread(vm_name)
    
    def start_vm_thread(self, vm_name):
        """Start VM in a separate thread."""
        def start():
            try:
                self.status_bar.config(text=f"Starting {vm_name}...")
                self.vm_manager.start_vm(vm_name, headless=False)
                self.logger.log_vm_start(vm_name, False)
                self.status_bar.config(text=f"Started {vm_name}")
                self.root.after(1000, self.refresh_vm_list)
            except Exception as e:
                self.status_bar.config(text="Error")
                messagebox.showerror("Error", f"Failed to start VM:\n{str(e)}")
        
        threading.Thread(target=start, daemon=True).start()
    
    def stop_selected_vm(self):
        """Stop the selected VM."""
        vm_name = self.get_selected_vm()
        if vm_name:
            self.stop_vm_thread(vm_name)
    
    def stop_vm_thread(self, vm_name, force=False):
        """Stop VM in a separate thread."""
        def stop():
            try:
                self.status_bar.config(text=f"Stopping {vm_name}...")
                self.vm_manager.stop_vm(vm_name, force)
                self.logger.log_vm_stop(vm_name, force)
                self.status_bar.config(text=f"Stopped {vm_name}")
                self.root.after(1000, self.refresh_vm_list)
            except Exception as e:
                self.status_bar.config(text="Error")
                messagebox.showerror("Error", f"Failed to stop VM:\n{str(e)}")
        
        threading.Thread(target=stop, daemon=True).start()
    
    def pause_selected_vm(self):
        """Pause the selected VM."""
        vm_name = self.get_selected_vm()
        if vm_name:
            try:
                self.vm_manager.pause_vm(vm_name)
                self.logger.log_event('VM_PAUSE', vm_name)
                self.refresh_vm_list()
                self.status_bar.config(text=f"Paused {vm_name}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to pause VM:\n{str(e)}")
    
    def resume_selected_vm(self):
        """Resume the selected VM."""
        vm_name = self.get_selected_vm()
        if vm_name:
            try:
                self.vm_manager.resume_vm(vm_name)
                self.logger.log_event('VM_RESUME', vm_name)
                self.refresh_vm_list()
                self.status_bar.config(text=f"Resumed {vm_name}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to resume VM:\n{str(e)}")
    
    def start_all_vms(self):
        """Start all VMs."""
        if messagebox.askyesno("Confirm", "Start all VMs?"):
            vms = self.vm_manager.list_vms()
            for vm in vms:
                self.start_vm_thread(vm['name'])
    
    def stop_all_vms(self):
        """Stop all VMs."""
        if messagebox.askyesno("Confirm", "Stop all running VMs?"):
            vms = self.vm_manager.list_vms()
            for vm in vms:
                state = self.vm_manager.get_vm_state(vm['name'])
                if state == 'running':
                    self.stop_vm_thread(vm['name'])
    
    def browse_iso(self):
        """Browse for ISO file."""
        filename = filedialog.askopenfilename(
            title="Select ISO file",
            filetypes=[("ISO files", "*.iso"), ("All files", "*.*")]
        )
        if filename:
            self.iso_path_entry.delete(0, tk.END)
            self.iso_path_entry.insert(0, filename)
    
    def create_vm(self):
        """Create a new VM."""
        try:
            name = self.vm_name_entry.get().strip()
            if not name:
                messagebox.showwarning("Warning", "Please enter a VM name")
                return
            
            ostype = self.os_type_combo.get()
            memory = int(self.memory_entry.get())
            cpus = int(self.cpus_entry.get())
            disk_size = int(self.disk_entry.get())
            iso_path = self.iso_path_entry.get().strip() or None
            
            if messagebox.askyesno("Confirm", f"Create VM '{name}'?"):
                self.status_bar.config(text=f"Creating VM {name}...")
                self.vm_manager.create_vm(name, ostype, memory, cpus, disk_size, iso_path)
                
                config = {
                    'ostype': ostype,
                    'memory': memory,
                    'cpus': cpus,
                    'disk_size': disk_size,
                    'iso_path': iso_path
                }
                self.config_manager.save_vm_config(name, config)
                self.logger.log_vm_created(name, config)
                
                messagebox.showinfo("Success", f"VM '{name}' created successfully!")
                self.status_bar.config(text="Ready")
                self.refresh_vm_list()
                self.refresh_delete_combo()
        except Exception as e:
            self.status_bar.config(text="Error")
            messagebox.showerror("Error", f"Failed to create VM:\n{str(e)}")
    
    def refresh_delete_combo(self):
        """Refresh the delete VM combo box."""
        try:
            vms = self.vm_manager.list_vms()
            vm_names = [vm['name'] for vm in vms]
            self.delete_vm_combo['values'] = vm_names
            if vm_names:
                self.delete_vm_combo.current(0)
        except:
            pass
    
    def delete_vm(self):
        """Delete a VM."""
        vm_name = self.delete_vm_combo.get()
        if not vm_name:
            messagebox.showwarning("Warning", "Please select a VM to delete")
            return
        
        if messagebox.askyesno("Confirm", f"Delete VM '{vm_name}'? This action cannot be undone."):
            try:
                delete_files = self.delete_files_var.get()
                self.vm_manager.delete_vm(vm_name, delete_files)
                self.logger.log_vm_deleted(vm_name)
                messagebox.showinfo("Success", f"VM '{vm_name}' deleted successfully!")
                self.refresh_vm_list()
                self.refresh_delete_combo()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete VM:\n{str(e)}")
    
    # Snapshot Methods
    def refresh_snapshot_vm_combo(self):
        """Refresh snapshot VM combo box."""
        try:
            vms = self.vm_manager.list_vms()
            vm_names = [vm['name'] for vm in vms]
            self.snapshot_vm_combo['values'] = vm_names
            if vm_names:
                self.snapshot_vm_combo.current(0)
                self.refresh_snapshots()
        except:
            pass
    
    def refresh_snapshots(self):
        """Refresh snapshot list."""
        vm_name = self.snapshot_vm_combo.get()
        if not vm_name:
            return
        
        try:
            # Clear current items
            for item in self.snapshot_tree.get_children():
                self.snapshot_tree.delete(item)
            
            # Get snapshots
            snapshots = self.snapshot_manager.list_snapshots(vm_name)
            for snap in snapshots:
                self.snapshot_tree.insert('', tk.END, values=(
                    snap.get('name', 'N/A'),
                    snap.get('description', 'N/A'),
                    snap.get('time', 'N/A')
                ))
            
            self.status_bar.config(text=f"Loaded {len(snapshots)} snapshots for {vm_name}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load snapshots:\n{str(e)}")
    
    def create_snapshot_dialog(self):
        """Show create snapshot dialog."""
        vm_name = self.snapshot_vm_combo.get()
        if not vm_name:
            messagebox.showwarning("Warning", "Please select a VM first")
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Create Snapshot")
        dialog.geometry("400x200")
        
        ttk.Label(dialog, text="Snapshot Name:").pack(pady=5)
        name_entry = ttk.Entry(dialog, width=40)
        name_entry.pack(pady=5)
        
        ttk.Label(dialog, text="Description:").pack(pady=5)
        desc_entry = ttk.Entry(dialog, width=40)
        desc_entry.pack(pady=5)
        
        def create():
            name = name_entry.get().strip()
            desc = desc_entry.get().strip()
            
            if not name:
                messagebox.showwarning("Warning", "Please enter a snapshot name")
                return
            
            try:
                self.snapshot_manager.create_snapshot(vm_name, name, desc)
                self.logger.log_snapshot_created(vm_name, name)
                messagebox.showinfo("Success", f"Snapshot '{name}' created!")
                dialog.destroy()
                self.refresh_snapshots()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to create snapshot:\n{str(e)}")
        
        ttk.Button(dialog, text="Create", command=create).pack(pady=10)
    
    def restore_snapshot(self):
        """Restore selected snapshot."""
        vm_name = self.snapshot_vm_combo.get()
        if not vm_name:
            messagebox.showwarning("Warning", "Please select a VM first")
            return
        
        selection = self.snapshot_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a snapshot to restore")
            return
        
        item = self.snapshot_tree.item(selection[0])
        snapshot_name = item['values'][0]
        
        if messagebox.askyesno("Confirm", f"Restore snapshot '{snapshot_name}'?"):
            try:
                self.snapshot_manager.restore_snapshot(vm_name, snapshot_name)
                self.logger.log_snapshot_restored(vm_name, snapshot_name)
                messagebox.showinfo("Success", f"Snapshot '{snapshot_name}' restored!")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to restore snapshot:\n{str(e)}")
    
    def delete_snapshot(self):
        """Delete selected snapshot."""
        vm_name = self.snapshot_vm_combo.get()
        if not vm_name:
            messagebox.showwarning("Warning", "Please select a VM first")
            return
        
        selection = self.snapshot_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a snapshot to delete")
            return
        
        item = self.snapshot_tree.item(selection[0])
        snapshot_name = item['values'][0]
        
        if messagebox.askyesno("Confirm", f"Delete snapshot '{snapshot_name}'?"):
            try:
                self.snapshot_manager.delete_snapshot(vm_name, snapshot_name)
                self.logger.log_event('SNAPSHOT_DELETED', vm_name, {'snapshot_name': snapshot_name})
                messagebox.showinfo("Success", f"Snapshot '{snapshot_name}' deleted!")
                self.refresh_snapshots()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete snapshot:\n{str(e)}")
    
    # Preset Methods
    def refresh_presets(self):
        """Refresh preset list."""
        try:
            # Clear current items
            for item in self.preset_tree.get_children():
                self.preset_tree.delete(item)
            
            # Get presets
            presets = self.config_manager.list_presets()
            for name, preset in presets.items():
                self.preset_tree.insert('', tk.END, values=(
                    name,
                    preset.get('description', ''),
                    ', '.join(preset.get('vms', []))
                ))
            
            self.status_bar.config(text=f"Loaded {len(presets)} presets")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load presets:\n{str(e)}")
    
    def create_preset_dialog(self):
        """Show create preset dialog."""
        dialog = tk.Toplevel(self.root)
        dialog.title("Create Lab Preset")
        dialog.geometry("500x400")
        
        ttk.Label(dialog, text="Preset Name:").pack(pady=5)
        name_entry = ttk.Entry(dialog, width=40)
        name_entry.pack(pady=5)
        
        ttk.Label(dialog, text="Description:").pack(pady=5)
        desc_entry = ttk.Entry(dialog, width=40)
        desc_entry.pack(pady=5)
        
        ttk.Label(dialog, text="Select VMs:").pack(pady=5)
        
        # VM Listbox
        list_frame = ttk.Frame(dialog)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        vm_listbox = tk.Listbox(list_frame, selectmode=tk.MULTIPLE, yscrollcommand=scrollbar.set)
        vm_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=vm_listbox.yview)
        
        # Populate VMs
        vms = self.vm_manager.list_vms()
        for vm in vms:
            vm_listbox.insert(tk.END, vm['name'])
        
        def create():
            name = name_entry.get().strip()
            desc = desc_entry.get().strip()
            
            if not name:
                messagebox.showwarning("Warning", "Please enter a preset name")
                return
            
            selected_indices = vm_listbox.curselection()
            if not selected_indices:
                messagebox.showwarning("Warning", "Please select at least one VM")
                return
            
            selected_vms = [vm_listbox.get(i) for i in selected_indices]
            
            try:
                self.config_manager.create_preset(name, desc, selected_vms)
                messagebox.showinfo("Success", f"Preset '{name}' created!")
                dialog.destroy()
                self.refresh_presets()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to create preset:\n{str(e)}")
        
        ttk.Button(dialog, text="Create", command=create).pack(pady=10)
    
    def run_preset(self):
        """Run selected preset."""
        selection = self.preset_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a preset to run")
            return
        
        item = self.preset_tree.item(selection[0])
        preset_name = item['values'][0]
        
        try:
            preset = self.config_manager.get_preset(preset_name)
            if not preset:
                messagebox.showerror("Error", "Preset not found")
                return
            
            if messagebox.askyesno("Confirm", f"Start all VMs in preset '{preset_name}'?"):
                for vm_name in preset['vms']:
                    self.start_vm_thread(vm_name)
                
                messagebox.showinfo("Info", f"Starting {len(preset['vms'])} VMs from preset '{preset_name}'")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to run preset:\n{str(e)}")
    
    def delete_preset(self):
        """Delete selected preset."""
        selection = self.preset_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a preset to delete")
            return
        
        item = self.preset_tree.item(selection[0])
        preset_name = item['values'][0]
        
        if messagebox.askyesno("Confirm", f"Delete preset '{preset_name}'?"):
            try:
                self.config_manager.delete_preset(preset_name)
                messagebox.showinfo("Success", f"Preset '{preset_name}' deleted!")
                self.refresh_presets()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete preset:\n{str(e)}")
    
    # Logs Methods
    def refresh_logs(self):
        """Refresh session logs."""
        try:
            sessions = self.logger.get_recent_sessions(50)
            
            self.log_text.config(state='normal')
            self.log_text.delete(1.0, tk.END)
            
            for session in sessions:
                log_line = f"[{session['timestamp']}] {session['event_type']} - {session['vm_name']}"
                if session.get('details'):
                    log_line += f" - {session['details']}"
                self.log_text.insert(tk.END, log_line + '\n')
            
            self.log_text.config(state='disabled')
            self.status_bar.config(text=f"Loaded {len(sessions)} log entries")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load logs:\n{str(e)}")
    
    def clear_logs(self):
        """Clear log display."""
        self.log_text.config(state='normal')
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state='disabled')
    
    # Resource Monitor
    def update_resource_monitor(self):
        """Update resource monitor display."""
        try:
            resources = self.resource_manager.get_system_resources()
            
            self.resource_labels['CPU Usage'].config(
                text=f"{resources['cpu_percent']:.1f}% ({resources['cpu_count']} cores)"
            )
            self.resource_labels['Memory'].config(
                text=f"{resources['memory_available_gb']:.1f} GB free / {resources['memory_total_gb']:.1f} GB total ({resources['memory_percent']:.1f}% used)"
            )
            self.resource_labels['Disk'].config(
                text=f"{resources['disk_free_gb']:.1f} GB free / {resources['disk_total_gb']:.1f} GB total ({resources['disk_percent']:.1f}% used)"
            )
            
            # Count running VMs
            vms = self.vm_manager.list_vms()
            running_count = 0
            for vm in vms:
                try:
                    state = self.vm_manager.get_vm_state(vm['name'])
                    if state == 'running':
                        running_count += 1
                except:
                    pass
            
            self.resource_labels['Running VMs'].config(text=f"{running_count} / {len(vms)}")
        except:
            pass
        
        # Schedule next update
        self.root.after(5000, self.update_resource_monitor)
    
    def run(self):
        """Run the GUI application."""
        self.root.mainloop()


if __name__ == '__main__':
    app = VMManagerGUI()
    app.run()
