import tkinter as tk
from tkinter import ttk, messagebox
import psutil
import subprocess

from utils.ui_utils import on_key_press, center_window, init_sub_window

class ProcessKillerWindow:
    def __init__(self, master):
        self.master = init_sub_window(master, "Process Killer")

        # 搜尋框和按鈕
        tk.Label(self.master, text="輸入進程名稱：").grid(row=0, column=0, padx=5, pady=10)
        self.search_entry = tk.Entry(self.master, width=30)
        self.search_entry.grid(row=0, column=1, padx=5, pady=10)
        self.search_entry.bind("<Key>", on_key_press)

        # 搜尋按鈕
        self.search_button = ttk.Button(self.master, text="搜尋", command=self.search_processes, style="Small.TButton")
        self.search_button.grid(row=0, column=2, padx=5, pady=10)

        # 創建一個Frame來容納Listbox和Scrollbar
        frame = tk.Frame(self.master)
        frame.grid(row=1, column=0, columnspan=3, padx=5, pady=10)

        # Listbox顯示進程
        self.process_listbox = tk.Listbox(frame, width=50, height=10)
        self.process_listbox.pack(side=tk.LEFT, fill=tk.Y)

        # 垂直Scrollbar
        self.scrollbar = tk.Scrollbar(frame, orient=tk.VERTICAL, command=self.process_listbox.yview)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # 配置Listbox以使用Scrollbar
        self.process_listbox.config(yscrollcommand=self.scrollbar.set)

        # 關閉選中進程的按鈕
        self.kill_button = ttk.Button(self.master, text="關閉選中程式", command=self.kill_process, style="Small.TButton")
        self.kill_button.grid(row=2, column=0, columnspan=3, pady=10)

        # 初始時刷新進程列表
        self.search_processes()
        center_window(master, self.master) # 視窗置中

    def search_processes(self):
        # 清空listbox
        self.process_listbox.delete(0, tk.END)

        # 取得所有進程
        search_term = self.search_entry.get().lower()
        for proc in psutil.process_iter(['pid', 'name']):
            try:
                if search_term in proc.info['name'].lower():
                    self.process_listbox.insert(tk.END, f"{proc.info['name']} (PID: {proc.info['pid']})")
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                pass

    def kill_process(self):
        selected = self.process_listbox.curselection()
        if not selected:
            messagebox.showwarning("警告", "請選擇一個程序來關閉！", parent=self.master)
            return

        # 取得選中的程序
        selected_process_info = self.process_listbox.get(selected[0])
        name = selected_process_info.split("(PID: ")[0].strip(")")
        pid = int(selected_process_info.split("(PID: ")[1].strip(")"))

        confirm = messagebox.askyesno("提示", f"您確定要關閉 {pid}: {name} 嗎？", parent=self.master)
        if confirm:
            # 強制關閉進程
            try:
                subprocess.run(["taskkill", "/PID", str(pid), "/F"], check=True)
                messagebox.showinfo("成功", f"已強制關閉進程 PID {pid}", parent=self.master)
            except subprocess.CalledProcessError:
                messagebox.showerror("錯誤", f"無法關閉進程 PID {pid}", parent=self.master)
            except Exception as e:
                messagebox.showerror("錯誤", f"發生錯誤: {e}", parent=self.master)
