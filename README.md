#-------------------------------#
# retail-helper made by jimliu  #
# Easy function for retail test #
# @since 2024-11-19             #
#-------------------------------#

# 使用說明:
1. 請先設定IP, 機碼和POS設定檔路徑
2. 點擊切換，會替換該POS路徑底下 configure.ini 的內容
3. 切換 ServerIP 有兩個切換按鈕, 其功能分別為:
    - 切換按鈕: POS 服務IP位置, 替換 [BaseSetting] ServerIP
    - 切換版本按鈕: POS 更新伺服器的IP位置, 替換 [Version] ServerIP
4. ServerIP 替換若失敗, 請點擊 "重新生成設定檔", 會將您舊的設定檔進行備份, 並產生新的 configure.ini
5. 其他功能皆會對 Windows 系統執行 admin 指令, 請小心使用!

# 建置說明:
- VS code 執行 Run Task: Build Application
- CMD 執行 pyinstaller retail-helper.spec

# Version 1.4 (2025-07-11)
- Added "Open Folder" button

# Version 1.3 (2025-04-01)
- Added RSA PKCS Translator tool window
    - Supports converting PKCS#1 private keys to PKCS#8 format

# Version 1.2 (2024-11-20)
- Fix issue where sub-windows only appeared on the primary monitor. Now, sub-windows follow the main window's monitor when displayed.

# Version 1.1 (2024-11-20)
- Main View
    - Modify the description for Change ServerIP.
    - Add width to function buttons.
    - Add button "Recreate Configure"
- Setting ServerIP View & Setting Machine Code View
    - Use TreeView for a more visually appealing UI.
    - Clear values when the "Add" button is pressed.
- Add State File
    - Introduce a State file to manage instance variables.
- Auto Re-launching as admin
- tk.Button -> ttk.Button & add Button Style <Small.TButton>, <Medium.TButton>, <Large.TButton>

# Version 1.0 (2024-11-19)
- Add functions:
    (一) POS Setting
        1. POS Path
        2. Setting ServerIP View
        3. Setting Machine Code View
        4. Change ServerIP/[Version] ServerIP
        5. Change Machine Code - Select
        6. Change Machine Code - Input
        7. Open configure.ini
        8. Delete invoice.db
    (二) Other Setting
        1. Process Killer
        2. Port Releaser
