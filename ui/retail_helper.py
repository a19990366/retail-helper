import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
import re
import subprocess
import shutil
import configparser
from datetime import datetime

from change_server_ip import ChangeServerIpWindow
from change_machine_code import ChangeMachineCodeWindow
from process_killer import ProcessKillerWindow
from port_releaser import PortReleaserWindow
from rsa_pkcs_translator import PkcsTranslatorWindow
from post_woman import PostWomanWindow

from utils.setting_utils import save_settings, load_settings
from utils.ui_utils import on_key_press, center_window

# 主程式
class RetailHelperApp:
    def __init__(self, root, settings):
        self.root = root
        self.settings = settings

        # (一) POS功能區塊
        # 1. POS Setting
        pos1_frame = tk.Frame(root)
        pos1_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

        tk.Label(pos1_frame, text="(一) 修改 POS 設定").grid(row=0, column=0, padx=20, pady=(10, 30), sticky="w")
        ttk.Button(pos1_frame, text="設定IP", command=self.open_server_ip_window, style="Medium.TButton").grid(row=0, column=2, padx=(20, 5), pady=(10, 30))
        ttk.Button(pos1_frame, text="設定機碼", command=self.open_machine_code_window, style="Medium.TButton").grid(row=0, column=3, padx=(20, 10), pady=(10, 30))

        # POS Path
        tk.Label(pos1_frame, text="POS 設定檔路徑：").grid(row=1, column=0, padx=5, pady=(0,20), sticky="e")
        self.pos_path_var = tk.StringVar(value=self.settings.get("pos_path", ""))
        self.pos_path_entry = tk.Entry(pos1_frame, textvariable=self.pos_path_var, width=40)
        self.pos_path_entry.grid(row=1, column=1, padx=5, pady=(0,20))

        ttk.Button(pos1_frame, text="📂", command=self.browse_pos_path, style="Small.TButton", width=2).grid(row=1, column=2, padx=(20, 5), pady=(0,20), sticky="w")
        ttk.Button(pos1_frame, text="開啟目錄", command=self.open_pos_folder, style="Small.TButton").grid(row=1, column=3, padx=(20, 10), pady=(0,20), sticky="w")

        # Change Server IP
        tk.Label(pos1_frame, text="切換 Server IP：").grid(row=2, column=0, padx=5, pady=(10, 30), sticky="e")
        self.server_ip_dict = {server_ip["name"]: server_ip["ip"] for server_ip in self.settings.get("server_ips", [])}
        server_ip_names = list(self.server_ip_dict.keys())
        default_ip_name = server_ip_names[0] if server_ip_names else ""
        self.server_ip_var = tk.StringVar(value=default_ip_name)
        self.server_ip_dropdown = ttk.Combobox(pos1_frame, textvariable=self.server_ip_var, values=server_ip_names, width=38, state="readonly")
        self.server_ip_dropdown.grid(row=2, column=1, padx=5, pady=(10, 30))

        ttk.Button(pos1_frame, text="切換", command=self.save_server_ip_settings, style="Small.TButton").grid(row=2, column=2, padx=(20, 5), pady=(10, 30), sticky="w")
        ttk.Button(pos1_frame, text="切換版本", command=self.save_update_ip_settings, style="Small.TButton").grid(row=2, column=3, padx=(20, 10), pady=(10, 30), sticky="w")

        # Change Machine Code
        tk.Label(pos1_frame, text="POS 機碼(選單)：").grid(row=3, column=0, padx=5, pady=10, sticky="e")
        self.machine_code_dict = {machine_code["name"]: machine_code["machine_code"] for machine_code in self.settings.get("machine_codes", [])}
        machine_code_names = list(self.machine_code_dict.keys())
        default_machine_code_name = machine_code_names[0] if machine_code_names else ""
        self.machine_code_var = tk.StringVar(value=default_machine_code_name)
        self.machine_code_dropdown = ttk.Combobox(pos1_frame, textvariable=self.machine_code_var, values=machine_code_names, width=38, state="readonly")
        self.machine_code_dropdown.grid(row=3, column=1, padx=5, pady=10)
        
        ttk.Button(pos1_frame, text="切換", command=self.save_selected_machine_code, style="Small.TButton").grid(row=3, column=2, padx=(20, 5), pady=10, sticky="w")

        # 輸入欄位
        tk.Label(pos1_frame, text="POS 機碼(手輸)：").grid(row=4, column=0, padx=5, pady=(5, 20), sticky="e")
        self.machine_code_entry = ttk.Entry(pos1_frame, width=40)
        self.machine_code_entry.grid(row=4, column=1, padx=5, pady=(5, 20), sticky="w")
        self.machine_code_entry.bind("<Key>", on_key_press)

        ttk.Button(pos1_frame, text="切換", command=self.save_input_machine_code, style="Small.TButton").grid(row=4, column=2, padx=(20, 5), pady=(5, 20), sticky="w")

        # 2. Other POS Function
        pos2_frame = tk.Frame(root)
        pos2_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)

        ttk.Button(pos2_frame, text="開啟 configure.ini", command=self.open_config, style="Large.TButton").grid(row=0, column=0, padx=(60, 20), pady=5)
        ttk.Button(pos2_frame, text="刪除 invoice.db", command=self.delete_invoice_db, style="Large.TButton").grid(row=0, column=1, padx=20, pady=5)
        ttk.Button(pos2_frame, text="重新生成設定檔", command=self.recreate_config, style="Large.TButton").grid(row=0, column=2, padx=20, pady=5)
        # (二) 其他功能區塊
        other_frame = tk.Frame(root)
        other_frame.grid(row=2, column=0, sticky="nsew", padx=10, pady=10)

        # 3. Other Setting
        tk.Label(other_frame, text="(二) 其他功能(慎用)").grid(row=0, column=0, padx=20, pady=20, sticky="w")

        ttk.Button(other_frame, text="強制關閉程序", command=self.open_process_killer_window, style="Large.TButton").grid(row=1, column=0, padx=(60, 20), pady=(5,30))
        ttk.Button(other_frame, text="釋放 port", command=self.open_port_releaser_window, style="Large.TButton").grid(row=1, column=1, padx=20, pady=(5,30))
        ttk.Button(other_frame, text="RSA PCSK 轉換", command=self.open_rsa_pkcs1_to_pkcs8, style="Large.TButton").grid(row=1, column=2, padx=20, pady=(5,30))
        ttk.Button(other_frame, text="Post Woman", command=self.open_rsa_pkcs1_to_pkcs8, style="Large.TButton").grid(row=1, column=3, padx=20, pady=(5,30))

        center_window(self.root) # 視窗置中
    
    def refresh_dropdowns(self):
        self.settings = load_settings()

        # Refresh server IP dropdown
        self.server_ip_dict = {server_ip["name"]: server_ip["ip"] for server_ip in self.settings.get("server_ips", [])}
        server_ip_names = list(self.server_ip_dict.keys())
        self.server_ip_dropdown['values'] = server_ip_names
        self.server_ip_var.set(server_ip_names[0] if server_ip_names else "")

        # Refresh machine code dropdown
        self.machine_code_dict = {machine_code["name"]: machine_code["machine_code"] for machine_code in self.settings.get("machine_codes", [])}
        machine_code_names = list(self.machine_code_dict.keys())
        self.machine_code_dropdown['values'] = machine_code_names
        self.machine_code_var.set(machine_code_names[0] if machine_code_names else "")

    # 1-1 POS Path
    def browse_pos_path(self):
        pos_path = filedialog.askopenfilename(filetypes=[("Config files", "*.ini"), ("All files", "*.*")])
        if pos_path:
            self.pos_path_var.set(pos_path)
            self.settings["pos_path"] = self.pos_path_var.get()
            save_settings(self.settings)

    def open_pos_folder(self):
        pos_path = self.pos_path_var.get()
        if pos_path:
            folder_path = os.path.dirname(pos_path)
            if os.path.isdir(folder_path):
                if os.name == 'nt':  # Windows
                    os.startfile(folder_path)
                elif sys.platform.startswith('darwin'):  # macOS
                    subprocess.Popen(['open', folder_path])
                elif os.name == 'posix':  # Linux
                    subprocess.Popen(['xdg-open', folder_path])
            else:
                messagebox.showerror("錯誤", "請選擇一個資料夾")

    # 1-2 Change Server/Update IP
    def open_server_ip_window(self):
        ChangeServerIpWindow(self.root, self.settings, self.refresh_dropdowns)

    def save_server_ip_settings(self):
        selected_ip_name = self.server_ip_var.get()
        selected_ip = self.server_ip_dict.get(selected_ip_name)
        if not selected_ip:
            messagebox.showerror("錯誤", "請選擇一個伺服器 IP")
            return

        # 更新 configure.ini
        config_path = self.pos_path_var.get()
        if not os.path.isfile(config_path):
            messagebox.showerror("錯誤", "配置檔案不存在，請確認 POS Path 路徑正確!")
            return
        
        self.update_config_file(config_path, selected_ip, "server_ip")

    def save_update_ip_settings(self):
        selected_ip_name = self.server_ip_var.get()
        selected_ip = self.server_ip_dict.get(selected_ip_name)
        if not selected_ip:
            messagebox.showerror("錯誤", "請選擇一個伺服器 IP")
            return

        # 更新 configure.ini
        config_path = self.pos_path_var.get()
        if not os.path.isfile(config_path):
            messagebox.showerror("錯誤", "配置檔案不存在，請確認 POS Path 路徑正確!")
            return
        
        self.update_config_file(config_path, selected_ip, "update_ip")

    def update_config_file(self, config_path, new_ip, type):
        config = configparser.ConfigParser()
        # 保持鍵名大小寫
        config.optionxform = str
        config.read(config_path, encoding="utf-8")

        if type == "server_ip":
            if "BaseSetting" in config and "ServerIP" in config["BaseSetting"]:
                config["BaseSetting"]["ServerIP"] = "http://" + new_ip + "/posService/openapi"

                # 將修改後的配置寫回文件
                with open(config_path, "w", encoding="utf-8") as file:
                    config.write(file)

                messagebox.showinfo("成功", f"POS ServerIP 已變更為 {new_ip}")
            else:
                messagebox.showerror("錯誤", "配置檔案格式不正確")

        if type == "update_ip":
            if "Version" in config and "ServerIP" in config["Version"]:
                cleaned_ip = re.sub(r":\d+$", "", new_ip)  # 移除冒號及其後的數字部分
                config["Version"]["ServerIP"] = cleaned_ip

                if "ClientVersion" in config["Version"]:
                    config["Version"]["ClientVersion"] = ""

                # 將修改後的配置寫回文件
                with open(config_path, "w", encoding="utf-8") as file:
                    config.write(file)

                messagebox.showinfo("成功", f"POS 版更 IP 已變更為 {cleaned_ip}")
            else:
                messagebox.showerror("錯誤", "配置檔案格式不正確")
    
    # 1-3 Change Machine Code
    def open_machine_code_window(self):
        ChangeMachineCodeWindow(self.root, self.settings, self.refresh_dropdowns)

    def save_selected_machine_code(self):
        # 取得下拉選單中選擇的機碼名稱
        selected_machine_code_name = self.machine_code_var.get()

        # 取得對應的機碼
        machine_code = self.machine_code_dict.get(selected_machine_code_name)

        self.update_machine_code(machine_code)

    def save_input_machine_code(self):
        machine_code = self.machine_code_entry.get().strip()

        self.update_machine_code(machine_code)

    def update_machine_code(self, machine_code):
        if machine_code:
            # 執行 reg add 命令
            reg_command = f'reg add "HKEY_LOCAL_MACHINE\\SOFTWARE\\WOW6432Node\\Digiwin" /v "CloudPosMachineID" /t REG_SZ /d "{machine_code}" /f'
            try:
                subprocess.run(reg_command, check=True, shell=True)
                messagebox.showinfo("成功", f"機碼: {machine_code} 註冊成功!")
            except subprocess.CalledProcessError as e:
                messagebox.showinfo("錯誤", f"修改機碼: {machine_code} 時發生錯誤, 原因: {e}")
        else:
            messagebox.showinfo("錯誤", f"未找到對應機碼!")

    # 2-1 Open configure.ini
    def open_config(self):
        file_path = self.pos_path_var.get()

        if not os.path.exists(file_path):
            messagebox.showerror("錯誤", f"找不到檔案：{file_path}")
            return

        try:
            if os.name == "nt":  # Windows
                os.startfile(file_path)
            else:  # macOS/Linux
                subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", file_path])
        except Exception as e:
            messagebox.showerror("錯誤", f"無法開啟檔案：{e}")

    # 2-2 Delete invoice.db
    def delete_invoice_db(self): 
        config_path = self.pos_path_var.get()
        config_dir = os.path.dirname(config_path)
        invoice_db_path = os.path.join(config_dir, 'invoice.db')

        confirm = messagebox.askyesno("提示", f"您確定要刪除 {invoice_db_path} 嗎？")
        if confirm:
            if os.path.isfile(invoice_db_path):
                try:
                    os.remove(invoice_db_path)
                    messagebox.showinfo("成功", f"已成功刪除檔案: {invoice_db_path}")
                except Exception as e:
                    messagebox.showerror("錯誤", f"刪除檔案時發生錯誤: {e}")
            else:
                messagebox.showerror("錯誤", f"檔案 {invoice_db_path} 不存在")

    # 2-3 Recreate configure.ini
    def recreate_config(self):
        confirm = messagebox.askyesno("提示", f"要重新生成設定檔 configure.ini 嗎？確認後會為您備份舊的設定檔! ")
        if confirm:
            config_path = self.pos_path_var.get()  # 取得配置檔的路徑
            if os.path.exists(config_path):
                # 1. 把原本的配置檔重命名為備份檔案，使用時間戳
                timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
                backup_config_path = f"{os.path.splitext(config_path)[0]}-{timestamp}.ini"
                shutil.move(config_path, backup_config_path)  # 重命名為備份檔案
                
                # 2. 使用 configparser 創建一個新的配置檔案
                config = configparser.ConfigParser()
                config.optionxform = str

                # 定義新配置檔案的內容
                config['BaseSetting'] = {
                    'ServerIP': 'http://10.40.46.157:8060/posService/openapi',
                    'LangType': 'zh_TW',
                    '//HttpProxy': '127.0.0.1:8888'
                }

                config['Version'] = {
                    'ServerIP': '10.40.46.157',
                    '//ServerPort': '8677',
                    'ClientVersion': ''
                }

                config['PrinterSvrSetting'] = {
                    'KitchenPrinterSvrIp': '',
                    'KitchenPrinterSvrPort': ''
                }

                # 寫入新的配置檔案
                with open(config_path, 'w') as configfile:
                    config.write(configfile)

                messagebox.showinfo("成功", f"已成功生成 ini 檔案: {config_path}")

    # 3-1 Process Killer
    def open_process_killer_window(self):
        ProcessKillerWindow(self.root)

    # 3-2 Port Releaser
    def open_port_releaser_window(self):
        PortReleaserWindow(self.root)

    # 3-3 RSA PKCS#1 → PKCS#8 Translate
    def open_rsa_pkcs1_to_pkcs8(self):
        PkcsTranslatorWindow(self.root)

    # 3-4 Post Woman
    def open_rsa_pkcs1_to_pkcs8(self):
        PostWomanWindow(self.root)
