import tkinter as tk
from threading import Thread
from mitmproxy import options
from mitmproxy.tools.dump import DumpMaster
import asyncio

from utils.ui_utils import on_key_press, center_window, init_sub_window
from utils.proxy_utils import set_windows_proxy, disable_windows_proxy, install_mitmproxy_cert
from module.proxy_interceptor_addon import InterceptorAddon

class ReddlerWindow:
    def __init__(self, master):
        self.master = init_sub_window(master, "Reddler")

        # 初始化代理線程和 DumpMaster
        self.proxy_thread = None
        self.proxy = None

        # 設定 Windows 代理和證書
        self.proxy_ip = "127.0.0.1"
        self.proxy_port = 6079
        set_windows_proxy(f"{self.proxy_ip}:{self.proxy_port}")
        install_mitmproxy_cert()

        # Text box to display HTTP data
        self.text_box = tk.Text(self.master, height=20, width=80)
        self.text_box.grid(row=0, column=0, sticky="nsew")  # 改用 grid

        # 確保窗口尺寸可調整
        self.master.grid_rowconfigure(0, weight=1)
        self.master.grid_columnconfigure(0, weight=1)

        # Start the proxy
        self.start_proxy()

        # Bind close event
        self.master.protocol("WM_DELETE_WINDOW", self.on_close)

        center_window(master, self.master) # 視窗置中

    def start_proxy(self):
        async def proxy_runner():
            opts = options.Options(listen_host=self.proxy_ip, listen_port=self.proxy_port)
            self.proxy = DumpMaster(opts)
            addon = InterceptorAddon(self.text_box)  # 創建自定義插件
            self.proxy.addons.add(addon)  # 添加插件

            try:
                await self.proxy.run()
            except asyncio.CancelledError:
                self.proxy.shutdown()

        def start_loop():
            asyncio.run(proxy_runner())

        self.proxy_thread = Thread(target=start_loop, daemon=True)
        self.proxy_thread.start()

    def stop_proxy(self):
        if self.proxy:
            self.proxy.shutdown()  # 停止代理
        if self.proxy_thread and self.proxy_thread.is_alive():
            self.proxy_thread.join()  # 等待代理線程結束
        disable_windows_proxy()

    def on_close(self):
        self.stop_proxy()
        self.master.destroy()  # 關閉窗口
