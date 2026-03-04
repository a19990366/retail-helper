import tkinter as tk
from tkinter import ttk, messagebox, Scrollbar

from utils.setting_utils import save_settings
from utils.ui_utils import on_key_press, center_window, init_sub_window

class PostWomanWindow:
    def __init__(self, master, settings, refresh_dropdowns_callback):
        self.master = init_sub_window(master, "Post Woman")

        center_window(master, self.master) # 視窗置中
