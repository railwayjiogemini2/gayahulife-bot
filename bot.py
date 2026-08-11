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
        subprocess.run([sys.executable, "-m", "pip", "install", pkg, "--break-system-packages"], capture_output=True)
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
        import sqlite3 as sqlcipher
        _SQLCIPHER_MODE = "sqlite3_FALLBACK"

import base64

# ==========================================
# ⚙️ CONFIGURATION (@gayahulifebot)
# ==========================================
API_TOKEN       = "8553614399:AAFLDjLg3zyvGBVxIDtJWbRofvHzzxqmXxI" 
ALLOWED_ADMINS  = [6860106371]  # Aapki Admin Telegram ID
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

_DB_UNLOCKED = False
_DB_KEY = None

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

def _db_init():
    con = _db_connect()
    con.execute("CREATE TABLE IF NOT EXISTS vault_meta (key TEXT PRIMARY KEY, value TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS files_vault (id INTEGER PRIMARY KEY AUTOINCREMENT, category TEXT NOT NULL, folder TEXT DEFAULT '', filename TEXT NOT NULL, content BLOB NOT NULL, size INTEGER DEFAULT 0, added_at TEXT, is_local INTEGER NOT NULL DEFAULT 0, file_path TEXT DEFAULT NULL, UNIQUE(category, folder, filename))")
    con.execute("CREATE TABLE IF NOT EXISTS userbot_sessions (name TEXT PRIMARY KEY, phone TEXT, user_id TEXT, logged_in INTEGER DEFAULT 0, target_channel TEXT, added_at TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS backup_jobs (job_id TEXT PRIMARY KEY, interval_hours INTEGER, target_channel TEXT, active INTEGER DEFAULT 1, last_run TEXT, added_at TEXT)")
    con.commit()
    con.close()

def db_set_pw(pw: str):
    con = _db_connect()
    con.execute("CREATE TABLE IF NOT EXISTS vault_meta(key TEXT PRIMARY KEY, value TEXT)")
    con.execute("INSERT OR REPLACE INTO vault_meta(key,value) VALUES(?,?)", ("pw_hash", hashlib.sha256(pw.encode()).hexdigest()))
    con.commit()
    con.close()

bot = telebot.TeleBot(API_TOKEN)
logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)

# Basic Controls & Handlers
@bot.message_handler(commands=["start"])
def cmd_start(m):
    uid = m.from_user.id
    if uid not in ALLOWED_ADMINS: return
    cid = m.chat.id

    if not db_password_set():
        bot.send_message(cid, "👋 *Welcome to Admin V3 (@gayahulifebot)!*\n\nPehle DB encryption password set karein:\n`/setpassword YOUR_STRONG_PASSWORD`", parse_mode="Markdown")
        return
        
    global ACTIVE_ADMIN, _DB_UNLOCKED
    if _DB_UNLOCKED and ACTIVE_ADMIN == uid:
        bot.send_message(cid, "👑 *Admin Script Manager V3*\nSystem is unlocked and ready.", parse_mode="Markdown")
        return

    bot.send_message(cid, "🔐 *Please enter your DB Password to unlock:*", parse_mode="Markdown")

@bot.message_handler(commands=["setpassword"])
def cmd_setpw(m):
    uid = m.from_user.id
    if uid not in ALLOWED_ADMINS: return
    global _DB_KEY, _DB_UNLOCKED, ACTIVE_ADMIN
    
    if os.path.exists(DB_FILE):
        bot.reply_to(m, "❌ Password already set. Use /start to unlock.")
        return
        
    parts = m.text.split(None, 1)
    if len(parts) < 2:
        bot.reply_to(m, "Usage: `/setpassword YOUR_PASSWORD`", parse_mode="Markdown")
        return
        
    pw = parts[1].strip()
    if len(pw) < 4:
        bot.reply_to(m, "❌ Password too short (min 4 chars).")
        return
        
    _DB_KEY = pw
    _db_init()
    db_set_pw(pw)
    _DB_UNLOCKED = True
    ACTIVE_ADMIN = uid
    bot.reply_to(m, "✅ *Password Set Successfully!*\nAb /start bhej kar bot control kar sakte hain.", parse_mode="Markdown")

@bot.message_handler(content_types=["text"])
def handle_text(m):
    uid = m.from_user.id
    cid = m.chat.id
    if uid not in ALLOWED_ADMINS: return
    
    global _DB_KEY, _DB_UNLOCKED, ACTIVE_ADMIN
    if not _DB_UNLOCKED:
        pw = m.text.strip()
        if db_verify_pw(pw):
            _DB_KEY = pw
            _DB_UNLOCKED = True
            ACTIVE_ADMIN = uid
            bot.send_message(cid, "✅ *Unlocked successfully!* Welcome Admin.", parse_mode="Markdown")
        else:
            bot.send_message(cid, "❌ Wrong Password! Try again.")

if __name__ == "__main__":
    log.info("Starting @gayahulifebot Manager...")
    while True:
        try:
            bot.infinity_polling(timeout=60, long_polling_timeout=30)
        except Exception as e:
            time.sleep(5)