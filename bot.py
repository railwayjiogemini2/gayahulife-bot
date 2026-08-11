# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════════╗
║       ULTIMATE ADMIN SCRIPT MANAGER  — V3 SQLCIPHER          ║
╚══════════════════════════════════════════════════════════════╝
"""

import os, sys, re, io, json, time, shlex, signal, atexit, hashlib, math
import zipfile, shutil, threading, logging, subprocess, tempfile, queue
from datetime import datetime
from pathlib import Path
import asyncio
import base64

# Python asyncio event loop fix
def _setup_event_loop():
    try:
        loop = asyncio.get_event_loop()
        if loop.is_closed():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

_setup_event_loop()

# Auto-install dependencies
def _auto_install_pkg(pkg, import_name=None):
    import_name = import_name or pkg
    try:
        __import__(import_name)
        return True
    except ImportError:
        r = subprocess.run([sys.executable, "-m", "pip", "install", pkg, "--break-system-packages"], capture_output=True)
        if r.returncode != 0:
            subprocess.run([sys.executable, "-m", "pip", "install", pkg], capture_output=True)
        try:
            __import__(import_name)
            return True
        except ImportError:
            return False

for _pkg, _imp in [("pyTelegramBotAPI","telebot"), ("psutil","psutil"), ("pycryptodome", "Crypto")]:
    _auto_install_pkg(_pkg, _imp)

from Crypto.Cipher import AES
import telebot, psutil
from telebot import types

# Pyrogram Setup
try:
    from pyrogram import Client as PyroClient
    from pyrogram.errors import SessionPasswordNeeded
    PYROGRAM_AVAILABLE = True
except ImportError:
    if _auto_install_pkg("pyrogram tgcrypto", "pyrogram"):
        from pyrogram import Client as PyroClient
        from pyrogram.errors import SessionPasswordNeeded
        PYROGRAM_AVAILABLE = True
    else:
        PYROGRAM_AVAILABLE = False

# SQLCipher Fallback Setup
_SQLCIPHER_MODE = None
try:
    from pysqlcipher3 import dbapi2 as sqlcipher
    _SQLCIPHER_MODE = "pysqlcipher3"
except ImportError:
    try:
        import sqlcipher3 as sqlcipher
        _SQLCIPHER_MODE = "sqlcipher3"
    except ImportError:
        for _try_pkg in ("pysqlcipher3", "sqlcipher3"):
            try:
                subprocess.run([sys.executable, "-m", "pip", "install", _try_pkg, "--break-system-packages"], capture_output=True, timeout=60)
                if _try_pkg == "pysqlcipher3":
                    from pysqlcipher3 import dbapi2 as sqlcipher
                else:
                    import sqlcipher3 as sqlcipher
                _SQLCIPHER_MODE = _try_pkg
                break
            except Exception:
                continue
        if not _SQLCIPHER_MODE:
            import sqlite3 as sqlcipher
            _SQLCIPHER_MODE = "sqlite3_FALLBACK"

# ==========================================
# ⚙️ CONFIGURATION (@gayahulifebot)
# ==========================================
API_TOKEN       = "8553614399:AAFLDjLg3zyvGBVxIDtJWbRofvHzzxqmXxI" 
ALLOWED_ADMINS  = [6860106371]
ACTIVE_ADMIN    = None
BACKUP_CHANNEL  = None

PYROGRAM_API_ID   = 35684116
PYROGRAM_API_HASH = "3385fac9880e285aa2f85c22277a13d1"

# ==========================================
# 📂 DIRECTORIES & STORAGE
# ==========================================
BASE_DIR   = os.path.abspath(".")
LOGS_DIR   = os.path.join(BASE_DIR, "logs")
DB_FILE    = os.path.join(BASE_DIR, "vault.db")

_LEGACY_SCRIPTS_DIR = os.path.join(BASE_DIR, "scripts")
_LEGACY_FOLDERS_DIR = os.path.join(BASE_DIR, "folders")

os.makedirs(LOGS_DIR, exist_ok=True)

RAM_DISK_DIR = os.path.join(tempfile.gettempdir(), ".secure_bot_cache")
os.makedirs(RAM_DISK_DIR, exist_ok=True)

LARGE_MEDIA_VAULT   = os.path.join(BASE_DIR, "large_media_vault")
HYBRID_THRESHOLD    = 10 * 1024 * 1024
os.makedirs(LARGE_MEDIA_VAULT, exist_ok=True)

# Database Helpers
_DB_UNLOCKED = False
_DB_KEY = None

def _db_connect():
    con = sqlcipher.connect(DB_FILE, timeout=60)
    if _SQLCIPHER_MODE != "sqlite3_FALLBACK" and _DB_KEY:
        safe_key = _DB_KEY.replace("'", "''")
        con.execute(f"PRAGMA key='{safe_key}'")
        con.execute("PRAGMA kdf_iter=256000")
        con.execute("PRAGMA cipher_page_size=4096")
    con.execute("PRAGMA busy_timeout = 60000;")
    con.execute("PRAGMA journal_mode=WAL;") 
    return con

def _db_connect_with_key(key: str):
    con = sqlcipher.connect(DB_FILE)
    if _SQLCIPHER_MODE != "sqlite3_FALLBACK":
        safe_key = key.replace("'", "''")
        con.execute(f"PRAGMA key='{safe_key}'")
        con.execute("PRAGMA kdf_iter=256000")
        con.execute("PRAGMA cipher_page_size=4096")
    return con

def _db_init():
    con = _db_connect()
    con.execute("CREATE TABLE IF NOT EXISTS vault_meta (key TEXT PRIMARY KEY, value TEXT)")
    con.execute(
        "CREATE TABLE IF NOT EXISTS files_vault ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, "
        "category TEXT NOT NULL, "
        "folder TEXT DEFAULT '', "
        "filename TEXT NOT NULL, "
        "content BLOB NOT NULL, "
        "size INTEGER DEFAULT 0, "
        "added_at TEXT, "
        "UNIQUE(category, folder, filename))"
    )
    con.execute(
        "CREATE TABLE IF NOT EXISTS userbot_sessions ("
        "name TEXT PRIMARY KEY, phone TEXT, user_id TEXT, "
        "logged_in INTEGER DEFAULT 0, target_channel TEXT, added_at TEXT)"
    )
    con.execute(
        "CREATE TABLE IF NOT EXISTS backup_jobs ("
        "job_id TEXT PRIMARY KEY, interval_hours INTEGER, "
        "target_channel TEXT, active INTEGER DEFAULT 1, "
        "last_run TEXT, added_at TEXT)"
    )

    existing_cols = {row[1] for row in con.execute("PRAGMA table_info(files_vault)").fetchall()}
    if "is_local" not in existing_cols:
        con.execute("ALTER TABLE files_vault ADD COLUMN is_local INTEGER NOT NULL DEFAULT 0")
    if "file_path" not in existing_cols:
        con.execute("ALTER TABLE files_vault ADD COLUMN file_path TEXT DEFAULT NULL")

    con.commit()
    con.close()

def _db_get(key):
    con = _db_connect()
    row = con.execute("SELECT value FROM vault_meta WHERE key=?", (key,)).fetchone()
    con.close()
    return row[0] if row else None

def _db_set(key, val):
    con = _db_connect()
    con.execute("INSERT OR REPLACE INTO vault_meta(key,value) VALUES(?,?)", (key, val))
    con.commit()
    con.close()

def db_password_set() -> bool:
    return os.path.exists(DB_FILE)

def db_verify_pw(pw: str) -> bool:
    try:
        con = _db_connect_with_key(pw)
        con.execute("SELECT count(*) FROM sqlite_master")
        row = con.execute("SELECT value FROM vault_meta WHERE key='pw_hash'").fetchone()
        con.close()
        if row is None: return False
        return row[0] == hashlib.sha256(pw.encode()).hexdigest()
    except Exception:
        return False

def db_set_pw(pw: str):
    con = _db_connect()
    con.execute("CREATE TABLE IF NOT EXISTS vault_meta(key TEXT PRIMARY KEY, value TEXT)")
    con.execute("INSERT OR REPLACE INTO vault_meta(key,value) VALUES(?,?)",
                ("pw_hash", hashlib.sha256(pw.encode()).hexdigest()))
    con.commit()
    con.close()

# Vault CRUD
def _vault_physical_path(category: str, folder: str, filename: str) -> str:
    safe_folder = folder.replace("/", "_").replace("..", "_") if folder else "_root_"
    dest_dir    = os.path.join(LARGE_MEDIA_VAULT, category, safe_folder)
    os.makedirs(dest_dir, exist_ok=True)
    return os.path.join(dest_dir, filename)

def _get_aes_key():
    return hashlib.sha256((_DB_KEY or "fallback_key_123").encode()).digest()

def encrypt_data_to_disk(data_bytes: bytes, output_path: str):
    key = _get_aes_key()
    cipher = AES.new(key, AES.MODE_CTR)
    with open(output_path, 'wb') as f:
        f.write(cipher.nonce)
        chunk_size = 1024 * 1024
        for i in range(0, len(data_bytes), chunk_size):
            f.write(cipher.encrypt(data_bytes[i:i+chunk_size]))

def decrypt_disk_to_data(input_path: str) -> bytes:
    key = _get_aes_key()
    with open(input_path, 'rb') as f:
        nonce = f.read(8)
        cipher = AES.new(key, AES.MODE_CTR, nonce=nonce)
        decrypted = bytearray()
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk: break
            decrypted.extend(cipher.decrypt(chunk))
        return bytes(decrypted)

def vault_save(category: str, filename: str, content: bytes, folder: str = ""):
    size = len(content)
    is_script = filename.endswith((".py", ".js"))

    if size > HYBRID_THRESHOLD and not is_script:
        phys_path = _vault_physical_path(category, folder, filename)
        encrypt_data_to_disk(content, phys_path) 
        con = _db_connect()
        con.execute(
            "INSERT OR REPLACE INTO files_vault"
            "(category, folder, filename, content, size, added_at, is_local, file_path)"
            " VALUES (?, ?, ?, ?, ?, ?, 1, ?)",
            (category, folder, filename, b"", size, datetime.now().isoformat(), phys_path))
        con.commit()
        con.close()
    else:
        con = _db_connect()
        con.execute(
            "INSERT OR REPLACE INTO files_vault"
            "(category, folder, filename, content, size, added_at, is_local, file_path)"
            " VALUES (?, ?, ?, ?, ?, ?, 0, NULL)",
            (category, folder, filename, content, size, datetime.now().isoformat()))
        con.commit()
        con.close()

def vault_get(category: str, filename: str, folder: str = "") -> bytes | None:
    con = _db_connect()
    row = con.execute(
        "SELECT content, is_local, file_path FROM files_vault"
        " WHERE category=? AND folder=? AND filename=?",
        (category, folder, filename)).fetchone()
    con.close()

    if row is None: return None
    content_blob, is_local, file_path = row

    if is_local:
        if not file_path or not os.path.isfile(file_path): return None
        return decrypt_disk_to_data(file_path)
    else:
        return bytes(content_blob) if content_blob else None

def vault_delete(category: str, filename: str, folder: str = ""):
    con = _db_connect()
    row = con.execute(
        "SELECT is_local, file_path FROM files_vault"
        " WHERE category=? AND folder=? AND filename=?",
        (category, folder, filename)).fetchone()
    con.execute(
        "DELETE FROM files_vault WHERE category=? AND folder=? AND filename=?",
        (category, folder, filename))
    con.commit()
    con.close()

    if row and row[0] == 1 and row[1] and os.path.isfile(row[1]):
        try: os.remove(row[1])
        except Exception: pass

def vault_list(category, folder=None):
    con = _db_connect()
    if folder is not None:
        rows = con.execute(
            "SELECT folder, filename, size, added_at FROM files_vault WHERE category=? AND folder=? ORDER BY filename",
            (category, folder)).fetchall()
    else:
        rows = con.execute(
            "SELECT folder, filename, size, added_at FROM files_vault WHERE category=? ORDER BY folder, filename",
            (category,)).fetchall()
    con.close()
    return rows

def vault_list_folders():
    con = _db_connect()
    rows = con.execute(
        "SELECT DISTINCT folder FROM files_vault WHERE category='folder_file' ORDER BY folder").fetchall()
    con.close()
    return [r[0] for r in rows if r[0]]

def get_scripts():
    rows = vault_list("script")
    return sorted(r[1] for r in rows if r[1].endswith((".py", ".js")))

# RAM Execution Engine
RUNNING = {}
_RAM_MONITORS = {}

def is_running(key):
    info = RUNNING.get(key)
    if not info: return False
    try:
        proc = psutil.Process(info["pid"])
        alive = proc.is_running() and proc.status() != psutil.STATUS_ZOMBIE
        if not alive: _cleanup(key)
        return alive
    except psutil.NoSuchProcess:
        _cleanup(key)
        return False

def _cleanup(key):
    info = RUNNING.pop(key, None)
    if info:
        lf = info.get("log_file")
        if lf and not lf.closed:
            try: lf.close()
            except Exception: pass

def kill_script(key):
    info = RUNNING.get(key)
    if not info: return
    try:
        parent = psutil.Process(info["pid"])
        for c in parent.children(recursive=True):
            try: c.terminate()
            except Exception: pass
        parent.terminate()
        gone, alive = psutil.wait_procs([parent], timeout=3)
        for p in alive:
            try: p.kill()
            except Exception: pass
    except psutil.NoSuchProcess: pass
    _cleanup(key)

    saved = json.loads(_db_get("auto_scripts") or "[]")
    if key in saved: saved.remove(key)
    _db_set("auto_scripts", json.dumps(saved))

def _wipe_ram_key(key):
    info = RUNNING.get(key)
    if info:
        folder   = info.get("folder", "")
        filename = info.get("filename", os.path.basename(key))
    else:
        folder   = ""
        filename = os.path.basename(key)

    safe_key = (folder + "__" + filename).replace("/", "_").replace("\\", "_")
    run_dir  = os.path.join(RAM_DISK_DIR, safe_key)

    if os.path.isdir(run_dir):
        try: shutil.rmtree(run_dir)
        except Exception: pass

def _monitor_ram_outputs(key, ram_cwd, category, folder, proc, chat_id):
    initial_state = {}
    if os.path.isdir(ram_cwd):
        for f in os.listdir(ram_cwd):
            fp = os.path.join(ram_cwd, f)
            if os.path.isfile(fp):
                initial_state[f] = os.path.getmtime(fp)

    proc.wait()
    if not os.path.isdir(ram_cwd): return

    saved = []
    to_save = set()
    
    for fn in os.listdir(ram_cwd):
        fp = os.path.join(ram_cwd, fn)
        if not os.path.isfile(fp): continue
            
        is_new = fn not in initial_state
        is_modified = not is_new and os.path.getmtime(fp) > initial_state[fn]
        
        if is_new or is_modified:
            to_save.add(fn)
            if fn.endswith("-wal") or fn.endswith("-shm"):
                main_db_name = fn.replace("-wal", "").replace("-shm", "")
                to_save.add(main_db_name)
                
    for fn in to_save:
        fp = os.path.join(ram_cwd, fn)
        if os.path.isfile(fp):
            try:
                with open(fp, "rb") as f: data = f.read()
                vault_save(category, fn, data, folder)
                saved.append(fn)
            except Exception: pass

    try: shutil.rmtree(ram_cwd)
    except Exception: pass

    if saved and chat_id:
        try:
            bot.send_message(chat_id,
                f"💾 Script updated {len(saved)} file(s) — saved permanently to DB:\n" +
                "\n".join(f"  `{s}`" for s in saved), parse_mode="Markdown")
        except Exception: pass

def _extract_all_to_ram(category: str, folder: str, primary_filename: str) -> str | None:
    safe_key  = (folder + "__" + primary_filename).replace("/", "_").replace("\\", "_")
    run_dir   = os.path.join(RAM_DISK_DIR, safe_key)
    os.makedirs(run_dir, exist_ok=True)
    os.chmod(run_dir, 0o700)

    siblings = vault_list(category, folder=folder)          
    for _, fn, _, _ in siblings:
        data = vault_get(category, fn, folder)
        if data is None: continue
        dest = os.path.join(run_dir, fn)
        os.makedirs(os.path.dirname(dest), exist_ok=True) 
        with open(dest, "wb") as fh: fh.write(data)
        os.chmod(dest, 0o700)

    for _cat, _fld, _fn in [
        (category, "", ".env"), ("folder_file", "", ".env"), ("script", "", ".env"),
        (category, "", "config.py"), ("folder_file", "", "config.py"), ("script", "", "config.py"),
    ]:
        data = vault_get(_cat, _fn, _fld)
        if data is not None:
            dest = os.path.join(run_dir, _fn)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            if not os.path.exists(dest):          
                with open(dest, "wb") as fh: fh.write(data)
                os.chmod(dest, 0o600)

    ram_path = os.path.join(run_dir, primary_filename)
    if not os.path.isfile(ram_path): return None
    return ram_path

def run_script(key, category, filename, folder, chat_id, attempt=1, auto_restart=False):
    if is_running(key):
        try: bot.send_message(chat_id, f"⚠️ `{filename}` pehle se chal rahi hai!", parse_mode="Markdown")
        except Exception: pass
        return

    ram_path = _extract_all_to_ram(category, folder, filename)
    if not ram_path:
        bot.send_message(chat_id, f"❌ File not in DB: `{filename}`", parse_mode="Markdown")
        return

    ram_cwd = os.path.dirname(ram_path)
    cmd = [sys.executable, ram_path] if filename.endswith(".py") else ["node", ram_path]

    lp = log_path(key)
    try: lf = open(lp, "w", encoding="utf-8", errors="ignore")
    except Exception as e:
        bot.send_message(chat_id, f"❌ Log error: {e}")
        return

    try:
        env = os.environ.copy()
        env["TELEGRAM_BOT_IS_SUBPROCESS"] = "1"
        proc = subprocess.Popen(cmd, cwd=ram_cwd, stdout=lf, stderr=lf,
                                stdin=subprocess.PIPE, encoding="utf-8",
                                errors="ignore", env=env)
    except Exception as e:
        lf.close()
        _wipe_ram_key(key)
        bot.send_message(chat_id, f"❌ Failed to start: {e}")
        return

    RUNNING[key] = {
        "proc": proc, "pid": proc.pid, "start": datetime.now(),
        "log_file": lf, "ram_path": ram_path,
        "category": category, "filename": filename, "folder": folder
    }

    bot.send_message(chat_id, f"✅ `{filename}` started!\n🔢 PID: `{proc.pid}`", parse_mode="Markdown")

    status = "🟢 Running"
    if folder:
        base_name = os.path.basename(filename)
        txt = f"🎮 *Control Panel: {base_name}*\n📂 Path: `{folder}/{filename}`\nStatus: {status}\n⏱ 0m | PID: {proc.pid}"
        mk = kb_file_action(folder, filename, key)
    else:
        txt = f"🎮 *Control Panel: {filename}*\nStatus: {status}\n⏱ 0m | PID: {proc.pid}"
        mk = kb_script_ctrl(filename)
        
    bot.send_message(chat_id, txt, parse_mode="Markdown", reply_markup=mk)

    saved = json.loads(_db_get("auto_scripts") or "[]")
    if key not in saved: saved.append(key)
    _db_set("auto_scripts", json.dumps(saved))

    mt = threading.Thread(target=_monitor_ram_outputs,
                          args=(key, ram_cwd, category, folder, proc, chat_id), daemon=True)
    mt.start()
    _RAM_MONITORS[key] = mt

    def _watch():
        proc.wait()
        exit_code = proc.returncode
        if key not in RUNNING: return

        info = RUNNING.get(key)
        if info and "log_file" in info:
            try:
                info["log_file"].flush()
                os.fsync(info["log_file"].fileno())
            except Exception: pass

        try:
            with open(lp, "r", encoding="utf-8", errors="ignore") as f2:
                et = f2.read()[-2000:]
        except Exception: et = ""

        uptime_seconds = (datetime.now() - info["start"]).total_seconds() if info else 0
        _cleanup(key)

        saved2 = json.loads(_db_get("auto_scripts") or "[]")
        if key in saved2: saved2.remove(key)
        _db_set("auto_scripts", json.dumps(saved2))

        if "ModuleNotFoundError" in et or "Cannot find module" in et:
            if attempt < 3 and _auto_install(et, chat_id):
                run_script(key, category, filename, folder, chat_id, attempt + 1, auto_restart)
                return

        snippet = et[-800:].strip() if et else "No error output found in logs."

        if auto_restart:
            if uptime_seconds < 10 or exit_code != 0:
                bot.send_message(chat_id,
                    f"⚠️ *Crash Loop / Error Detected!*\n`{filename}` crashed.\n"
                    f"Auto-restart halted.\n\n*Actual Error:*\n```text\n{snippet}\n```",
                    parse_mode="Markdown")
                return
            else:
                bot.send_message(chat_id, f"🔁 *Auto Restart:* `{filename}` died, restarting…", parse_mode="Markdown")
                time.sleep(2)
                run_script(key, category, filename, folder, chat_id, 1, auto_restart=True)
                return

        if exit_code != 0:
            bot.send_message(chat_id, f"❌ *Script Crashed!* `{filename}`\n\n*Actual Error:*\n```text\n{snippet}\n```", parse_mode="Markdown")
        else:
            if uptime_seconds < 5:
                bot.send_message(chat_id, f"ℹ️ `{filename}` exit.\n\n*Output:*\n```text\n{snippet}\n```", parse_mode="Markdown")
            else:
                bot.send_message(chat_id, f"ℹ️ `{filename}` exited normally.", parse_mode="Markdown")

    threading.Thread(target=_watch, daemon=True).start()

def _auto_install(stderr_text, chat_id) -> bool:
    py = re.search(r"ModuleNotFoundError: No module named '(.+?)'", stderr_text)
    js = re.search(r"Cannot find module '(.+?)'", stderr_text)
    if py:
        mod = py.group(1).split(".")[0]
        pip = {"cv2": "opencv-python", "PIL": "Pillow", "sklearn": "scikit-learn",
               "bs4": "beautifulsoup4", "yaml": "pyyaml", "dotenv": "python-dotenv",
               "telebot": "pyTelegramBotAPI", "crypto": "pycryptodome"}.get(mod, mod)
        bot.send_message(chat_id, f"🔍 Auto-installing: `{pip}`…", parse_mode="Markdown")
        r = subprocess.run([sys.executable, "-m", "pip", "install", pip], capture_output=True, text=True)
        if r.returncode == 0:
            bot.send_message(chat_id, f"✅ `{pip}` installed!", parse_mode="Markdown")
            return True
    if js:
        mod = js.group(1).strip("'\"")
        if not mod.startswith((".", "/")):
            r = subprocess.run(["npm", "install", mod], capture_output=True, text=True, cwd=RAM_DISK_DIR)
            if r.returncode == 0:
                bot.send_message(chat_id, f"✅ npm `{mod}` installed!", parse_mode="Markdown")
                return True
    return False

# Bot Global setup
bot = telebot.TeleBot(API_TOKEN)
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger(__name__)

_AWAITING_PW    = set()
_PENDING_DELETE = {}
_BACKUP_THREADS = {}
_STEP           = {}

_VPS_STATE  = {}
_VPS_FILTER = {}
_CB_CACHE   = {}
_FOLDER_STATE = {}

def is_admin(uid): 
    return uid in ALLOWED_ADMINS

def log_path(key): return os.path.join(LOGS_DIR, key.replace("/", "__") + ".log")

SCRIPT_EXTS = (".py", ".js")
DB_EXTS     = (".db", ".sqlite", ".sqlite3", ".sql")

# Keyboards & Helpers
def get_file_icon(filename):
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    icons = {
        "py": "🐍", "js": "📜", "json": "📋", "txt": "📄", "zip": "📦", "tar": "📦",
        "jpg": "🖼️", "png": "🖼️", "mp4": "🎬", "mp3": "🎵", "pdf": "📕", "sh": "⚙️",
        "db": "🗄️", "sqlite": "🗄️", "log": "📝", "env": "🔐", "cfg": "⚙️", "md": "📖",
    }
    return icons.get(ext, "📄")

def _human_size(size):
    if size == 0: return "0B"
    units = ["B", "KB", "MB", "GB", "TB"]
    i = min(int(math.floor(math.log(max(size, 1), 1024))), len(units) - 1)
    return f"{size / (1024 ** i):.1f}{units[i]}"

def _btn(text, cb): 
    if len(cb.encode('utf-8')) <= 64:
        return types.InlineKeyboardButton(text, callback_data=cb)
    cid = "c|" + hashlib.md5(cb.encode('utf-8')).hexdigest()[:12]
    _CB_CACHE[cid] = cb
    return types.InlineKeyboardButton(text, callback_data=cid)

def _eorsend(chat_id, msg_id, text, reply_markup=None):
    try:
        bot.edit_message_text(text, chat_id, msg_id, parse_mode="Markdown", reply_markup=reply_markup)
    except Exception:
        try:
            bot.send_message(chat_id, text, parse_mode="Markdown", reply_markup=reply_markup)
        except Exception as e:
            log.error(f"Send error: {e}")

def kb_main():
    mk = types.InlineKeyboardMarkup(row_width=2)
    mk.add(_btn("📋 Scripts",         "list_scripts"),
           _btn("📤 Upload Script",   "upload"))
    mk.add(_btn("📁 Folders",         "list_folders"),
           _btn("🗄️ Database Files",  "list_dbfiles"))
    mk.add(_btn("🧟 Zombie Mode",     "zombie_menu"),
           _btn("🖥️ VPS Explorer",    "vps_open"))
    mk.add(_btn("📊 System Monitor",  "sys_monitor"),
           _btn("💾 Backup Now",      "backup_now"))
    mk.add(_btn("📦 Install Lib",     "install_lib"),
           _btn("🔧 Shell Command",   "shell_cmd"))
    mk.add(_btn("⚙️ Backup Settings", "backup_settings"),
           _btn("👤 Userbot Sessions","userbot_list"))
    return mk

def kb_scripts():
    scripts = get_scripts()
    mk = types.InlineKeyboardMarkup(row_width=2)
    if not scripts:
        mk.add(_btn("(No scripts yet)", "noop"))
    else:
        row = []
        for f in scripts:
            icon = f"🟢[{RUNNING[f]['pid']}]" if is_running(f) else "🔴"
            short = f[:12] + ".." if len(f) > 14 else f
            row.append(_btn(f"{icon} {short}", f"script|{f}"))
            if len(row) == 2:
                mk.row(*row); row = []
        if row: mk.row(*row)
        mk.row(_btn("▶️ Run All", "run_all_scripts"), _btn("⏹️ Stop All", "stop_all"))
    mk.add(_btn("🔙 Back", "main_menu"))
    return mk

def kb_script_ctrl(fname):
    key = fname
    running = is_running(key)
    mk = types.InlineKeyboardMarkup(row_width=2)
    if running:
        mk.row(_btn("🛑 Stop",  f"stop|{key}"),   _btn("🔄 Restart", f"restart|{key}"))
        mk.row(_btn("📜 Logs",  f"logs|{key}"),   _btn("⌨️ Input",   f"input_req|{key}"))
        mk.add(_btn("💾 Backup Script", f"backup_script|{fname}"))
    else:
        mk.row(_btn("▶️ Run",   f"run_key|{key}"),  _btn("📲 Update",  f"update_script|{fname}"))
        mk.row(_btn("📜 Logs",  f"logs|{key}"),     _btn("🗑️ Delete",  f"delete|{fname}"))
        mk.add(_btn("💾 Backup Script", f"backup_script|{fname}"))
    mk.add(_btn("🔙 Scripts", "list_scripts"))
    return mk

_UPLOAD_SESSIONS = {}

def get_subfolders(base_path):
    all_folders = vault_list_folders()
    subs = set()
    prefix = base_path + "/" if base_path else ""
    for f in all_folders:
        if not base_path: 
            subs.add(f.split("/")[0])
        elif f.startswith(prefix) and len(f) > len(prefix):
            subs.add(f[len(prefix):].split("/")[0])
    return sorted(list(subs))

def kb_upload_navigator(cid):
    sess = _UPLOAD_SESSIONS.get(cid)
    if not sess: return None
    path = sess.get("current_path", "")
    
    mk = types.InlineKeyboardMarkup(row_width=2)
    subs = get_subfolders(path)
    
    row = []
    for s in subs:
        row.append(_btn(f"📁 {s}", f"upnav_cd|{s}"))
        if len(row) == 2:
            mk.row(*row); row = []
    if row: mk.row(*row)
        
    mk.add(_btn("➕ Create New Folder Here", "upnav_mkdir"))
    btn_text = "📤 Upload Here" if path else "📤 Upload to Root (Main)"
    mk.add(_btn(btn_text, "upnav_here"))
    
    if path: 
        mk.row(_btn("🔙 Back", "upnav_back"), _btn("❌ Cancel", "upnav_cancel"))
    else: 
        mk.add(_btn("❌ Cancel Upload", "upnav_cancel"))
    return mk

def _finalize_upload(cid, mid, custom_name=None):
    sess = _UPLOAD_SESSIONS.get(cid)
    if not sess: return
    path = sess["current_path"]
    fname = custom_name or sess["fname"]
    tmp = sess["tmp_file"]
    
    if os.path.exists(tmp):
        with open(tmp, "rb") as f: data = f.read()
        vault_save("folder_file", fname, data, path)
        os.remove(tmp)
        
    _UPLOAD_SESSIONS.pop(cid, None)
    icon = get_file_icon(fname)
    msg_txt = f"✅ {icon} `{fname}` successfully uploaded to `{path}`!"
    try: bot.edit_message_text(msg_txt, cid, mid, parse_mode="Markdown")
    except Exception: bot.send_message(cid, msg_txt, parse_mode="Markdown")

def kb_folders():
    mk = types.InlineKeyboardMarkup(row_width=1)
    folders = vault_list_folders()
    
    if not folders:
        mk.add(_btn("(No folders yet)", "noop"))
    else:
        for f in folders:
            rows = vault_list("folder_file", folder=f)
            total   = len(rows)
            scripts = sum(1 for r in rows if r[1].endswith(SCRIPT_EXTS))
            dbs     = sum(1 for r in rows if r[1].endswith(DB_EXTS))
            short_f = f[:20] + ".." if len(f) > 22 else f
            lbl = f"📁 {short_f} [📄{total}|🐍{scripts}|🗄️{dbs}]"
            mk.add(_btn(lbl, f"folder_open|{f}"))
            
    mk.add(_btn("➕ Create New Folder", "fdir_create_new"))
    mk.row(_btn("✏️ Rename Folder", "fdir_ren_select"), _btn("🗑️ Delete Folder", "fdir_del_select"))
    mk.row(_btn("📤 Upload ZIP", "upload_zip"))
    mk.add(_btn("🔙 Back", "main_menu"))
    return mk

def kb_folder_select(action):
    mk = types.InlineKeyboardMarkup(row_width=1)
    folders = vault_list_folders()
    if not folders:
        mk.add(_btn("(No folders to select)", "noop"))
    else:
        for f in folders:
            cb = f"fdir_ren_do|{f}" if action == "ren" else f"fdir_del_do|{f}"
            mk.add(_btn(f"📁 {f}", cb))
    mk.add(_btn("🔙 Back", "list_folders"))
    return mk

def kb_folder_view(folder, chat_id):
    rows = vault_list("folder_file", folder=folder)
    scripts = [(r[1], r[2]) for r in rows if r[1].endswith(SCRIPT_EXTS)]
    dbs     = [(r[1], r[2]) for r in rows if r[1].endswith(DB_EXTS)]
    others  = [(r[1], r[2]) for r in rows if not r[1].endswith(SCRIPT_EXTS + DB_EXTS)]

    mk = types.InlineKeyboardMarkup(row_width=2)
    PAGE_SIZE = 20

    if chat_id not in _FOLDER_STATE: _FOLDER_STATE[chat_id] = {}
    if folder not in _FOLDER_STATE[chat_id]:
        _FOLDER_STATE[chat_id][folder] = {"scripts": 0, "dbs": 0, "others": 0, "highlight": None}
        
    state = _FOLDER_STATE[chat_id][folder]
    highlight_file = state.get("highlight")

    def _add_items(items, label_text, cat_key):
        if not items: return
        total_items = len(items)
        total_pages = max(1, math.ceil(total_items / PAGE_SIZE))
        page = state.get(cat_key, 0)
        page = max(0, min(page, total_pages - 1))
        state[cat_key] = page

        if total_items > PAGE_SIZE:
            btn_prev = _btn("⬅️", f"fnav|{folder}|{cat_key}|prev")
            btn_lbl  = _btn(f"🔍 {label_text} ({page+1}/{total_pages})", f"fsearch|{folder}|{cat_key}")
            btn_next = _btn("➡️", f"fnav|{folder}|{cat_key}|next")
            mk.row(btn_prev, btn_lbl, btn_next)
        else:
            mk.add(_btn(f"🔍 {label_text}", f"fsearch|{folder}|{cat_key}"))
            
        row = []
        chunk = items[page * PAGE_SIZE : (page + 1) * PAGE_SIZE]
        for fn, sz in chunk:
            icon = "🌟" if fn == highlight_file else get_file_icon(fn)
            base_fn = os.path.basename(fn)
            short = base_fn[:14] + ".." if len(base_fn) > 16 else base_fn
            key = f"{folder}/{fn}"
            
            if fn.endswith(SCRIPT_EXTS):
                ri = "🟢" if is_running(key) else ""
                cb = f"fscript|{folder}|{fn}"
            else:
                ri = ""
                cb = f"ffile|{folder}|{fn}"
                
            row.append(_btn(f"{ri}{icon} {short}", cb))
            if len(row) == 2: mk.row(*row); row = []
        if row: mk.row(*row)

    if not rows:
        mk.add(_btn("(Empty folder)", "noop"))
    else:
        _add_items(scripts, "━━ 🐍 SCRIPTS ━━", "scripts")
        _add_items(dbs,     "━━ 🗄️ DATABASES ━━", "dbs")
        _add_items(others,  "━━ 📄 OTHER FILES ━━", "others")

    mk.row(_btn("📥 Download ZIP", f"folder_dl|{folder}"), _btn("📤 Upload File",  f"folder_upload|{folder}"))
    mk.row(_btn("🗑️ Delete Folder", f"folder_del|{folder}"), _btn("🔙 Folders",      "list_folders"))
    return mk

def kb_file_action(folder, filename, key):
    running = is_running(key)
    is_script = filename.endswith(SCRIPT_EXTS)
    is_zip    = filename.lower().endswith(".zip")
    mk = types.InlineKeyboardMarkup(row_width=2)
    
    if is_script:
        if running:
            mk.row(_btn("🛑 Stop",    f"fstop|{key}"),    _btn("🔄 Restart", f"frestart|{key}"))
            mk.row(_btn("📜 Logs",    f"logs|{key}"),      _btn("⌨️ Input",   f"input_req|{key}"))
        else:
            mk.row(_btn("▶️ Run",     f"frun|{key}"),      _btn("📲 Update",  f"fupdate|{folder}|{filename}"))
            mk.row(_btn("📜 Logs",    f"logs|{key}"))
    else:
        mk.add(_btn("📲 Update File",  f"fupdate|{folder}|{filename}"))

    if is_zip: mk.add(_btn("📦 Extract ZIP", f"fzip_extract|{folder}|{filename}"))
        
    mk.row(_btn("⬇️ Download",  f"ffile_dl|{folder}|{filename}"), _btn("💾 Backup",    f"ffile_bkp|{folder}|{filename}"))
    mk.row(_btn("✏️ Rename",    f"ffile_ren|{folder}|{filename}"), _btn("🗑️ Delete",    f"ffile_del|{folder}|{filename}"))
    mk.add(_btn("🔙 Back", f"folder_open|{folder}"))
    return mk

def kb_logs(key):
    mk = types.InlineKeyboardMarkup(row_width=3)
    mk.row(_btn("🔄 Refresh", f"logs_refresh|{key}"), 
           _btn("✏️ Type", f"logs_type|{key}"),
           _btn("🧹 Clear", f"logs_clear|{key}"))
    mk.row(_btn("📥 Download", f"logs_dl|{key}"))
    back = f"folder_open|{key.split('/')[0]}" if "/" in key else f"script|{key}"
    mk.add(_btn("🔙 Back", back))
    return mk

def kb_dbfiles():
    mk = types.InlineKeyboardMarkup(row_width=1)
    mk.add(_btn("🗄️ Explore vault.db (Internal Data)", "db_vault_explore"))
    mk.add(_btn("💽 Browse VPS Disk Files (Media Vault)", f"vps_cd|{LARGE_MEDIA_VAULT}"))
    mk.add(_btn("━━ Uploaded DB Files ━━", "noop"))
    rows = vault_list("dbfile")
    if not rows: mk.add(_btn("(No extra DB files)", "noop"))
    for _, fname, size, _ in rows:
        mk.add(_btn(f"🗄️ {fname}  ({_human_size(size)})", f"dbfile|{fname}"))
    mk.row(_btn("📤 Upload to DB", "upload_dbfile"), _btn("🔙 Back", "main_menu"))
    return mk

def kb_zombie_menu():
    mk = types.InlineKeyboardMarkup(row_width=2)
    zombie_active = _db_get("zombie_active") == "1"
    con = _db_connect()
    row = con.execute("SELECT filename FROM files_vault WHERE category='zombie'").fetchone()
    con.close()
    fname = row[0] if row else None
    
    if fname:
        if zombie_active: mk.row(_btn("🛑 Stop Zombie", "zombie_stop"))
        else:            mk.row(_btn("🟢 Start Zombie", "zombie_start"))
        mk.row(_btn("📲 Update Script", "zombie_upload"), _btn("🗑️ Delete", "zombie_del"))
    else:
        mk.add(_btn("📤 Upload Zombie Script", "zombie_upload"))
        
    mk.add(_btn("🔙 Back", "main_menu"))
    return mk, fname, zombie_active

def kb_userbot_list():
    mk = types.InlineKeyboardMarkup(row_width=1)
    con = _db_connect()
    rows = con.execute("SELECT name, phone, logged_in FROM userbot_sessions").fetchall()
    con.close()
    if not rows: mk.add(_btn("(No sessions)", "noop"))
    for name, phone, li in rows:
        icon = "🟢" if li else "🔴"
        mk.add(_btn(f"{icon} {name}  [{phone}]", f"userbot_manage|{name}"))
    mk.add(_btn("➕ Add New Session", "userbot_add"))
    mk.add(_btn("🔙 Back", "main_menu"))
    return mk

def kb_backup_settings():
    mk = types.InlineKeyboardMarkup(row_width=1)
    con = _db_connect()
    jobs = con.execute("SELECT job_id, interval_hours, target_channel, active FROM backup_jobs ORDER BY added_at DESC").fetchall()
    con.close()
    if jobs:
        mk.add(_btn("━━ Active Backup Jobs ━━", "noop"))
        for jid, hrs, ch, active in jobs:
            icon = "🟢" if active else "🔴"
            mk.add(_btn(f"{icon} [{jid[:6]}] Every {hrs}h → {ch}", "noop"))
            mk.row(_btn(f"⏹️ Stop {jid[:6]}", f"backup_stop|{jid}"), _btn(f"🗑️ Del {jid[:6]}",  f"backup_del|{jid}"))
    
    mk.add(_btn("➕ Add New Auto Backup Job", "backup_add_job"))
    mk.add(_btn("💾 Backup Now (Unified ZIP)", "backup_now"))
    mk.add(_btn("📥 Restore Unified Backup (ZIP)", "upload_restore_db"))
    mk.add(_btn("🔙 Back", "main_menu"))
    return mk

def kb_sys_monitor():
    mk = types.InlineKeyboardMarkup(row_width=2)
    mk.row(_btn("🔄 Refresh", "sys_monitor"), _btn("⏹️ Stop All", "stop_all"))
    mk.row(_btn("🔧 Shell Cmd", "shell_cmd"), _btn("🔙 Back",     "main_menu"))
    return mk

# VPS Explorer Logic
PAGE_SIZE   = 8
EXT_GROUPS  = {
    "ALL":  [], "PY": [".py",".js"], "DB": [".db",".sqlite",".sqlite3",".sql"],
    "TXT":  [".txt",".log",".md",".cfg",".conf",".ini",".env",".json",".yaml",".yml",".xml"],
    "IMG":  [".jpg",".jpeg",".png",".gif",".webp"],
    "ARCH": [".zip",".tar",".gz",".bz2",".rar",".7z"],
    "DOCS": [".pdf",".docx",".xlsx",".pptx"],
}
FILTER_ICONS = {"ALL":"🔧","PY":"🐍","DB":"🗄️","TXT":"📝","IMG":"🖼️","ARCH":"📦","DOCS":"📄"}

def _vps_entries(path, exts):
    try: entries = list(os.scandir(path))
    except PermissionError: return [], [], "🔒 Permission denied"
    except Exception as e: return [], [], str(e)
    dirs  = sorted([e for e in entries if e.is_dir(follow_symlinks=False)],  key=lambda x: x.name.lower())
    files = [e for e in entries if e.is_file(follow_symlinks=False)]
    if exts: files = [f for f in files if os.path.splitext(f.name)[1].lower() in exts]
    files = sorted(files, key=lambda x: x.name.lower())
    return dirs, files, None

def _build_vps_kb(chat_id, path, page=None):
    fkey = _VPS_FILTER.get(chat_id, "ALL")
    exts = EXT_GROUPS.get(fkey, [])
    dirs, files, err = _vps_entries(path, exts)
    if err: return f"❌ {err}", None

    items = []
    for d in dirs:
        try: cnt = sum(1 for _ in os.scandir(os.path.join(path, d.name)))
        except Exception: cnt = 0
        items.append(("dir", d.name, os.path.join(path, d.name), 0, cnt))
    for f in files:
        try: sz = f.stat().st_size
        except Exception: sz = 0
        items.append(("file", f.name, os.path.join(path, f.name), sz, 0))

    total_pg = max(1, math.ceil(len(items) / PAGE_SIZE))

    state = _VPS_STATE.get(chat_id, {"path": path, "page": 0, "history": {}})
    if "history" not in state: state["history"] = {}

    if page is None: page = state["history"].get(path, 0)
    page = max(0, min(page, total_pg - 1))

    state["path"] = path
    state["page"] = page
    state["history"][path] = page
    _VPS_STATE[chat_id] = state

    chunk = items[page * PAGE_SIZE:(page + 1) * PAGE_SIZE]

    mk = types.InlineKeyboardMarkup(row_width=1)
    for kind, name, full, size, cnt in chunk:
        if kind == "dir":
            lbl = f"📁 {name}  [{cnt}]"
            mk.add(_btn(lbl, f"vps_cd|{full}"))
        else:
            icon = get_file_icon(name)
            lbl = f"{icon} {name}  [{_human_size(size)}]"
            mk.add(_btn(lbl, f"vps_file|{full}"))

    nav = []
    if page > 0:            nav.append(_btn("⬅️",   "vps_nav|prev"))
    nav.append(_btn(f"{page+1}/{total_pg}", "noop"))
    if page < total_pg - 1: nav.append(_btn("➡️", "vps_nav|next"))
    if nav: mk.row(*nav)

    ctrl = []
    if path != "/": ctrl.append(_btn("⬆️ Up", "vps_nav|up"))
    ctrl.append(_btn("🏠 Root", "vps_nav|root"))
    mk.row(*ctrl)
    mk.row(_btn(f"🔍 {FILTER_ICONS[fkey]} {fkey}", "vps_filter"), _btn("📦 ZIP Dir", "vps_nav|zip"))
    mk.row(_btn("📸 Screenshot", "vps_nav|screenshot"), _btn("🔙 Menu", "main_menu"))

    text = (f"🖥️ *VPS Explorer*\n"
            f"📂 `{path}`\n"
            f"📁 {len(dirs)} dirs  |  📄 {len(files)} files  |  Pg {page+1}/{total_pg}\n"
            f"🔍 Filter: *{fkey}*")
    return text, mk

def kb_vps_filter(current):
    mk = types.InlineKeyboardMarkup(row_width=2)
    row = []
    for k, icon in FILTER_ICONS.items():
        mark = "✅" if k == current else ""
        row.append(_btn(f"{mark}{icon} {k}", f"vps_setfilter|{k}"))
        if len(row) == 2: mk.row(*row); row = []
    if row: mk.row(*row)
    mk.add(_btn("🔙 Back", "vps_open"))
    return mk

def kb_vpsfile(fpath):
    mk = types.InlineKeyboardMarkup(row_width=2)
    mk.row(_btn("⬇️ Download", f"vps_dl|{fpath}"), _btn("🗑️ Delete🔐",  f"vps_del|{fpath}"))
    if fpath.endswith(".zip"):
        mk.add(_btn("📂 Extract to Folders", f"vps_extract|{fpath}"))
    mk.add(_btn("🔙 Back", "vps_open"))
    return mk

# Zip & Backup Helpers
def extract_zip_to_vault(zip_bytes: bytes, folder_name: str, mode: str = "flat") -> dict:
    stats = {"files": 0, "folders": 0, "scripts": 0, "dbs": 0, "others": 0}
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
        for item in zf.infolist():
            if item.is_dir():
                stats["folders"] += 1
                continue
            if mode == "flat":
                base_name = os.path.basename(item.filename)
                if not base_name: continue
                filename = base_name
            else:
                filename = item.filename.replace("\\", "/").lstrip("/")
                if not filename: continue

            data = zf.read(item)
            vault_save("folder_file", filename, data, folder_name)
            stats["files"] += 1
            fl = filename.lower()
            if fl.endswith(SCRIPT_EXTS):   stats["scripts"] += 1
            elif fl.endswith(DB_EXTS):     stats["dbs"] += 1
            else:                          stats["others"] += 1
    return stats

def zip_folder_bytes(folder_name: str) -> bytes:
    rows = vault_list("folder_file", folder=folder_name)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for _, fname, _, _ in rows:
            data = vault_get("folder_file", fname, folder_name)
            if data: zf.writestr(fname, data)
    return buf.getvalue()

def zip_path_to_tmp(path: str) -> str:
    tmp = tempfile.mktemp(suffix=".zip")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zf:
        if os.path.isfile(path):
            zf.write(path, os.path.basename(path))
        else:
            for rt, dirs, files in os.walk(path):
                for fn in files:
                    fp = os.path.join(rt, fn)
                    try: zf.write(fp, os.path.relpath(fp, path))
                    except Exception: pass
    return tmp

def _create_unified_backup_zip() -> str:
    tmp = tempfile.mktemp(suffix=".zip")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zf:
        if os.path.exists(DB_FILE): zf.write(DB_FILE, "vault.db")
        if os.path.exists(LARGE_MEDIA_VAULT):
            for root, dirs, files in os.walk(LARGE_MEDIA_VAULT):
                for file in files:
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, BASE_DIR) 
                    zf.write(file_path, arcname)
    return tmp

def _do_backup(chat_id=None):
    ch = BACKUP_CHANNEL or _db_get("backup_channel")
    if not ch:
        if chat_id: bot.send_message(chat_id, "⚠️ Backup channel set nahi hai.", parse_mode="Markdown")
        return
    try:
        ch_int = int(ch)
        sname, _ = _get_active_userbot()
        if not sname or not PYROGRAM_AVAILABLE:
            raise Exception("Active Userbot nahi mila!")

        if chat_id: bot.send_message(chat_id, "⏳ Generating Unified Backup ZIP...")
        zip_path = _create_unified_backup_zip()
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        caption = f"📦 *Unified Auto Backup*\nDate: {ts}"

        _userbot_upload_thread(sname, ch_int, zip_path, caption)
        if os.path.exists(zip_path): os.remove(zip_path)
        if chat_id: bot.send_message(chat_id, f"✅ Unified Backup sent to `{ch}`", parse_mode="Markdown")
    except Exception as e:
        if chat_id: bot.send_message(chat_id, f"❌ Backup failed: `{e}`", parse_mode="Markdown")

def _backup_job_worker(job_id):
    con = _db_connect()
    row = con.execute("SELECT interval_hours, target_channel, active FROM backup_jobs WHERE job_id=?", (job_id,)).fetchone()
    con.close()
    if not row: return
    interval_h, channel, _ = row
    
    while True:
        time.sleep(interval_h * 3600)
        con2 = _db_connect()
        r2 = con2.execute("SELECT active FROM backup_jobs WHERE job_id=?", (job_id,)).fetchone()
        con2.close()
        if not r2 or not r2[0]: break
        
        try:
            ch_int = int(channel)
            sname, _ = _get_active_userbot()
            if not sname or not PYROGRAM_AVAILABLE: continue
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            zip_path = _create_unified_backup_zip()
            _userbot_upload_thread(sname, ch_int, zip_path, f"📦 Auto Unified Backup [{job_id[:6]}] — {ts}")
            if os.path.exists(zip_path): os.remove(zip_path)
        except Exception as e:
            log.error(f"Auto Backup error: {e}")

def _start_backup_jobs():
    con = _db_connect()
    jobs = con.execute("SELECT job_id FROM backup_jobs WHERE active=1").fetchall()
    con.close()
    for (jid,) in jobs:
        if jid not in _BACKUP_THREADS:
            t = threading.Thread(target=_backup_job_worker, args=(jid,), daemon=True)
            t.start()
            _BACKUP_THREADS[jid] = t

# Userbot MTProto Engine
_USERBOT_LOCK = threading.Lock()

def _get_active_userbot():
    con = _db_connect()
    row = con.execute("SELECT name, target_channel FROM userbot_sessions WHERE logged_in=1 LIMIT 1").fetchone()
    con.close()
    return (row[0], row[1]) if row else (None, None)

def _userbot_upload_thread(session_name, chat_id_tg, file_path, caption):
    result_box = [False]
    err_box    = [None]
    done_event = threading.Event()

    def _run():
        with _USERBOT_LOCK:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                async def _up():
                    async with PyroClient(session_name, api_id=PYROGRAM_API_ID,
                                     api_hash=PYROGRAM_API_HASH, no_updates=True) as app:
                        me = await app.get_me()
                        target_chat = "me" if str(chat_id_tg) == str(me.id) else chat_id_tg
                        await app.send_document(chat_id=target_chat, document=file_path, caption=caption)
                        result_box[0] = True
                loop.run_until_complete(_up())
            except Exception as e:
                err_box[0] = e
            finally:
                loop.close()
                done_event.set()

    t = threading.Thread(target=_run, daemon=True)
    t.start()
    done_event.wait(timeout=300)
    if err_box[0]: raise err_box[0]

def _pyrogram_bot_download_bypass(chat_id, message_id, fname, step, status_msg_id):
    con = _db_connect()
    row = con.execute("SELECT name, user_id FROM userbot_sessions WHERE logged_in=1 LIMIT 1").fetchone()
    con.close()

    if not row:
        bot.edit_message_text("❌ Error: Userbot Login is required for >20MB downloads!", chat_id, status_msg_id)
        return

    session_name = row[0]
    ub_user_id = int(row[1])

    try:
        bot_info = bot.get_me()
        bot.forward_message(ub_user_id, chat_id, message_id)
    except Exception as e:
        bot.edit_message_text(f"❌ Forward Error: {e}", chat_id, status_msg_id)
        return

    async def _dl():
        with _USERBOT_LOCK:
            try:
                async with PyroClient(session_name, api_id=PYROGRAM_API_ID,
                                      api_hash=PYROGRAM_API_HASH, no_updates=True) as app:
                    target_chat = bot_info.username
                    pyro_msg = None
                    async for msg in app.get_chat_history(target_chat, limit=5):
                        if msg.media:
                            pyro_msg = msg
                            break

                    if not pyro_msg: return
                    tmp_path = os.path.join(tempfile.gettempdir(), f"temp_{fname}")
                    await app.download_media(pyro_msg, file_name=tmp_path)

                    with open(tmp_path, "rb") as f: data = f.read()
                    os.remove(tmp_path)

                    try:
                        await pyro_msg.delete()
                        bot.delete_message(chat_id, status_msg_id)
                    except Exception: pass

                    _process_uploaded_data(chat_id, None, fname, data, step)
            except Exception as e:
                bot.send_message(chat_id, f"❌ Download error: {e}")

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.run_until_complete(_dl())
    loop.close()

# System Monitor & Logs
def get_sys_info() -> str:
    cpu  = psutil.cpu_percent(interval=1)
    ram  = psutil.virtual_memory()
    disk = psutil.disk_usage("/")
    uptime_s = int(time.time() - psutil.boot_time())
    h, rem = divmod(uptime_s, 3600); m = rem // 60
    running_count = sum(1 for k in list(RUNNING.keys()) if is_running(k))
    
    text  = f"📊 *VPS System Monitor (V3)*\n━━━━━━━━━━━━━━━━━\n"
    text += f"🖥️ *CPU:* `{cpu}%`\n"
    text += f"🧠 *RAM:* `{ram.used//(1024**2)}MB / {ram.total//(1024**2)}MB ({ram.percent}%)`\n"
    text += f"💾 *Disk:* `{disk.used//(1024**3)}GB / {disk.total//(1024**3)}GB ({disk.percent}%)`\n"
    text += f"⏱️ *Uptime:* `{h}h {m}m`\n"
    text += f"🟢 *Running Scripts:* `{running_count}`\n"
    return text

def _send_logs(chat_id, msg_id, key, edit=False):
    lp = log_path(key)
    if not os.path.exists(lp) or os.path.getsize(lp) == 0:
        content = "(Log is empty)"
    else:
        with open(lp, "rb") as f:
            if os.path.getsize(lp) > 80 * 1024:
                f.seek(-80 * 1024, os.SEEK_END)
            content = f.read().decode("utf-8", errors="ignore")
    if len(content) > 3500: content = "…\n" + content[-3500:]
    status = "🟢 Running" if is_running(key) else "🔴 Stopped"
    fname  = os.path.basename(key)
    text = (f"📜 *{fname}*\n{status} | `{datetime.now().strftime('%H:%M:%S')}`\n"
            f"━━━━━━━━━━━━\n```\n{content}\n```")
    mk = kb_logs(key)
    _eorsend(chat_id, msg_id, text, reply_markup=mk)

def _run_shell(chat_id, cmd_str):
    msg = bot.send_message(chat_id, f"⚙️ Running: `{cmd_str}`…", parse_mode="Markdown")
    def _r():
        try:
            r = subprocess.run(cmd_str, shell=True, capture_output=True, text=True, timeout=60)
            out = ((r.stdout or "") + (r.stderr or ""))[-3000:] or "(no output)"
            bot.edit_message_text(f"```\n{out}\n```", chat_id, msg.message_id, parse_mode="Markdown")
        except Exception as e:
            bot.send_message(chat_id, f"❌ {e}")
    threading.Thread(target=_r, daemon=True).start()

# Auth System
def _ask_pw(chat_id):
    _AWAITING_PW.add(chat_id)
    bot.send_message(chat_id, "🔐 *DB Password enter karein unlock karne ke liye:*", parse_mode="Markdown")

def _unlock_db(chat_id, pw: str) -> bool:
    global _DB_KEY, _DB_UNLOCKED, ACTIVE_ADMIN
    if db_verify_pw(pw):
        _DB_KEY = pw
        _DB_UNLOCKED = True
        ACTIVE_ADMIN = chat_id
        _AWAITING_PW.discard(chat_id)
        _start_backup_jobs()
        _resume_auto_scripts(chat_id)
        return True
    return False

def _resume_auto_scripts(chat_id):
    saved_scripts = json.loads(_db_get("auto_scripts") or "[]")
    if not saved_scripts: return
    for key in saved_scripts:
        time.sleep(1)
        folder, filename = key.split("/", 1) if "/" in key else ("", key)
        category = "folder_file" if "/" in key else "script"
        data = vault_get(category, filename, folder)
        if data:
            run_script(key, category, filename, folder, chat_id, attempt=1, auto_restart=True)

# Command Handlers
@bot.message_handler(commands=["start"])
def cmd_start(m):
    uid = m.from_user.id
    if uid not in ALLOWED_ADMINS: return
    cid = m.chat.id

    if not db_password_set():
        bot.send_message(cid,
            "👋 *Welcome to Admin V3 (@gayahulifebot)!*\n\n"
            "Pehle DB encryption password set karein:\n`/setpassword YOUR_STRONG_PASSWORD`",
            parse_mode="Markdown")
        return

    global ACTIVE_ADMIN, _DB_UNLOCKED
    if _DB_UNLOCKED:
        ACTIVE_ADMIN = uid
        bot.send_message(cid, "👑 *Admin Script Manager V3*\nControl Panel Options:",
                         parse_mode="Markdown", reply_markup=kb_main())
        return

    _ask_pw(cid)

@bot.message_handler(commands=["setpassword"])
def cmd_setpw(m):
    uid = m.from_user.id
    if uid not in ALLOWED_ADMINS: return
    global _DB_KEY, _DB_UNLOCKED, ACTIVE_ADMIN
    
    if os.path.exists(DB_FILE):
        bot.reply_to(m, "❌ Password already set. Use /start to unlock."); return
    parts = m.text.split(None, 1)
    if len(parts) < 2:
        bot.reply_to(m, "Usage: `/setpassword YOUR_PASSWORD`", parse_mode="Markdown"); return
    pw = parts[1].strip()
    if len(pw) < 4:
        bot.reply_to(m, "❌ Password too short (min 4 chars)."); return

    _DB_KEY = pw
    _db_init()
    db_set_pw(pw)
    _DB_UNLOCKED = True
    ACTIVE_ADMIN = uid
    bot.reply_to(m, "✅ *Password Set Successfully!*", parse_mode="Markdown", reply_markup=kb_main())

@bot.message_handler(commands=["setbackupchannel"])
def cmd_set_bch(m):
    if not is_admin(m.from_user.id): return
    parts = m.text.split(None, 1)
    if len(parts) < 2: return
    global BACKUP_CHANNEL
    BACKUP_CHANNEL = parts[1].strip()
    _db_set("backup_channel", BACKUP_CHANNEL)
    bot.reply_to(m, f"✅ Backup channel: `{BACKUP_CHANNEL}`", parse_mode="Markdown")

@bot.message_handler(commands=["shell"])
def cmd_shell(m):
    if not is_admin(m.from_user.id): return
    if not _DB_UNLOCKED: _ask_pw(m.chat.id); return
    parts = m.text.split(None, 1)
    if len(parts) >= 2: _run_shell(m.chat.id, parts[1])

# Message & Upload Handler
@bot.message_handler(content_types=["text"])
def handle_text(m):
    uid = m.from_user.id
    cid = m.chat.id

    if cid in _AWAITING_PW and uid in ALLOWED_ADMINS:
        pw = m.text.strip()
        if _unlock_db(cid, pw):
            bot.send_message(cid, "✅ *Unlocked successfully!* Welcome Admin.", parse_mode="Markdown", reply_markup=kb_main())
        else:
            bot.send_message(cid, "❌ Wrong password! Try again:")
            _AWAITING_PW.add(cid)
        return

    if not is_admin(uid): return

    step = _STEP.get(cid)
    if step:
        _STEP.pop(cid)
        s = step["step"]

        if s == "upload_script": pass
        elif s == "shell_input": _run_shell(cid, m.text.strip())
        elif s == "input_to_script":
            key = step["key"]
            info = RUNNING.get(key)
            if info and info.get("proc") and info["proc"].stdin:
                try:
                    info["proc"].stdin.write(m.text + "\n")
                    info["proc"].stdin.flush()
                    bot.send_message(cid, f"📨 Input sent to `{os.path.basename(key)}`", parse_mode="Markdown")
                except Exception as e: bot.send_message(cid, f"❌ {e}")

    elif not _DB_UNLOCKED:
        _ask_pw(cid)

@bot.message_handler(content_types=["document","video","audio","animation","voice","photo"])
def handle_doc(m):
    if not is_admin(m.from_user.id): return
    cid  = m.chat.id
    step = _STEP.get(cid)
    if not step: return
    _STEP.pop(cid)

    media = m.document or m.video or m.audio or m.animation or m.voice
    if not media and m.photo: media = m.photo[-1]
    if not media: return

    fname   = getattr(media, "file_name", None) or f"file_{m.message_id}"
    fsize   = getattr(media, "file_size", 0)
    file_id = getattr(media, "file_id", None)

    if fsize > 20 * 1024 * 1024:
        status_msg = bot.reply_to(m, f"⏳ Large file (`{_human_size(fsize)}`). MTProto download…")
        threading.Thread(target=_pyrogram_bot_download_bypass,
                         args=(cid, m.message_id, fname, step, status_msg.message_id), daemon=True).start()
        return

    try:
        fi   = bot.get_file(file_id)
        data = bot.download_file(fi.file_path)
        _process_uploaded_data(cid, m, fname, data, step)
    except Exception as e:
        bot.reply_to(m, f"❌ Download failed: {e}")

def _process_uploaded_data(cid, m, fname, data: bytes, step):
    s = step["step"]
    if s == "upload_script":
        if not fname.endswith((".py", ".js")):
            bot.send_message(cid, "⚠️ Only .py/.js allowed."); return
        vault_save("script", fname, data)
        bot.send_message(cid, f"✅ `{fname}` saved to DB.", parse_mode="Markdown", reply_markup=kb_script_ctrl(fname))
    elif s == "upload_zip":
        base_folder_name = os.path.splitext(fname)[0]
        vault_save("folder_file", fname, data, base_folder_name)
        bot.send_message(cid, f"✅ Saved in folder `{base_folder_name}`.", parse_mode="Markdown", reply_markup=kb_folders())

# Callback Query Handler
@bot.callback_query_handler(func=lambda c: True)
def handle_cb(call):
    uid = call.from_user.id
    if not is_admin(uid):
        bot.answer_callback_query(call.id, "❌ Access Denied", show_alert=True)
        return

    data = call.data
    if data.startswith("c|") and data in _CB_CACHE:
        data = _CB_CACHE[data]

    cid = call.message.chat.id
    mid = call.message.message_id
    bot.answer_callback_query(call.id)

    if data == "noop": return
    if data == "main_menu":
        _eorsend(cid, mid, "👑 *Admin Script Manager V3*\nControl Panel Options:", reply_markup=kb_main())
        return

    if data == "list_scripts":
        sc = get_scripts()
        _eorsend(cid, mid, f"📋 *Scripts* ({len(sc)} total)\n🟢=Running 🔴=Stopped", reply_markup=kb_scripts())
        return

    if data == "upload":
        _STEP[cid] = {"step": "upload_script"}
        bot.send_message(cid, "📤 `.py` ya `.js` file bhejo:")
        return

    if data.startswith("script|"):
        fname  = data[7:]
        status = "🟢 Running" if is_running(fname) else "🔴 Stopped"
        _eorsend(cid, mid, f"📄 *{fname}*\nStatus: {status}", reply_markup=kb_script_ctrl(fname))
        return

    if data.startswith("run_key|"):
        key   = data[8:]
        fname = os.path.basename(key)
        bot.edit_message_text(f"⏳ `{fname}` is starting…", cid, mid, parse_mode="Markdown")
        threading.Thread(target=run_script, args=(key, "script", fname, "", cid), daemon=True).start()
        return

    if data.startswith("stop|"):
        key = data[5:]
        kill_script(key)
        _eorsend(cid, mid, f"🛑 `{os.path.basename(key)}` stopped.", reply_markup=kb_scripts())
        return

    if data == "list_folders":
        _eorsend(cid, mid, "📁 *Folders*", reply_markup=kb_folders())
        return

    if data == "sys_monitor":
        _eorsend(cid, mid, get_sys_info(), reply_markup=kb_sys_monitor())
        return

    if data == "vps_open":
        state = _VPS_STATE.get(cid, {"path": "/", "page": 0})
        text, mk = _build_vps_kb(cid, state["path"], None)
        if mk: _eorsend(cid, mid, text, reply_markup=mk)
        return

# Cleanups & Polling Loop
def _cleanup_all():
    for k in list(RUNNING.keys()): kill_script(k)

atexit.register(_cleanup_all)

if __name__ == "__main__":
    log.info("Starting Admin Script Manager Bot...")
    while True:
        try:
            bot.infinity_polling(timeout=60, long_polling_timeout=30)
        except Exception as e:
            time.sleep(5)
