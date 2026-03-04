import base64
import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.backends import default_backend
from utils.ui_utils import on_key_press, center_window, init_sub_window

class PkcsTranslatorWindow:
    def __init__(self, master):
        self.master = init_sub_window(master, "PKCS Translator")
        self.master.geometry("900x680")

        label1 = tk.Label(self.master, text="輸入 PKCS#1 私鑰：")
        label1.pack(pady=(10, 5))

        self.input_text = scrolledtext.ScrolledText(self.master, height=15, width=120)
        self.input_text.pack(padx=10, pady=5)

        convert_btn = ttk.Button(self.master, text="轉換 →", command=self.on_convert)
        convert_btn.pack(pady=10)

        label2 = tk.Label(self.master, text="轉換後的 PKCS#8 私鑰：")
        label2.pack(pady=5)

        self.output_text = scrolledtext.ScrolledText(self.master, height=15, width=120)
        self.output_text.pack(padx=10, pady=5)

        btn_frame = tk.Frame(self.master)
        btn_frame.pack(pady=(5, 10))

        copy_all_btn = ttk.Button(btn_frame, text="全部複製", command=self.copy_all)
        copy_all_btn.grid(row=0, column=0, padx=10)

        copy_base64_btn = ttk.Button(btn_frame, text="複製 Base64", command=self.copy_base64)
        copy_base64_btn.grid(row=0, column=1, padx=10)

        center_window(master, self.master)

    def convert_pkcs1_to_pkcs8(self, pkcs1_pem):
        try:
            private_key = serialization.load_pem_private_key(
                pkcs1_pem.encode(),
                password=None,
                backend=default_backend()
            )

            pkcs8_key = private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.PKCS8,
                encryption_algorithm=serialization.NoEncryption()
            )

            return pkcs8_key.decode()
        except Exception as e:
            messagebox.showerror("錯誤", f"轉換失敗：{e}", parent=self.master)
            return ""

    def on_convert(self):
        pkcs1_input = self.input_text.get("1.0", tk.END).strip()
        if not pkcs1_input:
            messagebox.showwarning("警告", "請貼上 PKCS#1 私鑰", parent=self.master)
            return
        pkcs8_output = self.convert_pkcs1_to_pkcs8(pkcs1_input)
        self.output_text.delete("1.0", tk.END)
        self.output_text.insert(tk.END, pkcs8_output)

    def copy_all(self):
        content = self.output_text.get("1.0", tk.END).strip()
        if content:
            self.master.clipboard_clear()
            self.master.clipboard_append(content)
            messagebox.showinfo("已複製", "已複製整段 PKCS#8 私鑰", parent=self.master)

    def copy_base64(self):
        content = self.output_text.get("1.0", tk.END).strip()
        base64_only = "".join(line for line in content.splitlines() if "PRIVATE KEY" not in line)
        if base64_only:
            self.master.clipboard_clear()
            self.master.clipboard_append(base64_only)
            messagebox.showinfo("已複製", "已複製純 Base64 內容", parent=self.master)