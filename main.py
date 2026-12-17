import tkinter as tk
from tkinter import messagebox, simpledialog
import winreg
import json
import os
import hashlib
import ctypes

APP_NAME = "Proteksi Warnet - Client v2"
BACKUP_FILE = "backup_policy.json"
CONFIG_FILE = "admin_config.json"

# ======================================================
# GANTI PASSWORD DI SINI SEBELUM BUILD
# Password default: warnet123
# Cara ganti: ganti teks di dalam tanda kutip di bawah
# ======================================================
DEFAULT_PASSWORD = "warnet123"

def hash_password(pw: str):
    return hashlib.sha256(pw.encode()).hexdigest()

def get_admin_hash():
    # Kalau sudah pernah ganti password, ambil dari file config
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE) as f:
                data = json.load(f)
                return data.get("admin_hash")
        except:
            pass
    return hash_password(DEFAULT_PASSWORD)

def cek_password():
    pw = simpledialog.askstring("Password Admin", "Masukkan Password Admin:", show="*")
    if pw is None:
        return False
    if hash_password(pw) == get_admin_hash():
        return True
    messagebox.showerror("Salah", "Password Admin salah!")
    return False

def ganti_password():
    if not cek_password():
        return
    baru1 = simpledialog.askstring("Ganti Password", "Password Baru:", show="*")
    if not baru1:
        return
    baru2 = simpledialog.askstring("Ganti Password", "Ulangi Password Baru:", show="*")
    if baru1 != baru2:
        messagebox.showerror("Gagal", "Password baru tidak sama!")
        return
    with open(CONFIG_FILE, "w") as f:
        json.dump({"admin_hash": hash_password(baru1)}, f)
    messagebox.showinfo("Sukses", "Password Admin berhasil diganti!\nFile config tersimpan di samping .exe")

# ======================================================
# DAFTAR POLICY - Hanya HKCU = Hanya akun yang login
# Setara gpedit.msc > User Configuration
# ======================================================
POLICIES = [
    # 1. Matikan Control Panel & Settings
    (r"Software\Microsoft\Windows\CurrentVersion\Policies\Explorer", "NoControlPanel", 1),
    # 2. Matikan Registry Editor
    (r"Software\Microsoft\Windows\CurrentVersion\Policies\System", "DisableRegistryTools", 1),
    # 3. Matikan Command Prompt + file .bat
    (r"Software\Microsoft\Windows\CurrentVersion\Policies\System", "DisableCMD", 1),
    # 4. Matikan Shutdown / Restart / Sleep dari Start Menu
    (r"Software\Microsoft\Windows\CurrentVersion\Policies\Explorer", "NoClose", 1),
    # 5. Matikan Taskbar Settings
    (r"Software\Microsoft\Windows\CurrentVersion\Policies\Explorer", "NoSetTaskbar", 1),

    # --- TAMBAHAN BARU #2 ---
    # 6. Matikan Task Manager (Ctrl+Shift+Esc / Klik kanan Taskbar)
    # Admin tetap bisa pakai Task Manager di akun Admin
    (r"Software\Microsoft\Windows\CurrentVersion\Policies\System", "DisableTaskMgr", 1),

    # 7. Matikan PowerShell via DisallowRun
    # Explorer > DisallowRun = 1 = aktifkan daftar blokir
    (r"Software\Microsoft\Windows\CurrentVersion\Policies\Explorer", "DisallowRun", 1),
]

# Daftar aplikasi yang diblokir lewat DisallowRun
BLOCKED_APPS = [
    "powershell.exe",
    "powershell_ise.exe",
    "pwsh.exe",
    "wscript.exe",
    "cscript.exe",
    "mshta.exe",
]

def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def set_reg(path, name, value, reg_type=winreg.REG_DWORD):
    try:
        key = winreg.CreateKey(winreg.HKEY_CURRENT_USER, path)
        winreg.SetValueEx(key, name, 0, reg_type, value)
        winreg.CloseKey(key)
        return True
    except Exception as e:
        print(f"Gagal {path} {name}: {e}")
        return False

def delete_reg(path, name):
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, path, 0, winreg.KEY_SET_VALUE)
        winreg.DeleteValue(key, name)
        winreg.CloseKey(key)
    except:
        pass

def read_reg(path, name):
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, path, 0, winreg.KEY_READ)
        val, _ = winreg.QueryValueEx(key, name)
        winreg.CloseKey(key)
        return val
    except:
        return None

def terapkan():
    if not cek_password():
        return
    if not messagebox.askyesno("Konfirmasi", "Terapkan proteksi untuk akun ini?\n\n- Control Panel: MATI\n- Registry Editor: MATI\n- Command Prompt: MATI\n- PowerShell: MATI\n- Task Manager: MATI\n- Shutdown/Restart dari Start Menu: MATI\n\nPerlu Logoff / Restart agar penuh."):
        return

    backup = {}
    for path, name, _ in POLICIES:
        old = read_reg(path, name)
        backup[f"{path}|{name}"] = old
    with open(BACKUP_FILE, "w") as f:
        json.dump(backup, f, indent=2)

    sukses = 0
    for path, name, value in POLICIES:
        if set_reg(path, name, value):
            sukses += 1

    # Blokir PowerShell dll via DisallowRun
    disallow_path = r"Software\Microsoft\Windows\CurrentVersion\Policies\Explorer\DisallowRun"
    for i, app in enumerate(BLOCKED_APPS, start=1):
        set_reg(disallow_path, str(i), app, winreg.REG_SZ)

    messagebox.showinfo("Sukses", f"Proteksi diterapkan: {sukses}/{len(POLICIES)} policy + {len(BLOCKED_APPS)} aplikasi diblokir.\n\nSilakan Logoff / Restart PC Client.")
    update_status()

def kembalikan():
    if not cek_password():
        return
    if not messagebox.askyesno("Konfirmasi", "Kembalikan semua policy?\nAkun ini akan normal lagi."):
        return

    for path, name, _ in POLICIES:
        delete_reg(path, name)

    # Hapus daftar DisallowRun
    disallow_path = r"Software\Microsoft\Windows\CurrentVersion\Policies\Explorer\DisallowRun"
    for i in range(1, 20):
        delete_reg(disallow_path, str(i))

    if os.path.exists(BACKUP_FILE):
        try:
            with open(BACKUP_FILE) as f:
                backup = json.load(f)
            for k, v in backup.items():
                if v is not None:
                    path, name = k.split("|")
                    set_reg(path, name, int(v))
        except:
            pass

    messagebox.showinfo("Sukses", "Semua proteksi dihapus.\nSilakan Logoff / Restart agar normal.")
    update_status()

def update_status():
    aktif = 0
    for path, name, _ in POLICIES:
        if read_reg(path, name) == 1:
            aktif += 1
    try:
        user = os.getlogin()
    except:
        user = "Client"
    status_label.config(text=f"Status: {aktif}/{len(POLICIES)} policy AKTIF\nAkun: {user}")
    status_label.config(fg="red" if aktif > 0 else "green")

# --- UI ---
root = tk.Tk()
root.title(APP_NAME)
root.geometry("540x480")
root.resizable(False, False)

tk.Label(root, text="PROTEKSI WARNET - AKUN CLIENT", font=("Segoe UI", 14, "bold")).pack(pady=12)
tk.Label(root, text="Jalankan DI AKUN CLIENT.\nJangan dijalankan di akun Admin.", font=("Segoe UI", 10), fg="gray").pack()

status_label = tk.Label(root, text="Memeriksa...", font=("Segoe UI", 10, "bold"))
status_label.pack(pady=12)

frame = tk.Frame(root)
frame.pack(pady=5)
tk.Button(frame, text="✅ TERAPKAN PROTEKSI", font=("Segoe UI", 12, "bold"), bg="#16a34a", fg="white", width=32, height=2, command=terapkan).pack(pady=5)
tk.Button(frame, text="↩️ KEMBALIKAN / BUKA KUNCI", font=("Segoe UI", 12, "bold"), bg="#dc2626", fg="white", width=32, height=2, command=kembalikan).pack(pady=5)
tk.Button(frame, text="🔑 GANTI PASSWORD ADMIN", font=("Segoe UI", 10), bg="#eab308", fg="black", width=32, height=1, command=ganti_password).pack(pady=8)

tk.Label(root, text="Yang dimatikan di akun Client:\n• Control Panel & Settings  • Registry Editor\n• Command Prompt & .bat  • PowerShell\n• Task Manager  • Shutdown/Restart dari Start Menu\n\nAdmin tetap bisa Shutdown lewat CTRL+ALT+DEL > Power.\nAdmin tetap bisa Task Manager di akun Admin.", font=("Segoe UI", 9), justify="left").pack(pady=10)

if not is_admin():
    tk.Label(root, text="⚠️ Jalankan sebagai Administrator (Klik kanan > Run as administrator)", fg="orange", font=("Segoe UI", 9, "bold")).pack()

update_status()
root.mainloop()