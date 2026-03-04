import json
import os

# 設定檔路徑
SETTINGS_FILE = "settings.json"

# 儲存設定
def save_settings(settings):
    with open(SETTINGS_FILE, "w", encoding="utf-8") as file:  # 指定以 UTF-8 編碼寫入
        json.dump(settings, file, ensure_ascii=False, indent=4)  # 保留非 ASCII 字元，例如中文

# 載入設定
def load_settings():
    if os.path.exists(SETTINGS_FILE):
        with open(SETTINGS_FILE, "r", encoding="utf-8") as file:  # 指定以 UTF-8 編碼讀取
            return json.load(file)
    return {}