import winreg
import os
import subprocess
import sys

def set_windows_proxy(proxy_address):
    """
    設置 Windows 系統代理。
    :param proxy_address: 代理地址，例如 "127.0.0.1:6079"
    """
    reg_path = r"Software\Microsoft\Windows\CurrentVersion\Internet Settings"
    try:
        # 打開註冊表項
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, reg_path, 0, winreg.KEY_SET_VALUE) as key:
            # 啟用代理
            winreg.SetValueEx(key, "ProxyEnable", 0, winreg.REG_DWORD, 1)
            # 設置代理地址
            winreg.SetValueEx(key, "ProxyServer", 0, winreg.REG_SZ, proxy_address)
            print(f"已啟用系統代理: {proxy_address}")
    except Exception as e:
        print(f"設置代理失敗: {e}")

def disable_windows_proxy():
    """
    禁用 Windows 系統代理。
    """
    reg_path = r"Software\Microsoft\Windows\CurrentVersion\Internet Settings"
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, reg_path, 0, winreg.KEY_SET_VALUE) as key:
            # 禁用代理
            winreg.SetValueEx(key, "ProxyEnable", 0, winreg.REG_DWORD, 0)
            print("已禁用系統代理")
    except Exception as e:
        print(f"禁用代理失敗: {e}")

def is_cert_installed(cert_path):
    """檢查證書是否已安裝"""
    try:
        # 使用 certutil 命令檢查證書是否已經安裝
        result = subprocess.run(
            ["certutil", "-store", "root", cert_path],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE
        )
        if "Certificate not found" in result.stderr.decode():
            return False  # 證書未找到
        return True  # 證書已安裝
    except subprocess.CalledProcessError as e:
        print(f"檢查證書安裝狀況時發生錯誤: {e}")
        return False


def install_mitmproxy_cert():
    # Mitmproxy 根證書的存儲路徑
    mitmproxy_cert_path = os.path.expanduser("~/.mitmproxy/mitmproxy-ca-cert.pem")
    if not os.path.exists(mitmproxy_cert_path):
        print("Mitmproxy 根證書未找到，請先運行 Mitmproxy 並生成證書。")
        return

    # 檢查證書是否已安裝
    if is_cert_installed(mitmproxy_cert_path):
        print("Mitmproxy 根證書已經安裝過了，無需重複安裝。")
        return

    # 使用 certutil 工具將證書安裝到受信任的根證書庫
    try:
        # 對於 Windows
        subprocess.run(["certutil", "-addstore", "root", mitmproxy_cert_path], check=True)
        print("Mitmproxy 根證書已成功安裝到受信任的根證書庫。")
    except subprocess.CalledProcessError as e:
        print(f"安裝證書失敗: {e}")
        sys.exit(1)
