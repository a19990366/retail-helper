import tkinter as tk
import pyuac

# 寫入依賴路徑
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'ui'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'utils'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'store'))

from ui.retail_helper import RetailHelperApp
from utils.setting_utils import load_settings
from utils.ui_utils import init_styles

def main():
    print("Welcome to the Retail Helper Tool!")

    # 初始化 tkinter 根視窗
    root = tk.Tk()
    root.title("新零售小工具1.4 By 軒齊")

    # 初始化介面樣式
    init_styles(root)

    # 初始化 RetailHelperApp 並傳遞 root 給它
    app = RetailHelperApp(root, load_settings())

    # 開始 tkinter 主循環
    root.mainloop()

if __name__ == "__main__":
    if not pyuac.isUserAdmin():
        print("Re-launching as admin!")
        pyuac.runAsAdmin()
    else:
        main()