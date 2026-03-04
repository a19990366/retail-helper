
import tkinter as tk
import tkinter.font as tkFont
from tkinter import ttk
import ctypes
import os
import sys

from ctypes.wintypes import HWND, DWORD

from store.ui_setting import State
store = State()

# 加載必要的 DLL
if os.name == "nt":
    user32 = ctypes.WinDLL('user32', use_last_error=True)
    imm32 = ctypes.WinDLL('imm32', use_last_error=True)

def init_styles(root):

    # 1. 設置 icon
    if getattr(sys, 'frozen', False):
        icon_path = os.path.join(sys._MEIPASS, 'assets', 'logo.ico')
    else:
        icon_path = 'assets/logo.ico'

    root.iconbitmap(icon_path)
    store.set("icon_path", icon_path)

    # 2. 設置 button 樣式
    style = ttk.Style()
    style.configure(
        "Small.TButton",
        width=8,
        padding=(3, 3)
    )
    style.configure(
        "Medium.TButton",
        width=12,
        padding=(5, 5)
    )
    style.configure(
        "Large.TButton",
        width=16,
        padding=(8, 8)
    )

    # 按下時的顏色
    style.map(
        "Small.TButton",
        background=[("active", "#4682B4")],  # 按下效果
        foreground=[("disabled", "grey")]   # 禁用效果
    )

    # 3. 設置全局字體
    store.set("font_family", "Microsoft JhengHei, Microsoft YaHei, Arial")
    default_font = tkFont.nametofont("TkDefaultFont")  # 取得預設字體
    default_font.configure(family=store.get("font_family"), size=12)  # 設定字體為 Arial，大小為 12
    root.option_add("*Font", default_font)  # 套用到所有小部件


def on_key_press(event):
    if os.name == "nt":
        # 取得前景視窗句柄
        curr_window = user32.GetForegroundWindow()

        # 取得該視窗的輸入法上下文
        himc = imm32.ImmGetContext(curr_window)

        # 初始化變數來存儲輸入法狀態
        conversion = DWORD()
        sentence = DWORD()
    
        # 獲取輸入法狀態
        if imm32.ImmGetConversionStatus(himc, ctypes.byref(conversion), ctypes.byref(sentence)):
            # 判斷是否處於中文模式
            if conversion.value & 1:  # 1 表示中文輸入模式
                valid_chars = [".", "#", "$", "%", "&", "("]

                if event.char in valid_chars:
                    event.widget.insert(tk.INSERT, event.char)

        # 釋放輸入法上下文
        imm32.ImmReleaseContext(curr_window, himc)

def center_window(master: tk.Tk, window: tk.Toplevel=None):
    if window is None:
        # 主視窗置中邏輯
        master.update_idletasks()  # 更新視窗尺寸資訊

        width = master.winfo_width()  # 取得主視窗寬度
        height = master.winfo_height()  # 取得主視窗高度

        screen_width = master.winfo_screenwidth()  # 螢幕寬度
        screen_height = master.winfo_screenheight()  # 螢幕高度

        x = (screen_width // 2) - (width // 2)  # 計算主視窗的X座標
        y = (screen_height // 2) - (height // 2)  # 計算主視窗的Y座標

        # 設定主視窗位置
        master.geometry(f"+{x}+{y}")
    else:
        # 設置子視窗相對於主視窗置中
        master.update_idletasks()  # 更新主視窗尺寸資訊
        window.update_idletasks()  # 更新子視窗尺寸資訊

        master_x = master.winfo_rootx()  # 主視窗的X座標
        master_y = master.winfo_rooty()  # 主視窗的Y座標
        master_width = master.winfo_width()  # 主視窗寬度
        master_height = master.winfo_height()  # 主視窗高度

        window_width = window.winfo_width()  # 子視窗寬度
        window_height = window.winfo_height()  # 子視窗高度

        # 計算子視窗的位置，使其在主視窗中心
        x = master_x + (master_width // 2) - (window_width // 2)
        y = master_y + (master_height // 2) - (window_height // 2)

        window.geometry(f"+{x}+{y}")  # 設定子視窗位置

def init_sub_window(main_window: tk.Tk, title: str) -> tk.Toplevel:
    sub_window = tk.Toplevel(main_window)
    sub_window.title(title)
    sub_window.focus()
    try:
        sub_window.iconbitmap(store.get("icon_path"))
    except Exception as e:
        print(f"設定圖標失敗: {e}")
    return sub_window
