import tkinter as tk
from tkinter import ttk, messagebox
import socket
import psutil

from utils.ui_utils import on_key_press, center_window, init_sub_window

class PortReleaserWindow:
    def __init__(self, master):
        self.master = init_sub_window(master, "Port Releaser")

        tk.Label(self.master, text="port：").grid(row=0, column=0, padx=5, pady=30, sticky="e")
        self.port_entry = ttk.Entry(self.master, width=10)
        self.port_entry.grid(row=0, column=1, padx=5, pady=30, sticky="w")
        self.port_entry.bind("<Key>", on_key_press)

        ttk.Button(self.master, text="釋放", command=self.release_port, style="Small.TButton").grid(row=0, column=2, padx=(10, 5), pady=30)

        center_window(master, self.master) # 視窗置中

    def release_port(self):
        # Get the port number from the input field
        port_str = self.port_entry.get().strip()

        # Validate the port number
        if not port_str.isdigit():
            messagebox.showerror("錯誤", "port須填入數字", parent=self.master)
            return
        
        port = int(port_str)

        # Check if the port is in use
        if self.check_port_in_use(port):
            result = self.kill_process_on_port(port)
            messagebox.showinfo("資訊", result, parent=self.master)
        else:
            messagebox.showinfo("資訊", f"port: {port} 未使用", parent=self.master)

    def check_port_in_use(self, port):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            return s.connect_ex(('localhost', port)) == 0

    def kill_process_on_port(self, port):
        for proc in psutil.process_iter(['pid', 'name']):
            try:
                # Get network connections for the process
                for conn in proc.net_connections(kind='inet'):
                    if conn.laddr.port == port:
                        proc.terminate()  # Attempt graceful termination
                        proc.wait(timeout=3)  # Wait for termination, if possible
                        return f"已終止程式 PID {proc.info['pid']} (Name: {proc.info['name']}) !"
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                # Handle processes that might have already terminated or for which you lack permissions
                continue
        return f"port: {port} 未使用"
