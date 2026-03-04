import tkinter as tk
from mitmproxy import http

class InterceptorAddon:
    def __init__(self, text_box: tk.Text):
        self.text_box = text_box

    def request(self, flow: http.HTTPFlow):
        # 攔截 HTTP 請求
        headers = flow.request.headers
        body = flow.request.content.decode("utf-8", errors="replace") if flow.request.content else "(No Body)"
        
        # 更新 Tkinter 文本框
        self.text_box.insert(tk.END, f"=== HTTP Request ===\n")
        self.text_box.insert(tk.END, f"URL: {flow.request.url}\n")
        self.text_box.insert(tk.END, f"Headers:\n{headers}\n")
        self.text_box.insert(tk.END, f"Body:\n{body}\n")
        self.text_box.insert(tk.END, f"===================\n\n")
        self.text_box.see(tk.END)  # 滾動到最後

    def response(self, flow: http.HTTPFlow):
        # 攔截 HTTP 響應
        headers = flow.response.headers
        body = flow.response.content.decode("utf-8", errors="replace") if flow.response.content else "(No Body)"

        # 更新 Tkinter 文本框
        self.text_box.insert(tk.END, f"=== HTTP Response ===\n")
        self.text_box.insert(tk.END, f"URL: {flow.request.url}\n")
        self.text_box.insert(tk.END, f"Headers:\n{headers}\n")
        self.text_box.insert(tk.END, f"Body:\n{body}\n")
        self.text_box.insert(tk.END, f"=====================\n\n")
        self.text_box.see(tk.END)  # 滾動到最後