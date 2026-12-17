# Proteksi Warnet - Client

Aplikasi proteksi untuk PC Client warnet / game center.
Menerapkan pembatasan Windows khusus untuk akun **Client** saja, tanpa mengganggu akun **Admin**.

Billing warnet **tidak diganggu** dan tetap jalan normal.

---

## ✨ Fitur

Untuk akun Client yang sedang login:

- ✅ Matikan Control Panel & Settings
- ✅ Matikan Registry Editor (`regedit`)
- ✅ Matikan Command Prompt & file `.bat`
- ✅ Matikan PowerShell / PowerShell ISE / `pwsh` / `wscript` / `cscript` / `mshta`
- ✅ Matikan Task Manager (`Ctrl+Shift+Esc`)
- ✅ Matikan Shutdown / Restart / Sleep dari Start Menu
- ✅ Dilindungi Password Admin (SHA-256)
- ✅ Tombol Kembalikan / Buka Kunci - PC bisa normal lagi
- ✅ Auto-backup policy lama ke `backup_policy.json`

**Yang TIDAK dimatikan (sengaja):**
- `CTRL + ALT + DEL` - tetap bisa dipakai Admin untuk Switch User / Sign Out
- Task Manager di akun Admin - tetap normal
- Billing Client - tetap jalan

---

## 📁 Struktur Project
