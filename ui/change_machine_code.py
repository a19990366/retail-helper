import tkinter as tk
from tkinter import ttk, messagebox, Scrollbar

from utils.setting_utils import save_settings
from utils.ui_utils import on_key_press, center_window, init_sub_window

class ChangeMachineCodeWindow:
    def __init__(self, master, settings, refresh_dropdowns_callback):
        self.master = init_sub_window(master, "POS Machine Code 設定")

        self.settings = settings
        self.refresh_dropdowns = refresh_dropdowns_callback

        # 輸入欄位
        tk.Label(self.master, text="名稱：").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.name_entry = ttk.Entry(self.master, width=40)
        self.name_entry.grid(row=0, column=1, padx=5, pady=5, sticky="w")
        self.name_entry.bind("<Key>", on_key_press)

        tk.Label(self.master, text="機碼：").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.machine_code_entry = ttk.Entry(self.master, width=40)
        self.machine_code_entry.grid(row=1, column=1, padx=5, pady=5, sticky="w")
        self.machine_code_entry.bind("<Key>", on_key_press)

        tk.Label(self.master, text="描述：").grid(row=2, column=0, padx=5, pady=5, sticky="e")
        self.desc_entry = ttk.Entry(self.master, width=40)
        self.desc_entry.grid(row=2, column=1, padx=5, pady=5, sticky="w")
        self.desc_entry.bind("<Key>", on_key_press)

        # TreeView 顯示區域
        treeview_frame = tk.Frame(self.master)
        treeview_frame.grid(row=3, column=0, columnspan=2, padx=5, pady=5, sticky="nsew")

        # 垂直滾動條
        self.listbox_vsb = Scrollbar(treeview_frame, orient="vertical")
        self.listbox_vsb.grid(row=0, column=1, sticky="ns")

        # TreeView
        self.treeview = ttk.Treeview(treeview_frame, columns=("name", "machine_code", "desc"), show="headings",
                                      yscrollcommand=self.listbox_vsb.set)
        self.treeview.grid(row=0, column=0, sticky="nsew")

        # 配置滾動條
        self.listbox_vsb.config(command=self.treeview.yview)

        # 設定列標題
        self.treeview.heading("name", text="名稱", anchor="w")
        self.treeview.heading("machine_code", text="機碼", anchor="w")
        self.treeview.heading("desc", text="描述", anchor="w")

        self.treeview.column("name", width=150, anchor="w")
        self.treeview.column("machine_code", width=300, anchor="w")
        self.treeview.column("desc", width=170, anchor="w")

        self.load_machine_code_list()

        # 移動按鈕
        ttk.Button(self.master, text="上移", command=self.move_up, style="Small.TButton").grid(row=3, column=2, padx=5, pady=5, sticky="n")
        ttk.Button(self.master, text="下移", command=self.move_down, style="Small.TButton").grid(row=3, column=2, padx=5, pady=5, sticky="s")

        # 新增/刪除按鈕
        ttk.Button(self.master, text="新增", command=self.add_machine_code, style="Small.TButton").grid(row=0, column=2, padx=5, pady=5)
        ttk.Button(self.master, text="刪除", command=self.delete_machine_code, style="Small.TButton").grid(row=1, column=2, padx=5, pady=5)

        center_window(master, self.master) # 視窗置中

    def load_machine_code_list(self):
        # 清空 Treeview 現有項目
        for row in self.treeview.get_children():
            self.treeview.delete(row)

        for server in self.settings.get("machine_codes", []):
            self.treeview.insert("", "end", values=(server["name"], server["machine_code"], server["desc"]))

    def add_machine_code(self):
        name = self.name_entry.get().strip()
        machine_code = self.machine_code_entry.get().strip()
        desc = self.desc_entry.get().strip()

        if not name or not machine_code:
            messagebox.showerror("錯誤", "名稱和機碼為必填項", parent=self.master)
            return

        # 檢查名稱是否已存在
        if any(server["name"] == name for server in self.settings.get("machine_codes", [])):
            messagebox.showerror("錯誤", f"名稱 '{name}' 已存在，請使用其他名稱", parent=self.master)
            return

        new_entry = {"name": name, "machine_code": machine_code, "desc": desc}
        self.settings.setdefault("machine_codes", []).append(new_entry)

        # 保存設定至 settings.json
        save_settings(self.settings)

        # 更新列表顯示
        self.load_machine_code_list()

        # 呼叫 call_back 刷新主頁選單
        self.refresh_dropdowns()

        # 清除輸入框內容
        self.name_entry.delete(0, tk.END)
        self.machine_code_entry.delete(0, tk.END)
        self.desc_entry.delete(0, tk.END)

    def delete_machine_code(self):
        selected = self.treeview.selection()
        if not selected:
            messagebox.showerror("錯誤", "請選擇要刪除的項目", parent=self.master)
            return

        # 顯示確認刪除對話框
        confirm = messagebox.askyesno("提示", "您確定要刪除這個機碼嗎？", parent=self.master)
        if confirm:  # 如果使用者選擇 Yes
            selected_item = selected[0]

            # 刪除對應的設定
            selected_index = self.treeview.index(selected_item)
            del self.settings["machine_codes"][selected_index]

            # 保存設定至 settings.json
            save_settings(self.settings)

            self.treeview.delete(selected_item)

            # 呼叫 call_back 刷新主頁選單
            self.refresh_dropdowns()

    def move_up(self):
        selected = self.treeview.selection()
        if not selected:
            messagebox.showerror("錯誤", "請選擇要移動的項目", parent=self.master)
            return

        selected_item = selected[0]
        index = self.treeview.index(selected_item)
        if index > 0:  # 保證不會移動到最上方
            # 交換當前選中的項目與上一個項目的位置
            self.settings["machine_codes"][index], self.settings["machine_codes"][index - 1] = \
                self.settings["machine_codes"][index - 1], self.settings["machine_codes"][index]

            # 保存設定並更新顯示
            save_settings(self.settings)
            self.load_machine_code_list()

            # 保持選中項目
            self.treeview.selection_set(self.treeview.get_children()[index - 1])

            # 呼叫 call_back 刷新主頁選單
            self.refresh_dropdowns()

    def move_down(self):
        selected = self.treeview.selection()
        if not selected:
            messagebox.showerror("錯誤", "請選擇要移動的項目", parent=self.master)
            return

        selected_item = selected[0]
        index = self.treeview.index(selected_item)
        if index < len(self.settings["machine_codes"]) - 1:  # 保證不會移動到最後方
            # 交換當前選中的項目與下一個項目的位置
            self.settings["machine_codes"][index], self.settings["machine_codes"][index + 1] = \
                self.settings["machine_codes"][index + 1], self.settings["machine_codes"][index]

            # 保存設定並更新顯示
            save_settings(self.settings)
            self.load_machine_code_list()

            # 保持選中項目
            self.treeview.selection_set(self.treeview.get_children()[index + 1])

            # 呼叫 call_back 刷新主頁選單
            self.refresh_dropdowns()
