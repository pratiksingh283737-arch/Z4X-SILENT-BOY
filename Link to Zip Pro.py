#!/usr/bin/env python3
"""
ULTIMATE WEBSITE DOWNLOADER BOT - Z4X EDITION
Combined Features:
- Z4X Bot's ALL management features
- Clean URL-to-ZIP from second bot
- Owner: @z4x_silent_boy
"""

import os
import json
import logging
import io
import zipfile
import subprocess
import tempfile
import shutil
import time
import random
import string
from datetime import datetime, timedelta
from typing import Dict, List
import re

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, BotCommand
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters
from telegram.constants import ParseMode

# ===================== CONFIGURATION =====================
BOT_TOKEN = "8325007274:AAG39UKQ3C1MOSpHoEZrtpYRZD8A1D7pl-8"

# OWNER DETAILS - Z4X Silent Boy
OWNER_ID = 7278872449
OWNER_USERNAME = "@devkushwaha8970"
OWNER_NAME = "Z4X Silent Boy"

# ADMINS LIST
ADMINS = [OWNER_ID, 8209073816 ]

# PROMOTION CHANNELS
PROMOTION_CHANNEL = "https://t.me/Digitalindia8"
PROMOTION_GROUPS = [
    "https://t.me/Bhaichara19",
    "https://t.me/z4xdevloper"
]

# QR Code Image URL
QR_CODE_URL = "https://i.ibb.co/rSjR11b/7b5ea7bfd31a.jpg"

# MAX FILE SIZE
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB

# FILES - Z4X System
USERS_FILE = "users.json"
ADMINS_FILE = "admins.json"
SETTINGS_FILE = "settings.json"
KEYS_FILE = "subscription_keys.json"

# ===================== LOGGING =====================
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ===================== DATA MANAGEMENT =====================
def load_json(file: str) -> Dict:
    """Load JSON file - Z4X System"""
    try:
        if os.path.exists(file):
            with open(file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    except Exception as e:
        logger.error(f"Error loading {file}: {e}")
        return {}

def save_json(file: str, data: Dict):
    """Save JSON file - Z4X System"""
    try:
        with open(file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
    except Exception as e:
        logger.error(f"Error saving {file}: {e}")
        return False
    return True

# Initialize databases - Z4X System
users_db = load_json(USERS_FILE)
admins_db = load_json(ADMINS_FILE)
settings_db = load_json(SETTINGS_FILE)
keys_db = load_json(KEYS_FILE)

# Default settings - Z4X System
if "maintenance" not in settings_db:
    settings_db["maintenance"] = False
if "broadcast_msg" not in settings_db:
    settings_db["broadcast_msg"] = "📢 New update available!"
if "owner_details" not in settings_db:
    settings_db["owner_details"] = {
        "id": OWNER_ID,
        "username": OWNER_USERNAME,
        "name": OWNER_NAME
    }
if "auto_forward" not in settings_db:
    settings_db["auto_forward"] = True
if "reply_feature" not in settings_db:
    settings_db["reply_feature"] = True

save_json(SETTINGS_FILE, settings_db)

# ===================== FEATURE 1: KEY GENERATION (Z4X) =====================
def generate_key(plan: str = "premium", days: int = 30, downloads: int = 100) -> str:
    """Generate subscription key - Z4X System"""
    chars = string.ascii_uppercase + string.digits
    key = f"Z4X-{''.join(random.choices(chars, k=8))}"
    
    key_data = {
        "key": key,
        "plan": plan,
        "days": days,
        "downloads": downloads,
        "generated_by": OWNER_ID,
        "generated_at": datetime.now().isoformat(),
        "expires_at": (datetime.now() + timedelta(days=days)).isoformat(),
        "is_used": False,
        "used_by": None,
        "used_at": None
    }
    
    keys_db[key] = key_data
    save_json(KEYS_FILE, keys_db)
    return key

def activate_key(key: str, user_id: int) -> Dict:
    """Activate subscription key - Z4X System"""
    if key in keys_db and not keys_db[key]["is_used"]:
        key_data = keys_db[key]
        key_data["is_used"] = True
        key_data["used_by"] = user_id
        key_data["used_at"] = datetime.now().isoformat()
        
        # Update user
        user_id_str = str(user_id)
        if user_id_str not in users_db:
            users_db[user_id_str] = create_user(user_id)
        
        users_db[user_id_str]["downloads_left"] += key_data["downloads"]
        users_db[user_id_str]["subscription"] = key_data["plan"]
        users_db[user_id_str]["subscription_expiry"] = key_data["expires_at"]
        
        save_json(KEYS_FILE, keys_db)
        save_json(USERS_FILE, users_db)
        
        return {"success": True, "data": key_data}
    return {"success": False, "error": "Invalid or used key"}

# ===================== HELPER FUNCTIONS (Z4X) =====================
def is_admin(user_id: int) -> bool:
    """Check if user is admin - Z4X System"""
    return user_id in ADMINS or str(user_id) in admins_db

def is_owner(user_id: int) -> bool:
    """Check if user is owner - Z4X System"""
    return user_id == OWNER_ID

def create_user(user_id: int, username: str = "", first_name: str = "") -> Dict:
    """Create new user record - Z4X System"""
    return {
        "id": user_id,
        "username": username,
        "first_name": first_name,
        "downloads_left": 0,
        "total_downloads": 0,
        "subscription": "free",
        "joined_date": datetime.now().isoformat(),
        "last_active": datetime.now().isoformat(),
        "is_banned": False,
        "warnings": 0,
        "messages_sent": 0
    }

def get_user_stats(user_id: int) -> Dict:
    """Get user statistics - Z4X System"""
    user_id_str = str(user_id)
    if user_id_str not in users_db:
        users_db[user_id_str] = create_user(user_id)
        save_json(USERS_FILE, users_db)
    return users_db[user_id_str]

def update_user_activity(user_id: int, username: str = "", first_name: str = ""):
    """Update user's last activity - Z4X System"""
    user_id_str = str(user_id)
    if user_id_str not in users_db:
        users_db[user_id_str] = create_user(user_id, username, first_name)
    
    users_db[user_id_str]["last_active"] = datetime.now().isoformat()
    if username:
        users_db[user_id_str]["username"] = username
    if first_name:
        users_db[user_id_str]["first_name"] = first_name
    
    save_json(USERS_FILE, users_db)

def add_admin(user_id: int, username: str = "") -> bool:
    """Add admin - Z4X System"""
    if str(user_id) not in admins_db and user_id != OWNER_ID:
        admins_db[str(user_id)] = {
            "id": user_id,
            "username": username,
            "added_by": OWNER_ID,
            "added_date": datetime.now().isoformat()
        }
        ADMINS.append(user_id)
        save_json(ADMINS_FILE, admins_db)
        return True
    return False

def remove_admin(user_id: int) -> bool:
    """Remove admin - Z4X System"""
    if str(user_id) in admins_db and user_id != OWNER_ID:
        del admins_db[str(user_id)]
        if user_id in ADMINS:
            ADMINS.remove(user_id)
        save_json(ADMINS_FILE, admins_db)
        return True
    return False

def ban_user(user_id: int, reason: str = "No reason provided") -> bool:
    """Ban user - Z4X System"""
    user_id_str = str(user_id)
    if user_id_str in users_db and not users_db[user_id_str].get("is_banned", False):
        users_db[user_id_str]["is_banned"] = True
        users_db[user_id_str]["ban_reason"] = reason
        users_db[user_id_str]["ban_date"] = datetime.now().isoformat()
        save_json(USERS_FILE, users_db)
        return True
    return False

def unban_user(user_id: int) -> bool:
    """Unban user - Z4X System"""
    user_id_str = str(user_id)
    if user_id_str in users_db and users_db[user_id_str].get("is_banned", False):
        users_db[user_id_str]["is_banned"] = False
        if "ban_reason" in users_db[user_id_str]:
            del users_db[user_id_str]["ban_reason"]
        if "ban_date" in users_db[user_id_str]:
            del users_db[user_id_str]["ban_date"]
        save_json(USERS_FILE, users_db)
        return True
    return False

# ===================== URL TO ZIP FEATURE (From Second Bot) =====================
def clean_url(url):
    """Clean and validate URL - From Second Bot"""
    url = url.strip()
    if url.startswith('www.'):
        url = 'https://' + url
    elif not url.startswith(('http://', 'https://')):
        url = 'https://' + url
    return url

def create_direct_zip(url, download_type="full"):
    """Download and create zip directly - From Second Bot"""
    # Create temporary directory
    temp_dir = tempfile.mkdtemp()
    
    try:
        if download_type == "full":
            cmd = f"""wget --mirror --convert-links --adjust-extension --page-requisites \
                    --no-parent --no-check-certificate -e robots=off \
                    --user-agent="Mozilla/5.0" --quiet -P "{temp_dir}" "{url}" """
        else:
            cmd = f"""wget -r -l 2 -k -p -E --no-check-certificate \
                    -e robots=off --quiet -P "{temp_dir}" "{url}" """
        
        # Execute download
        os.system(cmd)
        
        # Create zip in memory
        zip_buffer = io.BytesIO()
        file_count = 0
        
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as zipf:
            for root, dirs, files in os.walk(temp_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    try:
                        with open(file_path, 'rb') as f:
                            file_data = f.read()
                        
                        arcname = os.path.relpath(file_path, temp_dir)
                        zipf.writestr(arcname, file_data)
                        file_count += 1
                    except:
                        continue
        
        zip_buffer.seek(0)
        
        # Cleanup temp directory
        shutil.rmtree(temp_dir, ignore_errors=True)
        
        return zip_buffer, file_count
        
    except Exception as e:
        # Cleanup on error
        shutil.rmtree(temp_dir, ignore_errors=True)
        raise e

# ===================== BUTTON MENUS (Z4X Style) =====================
def get_main_menu() -> InlineKeyboardMarkup:
    """Main menu buttons - Z4X Style"""
    keyboard = [
        [InlineKeyboardButton("⬇️ DOWNLOAD", callback_data="download_menu"),
         InlineKeyboardButton("💰 BUY", callback_data="buy_menu")],
        [InlineKeyboardButton("📊 STATS", callback_data="my_stats"),
         InlineKeyboardButton("🔑 ACTIVATE KEY", callback_data="activate_key_menu")],
        [InlineKeyboardButton("📢 JOIN CHANNEL", url=PROMOTION_CHANNEL),
         InlineKeyboardButton("👥 JOIN GROUP", url=PROMOTION_GROUPS[0])],
        [InlineKeyboardButton("🆘 HELP", callback_data="help"),
         InlineKeyboardButton("👑 OWNER", callback_data="owner_info")]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_download_menu() -> InlineKeyboardMarkup:
    """Download menu - Z4X Style"""
    keyboard = [
        [InlineKeyboardButton("🌐 FROM URL", callback_data="url_download"),
         InlineKeyboardButton("⚡ QUICK DOWNLOAD", callback_data="quick_dl")],
        [InlineKeyboardButton("🔙 BACK", callback_data="main_menu")]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_buy_menu() -> InlineKeyboardMarkup:
    """Buy menu with QR Code - Combined"""
    keyboard = [
        [InlineKeyboardButton("₹39 → 10 DOWNLOADS", callback_data="buy_basic")],
        [InlineKeyboardButton("₹99 → 29 DOWNLOADS", callback_data="buy_pro")],
        [InlineKeyboardButton("₹199 → 100 DOWNLOADS", callback_data="buy_premium")],
        [InlineKeyboardButton("🔙 BACK", callback_data="main_menu")]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_admin_menu() -> InlineKeyboardMarkup:
    """Admin menu - Z4X System"""
    keyboard = [
        [InlineKeyboardButton("📢 BROADCAST", callback_data="admin_broadcast"),
         InlineKeyboardButton("👥 USERS", callback_data="admin_users")],
        [InlineKeyboardButton("🚫 BAN USER", callback_data="admin_ban"),
         InlineKeyboardButton("✅ UNBAN", callback_data="admin_unban")],
        [InlineKeyboardButton("⚙️ MAINTENANCE", callback_data="admin_maintenance"),
         InlineKeyboardButton("📊 STATS", callback_data="admin_stats")],
        [InlineKeyboardButton("🔧 ADD ADMIN", callback_data="admin_add"),
         InlineKeyboardButton("🗑️ REMOVE ADMIN", callback_data="admin_remove")],
        [InlineKeyboardButton("🔑 GEN KEY", callback_data="admin_gen_key"),
         InlineKeyboardButton("↩️ REPLY USER", callback_data="admin_reply_user")],
        [InlineKeyboardButton("🔙 MAIN MENU", callback_data="main_menu")]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_back_button(callback_data: str = "main_menu") -> InlineKeyboardMarkup:
    """Simple back button"""
    keyboard = [[InlineKeyboardButton("🔙 BACK", callback_data=callback_data)]]
    return InlineKeyboardMarkup(keyboard)

def get_download_type_keyboard() -> InlineKeyboardMarkup:
    """Download type selection keyboard"""
    keyboard = [
        [InlineKeyboardButton("🌐 Full Source Download", callback_data="full_download")],
        [InlineKeyboardButton("📄 Partial Download", callback_data="partial_download")],
        [InlineKeyboardButton("🚫 Cancel", callback_data="main_menu")]
    ]
    return InlineKeyboardMarkup(keyboard)

def create_qr_keyboard(plan: str):
    """Create QR code and screenshot buttons - From Second Bot"""
    keyboard = [
        [InlineKeyboardButton("📱 VIEW QR CODE", callback_data=f"qr_{plan}")],
        [InlineKeyboardButton("📸 SEND SCREENSHOT", callback_data=f"screenshot_{plan}")],
        [InlineKeyboardButton("🔙 BUY MENU", callback_data="buy_menu")]
    ]
    return InlineKeyboardMarkup(keyboard)

# ===================== COMMAND HANDLERS =====================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start command - Z4X Style"""
    user = update.effective_user
    user_id = user.id
    
    update_user_activity(user_id, user.username, user.first_name)
    
    user_data = get_user_stats(user_id)
    
    welcome_msg = f"""
✨ **WELCOME, {user.first_name}!** ✨

🤖 **Z4X DOWNLOADER BOT**
_Professional Website Downloader_

📊 **YOUR STATUS:**
• Downloads Left: `{user_data.get('downloads_left', 0)}`
• Total Downloads: `{user_data.get('total_downloads', 0)}`
• Account: `{'🚫 BANNED' if user_data.get('is_banned') else '✅ ACTIVE'}`

📢 **JOIN OUR:**
• Channel: {PROMOTION_CHANNEL}
• Groups: {', '.join(PROMOTION_GROUPS)}

👇 **USE BUTTONS BELOW:**
    """
    
    if update.message:
        await update.message.reply_text(
            welcome_msg,
            reply_markup=get_main_menu(),
            parse_mode=ParseMode.MARKDOWN
        )
    elif update.callback_query:
        await update.callback_query.edit_message_text(
            welcome_msg,
            reply_markup=get_main_menu(),
            parse_mode=ParseMode.MARKDOWN
        )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Help command - Z4X Style"""
    help_text = f"""
🆘 **HELP & GUIDE** 🆘

🤖 **HOW TO USE:**
1. Click DOWNLOAD button
2. Send website URL
3. Choose download type
4. Get website as ZIP file

💰 **PRICING:**
• ₹39 → 10 downloads
• ₹99 → 29 downloads  
• ₹199 → 100 downloads

🔑 **SUBSCRIPTION KEYS:**
Use /activate <key> to activate subscription

👑 **OWNER:** {OWNER_NAME}
📞 **SUPPORT:** {OWNER_USERNAME}
    """
    
    if update.message:
        await update.message.reply_text(
            help_text,
            reply_markup=get_main_menu(),
            parse_mode=ParseMode.MARKDOWN
        )
    elif update.callback_query:
        await update.callback_query.edit_message_text(
            help_text,
            reply_markup=get_main_menu(),
            parse_mode=ParseMode.MARKDOWN
        )

async def admin_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Admin panel - Z4X System"""
    user_id = update.effective_user.id
    
    if not is_admin(user_id):
        if update.message:
            await update.message.reply_text("❌ **ACCESS DENIED!**")
        elif update.callback_query:
            await update.callback_query.answer("❌ Access Denied!", show_alert=True)
        return
    
    # Count statistics
    active_today = 0
    today = datetime.now().date()
    banned_count = 0
    total_downloads = 0
    
    for u in users_db.values():
        try:
            last_active = datetime.fromisoformat(u['last_active']).date()
            if last_active == today:
                active_today += 1
            if u.get('is_banned', False):
                banned_count += 1
            total_downloads += u.get('total_downloads', 0)
        except:
            continue
    
    admin_stats = f"""
👑 **ADMIN PANEL** 👑

📊 **STATISTICS:**
• Total Users: `{len(users_db)}`
• Active Today: `{active_today}`
• Banned Users: `{banned_count}`
• Total Downloads: `{total_downloads}`
• Subscription Keys: `{len(keys_db)}`
• Maintenance: `{'✅ ON' if settings_db.get('maintenance') else '❌ OFF'}`

👤 **YOUR ROLE:** {'👑 OWNER' if is_owner(user_id) else '🛡️ ADMIN'}

👇 **SELECT OPTION:**
    """
    
    if update.message:
        await update.message.reply_text(
            admin_stats,
            reply_markup=get_admin_menu(),
            parse_mode=ParseMode.MARKDOWN
        )
    elif update.callback_query:
        await update.callback_query.edit_message_text(
            admin_stats,
            reply_markup=get_admin_menu(),
            parse_mode=ParseMode.MARKDOWN
        )

async def show_user_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show user statistics - Z4X System"""
    query = update.callback_query
    user_id = update.effective_user.id
    user_data = get_user_stats(user_id)
    
    # Format dates
    joined_date = datetime.fromisoformat(user_data['joined_date']).strftime('%d %b %Y')
    last_active = datetime.fromisoformat(user_data['last_active']).strftime('%I:%M %p, %d %b')
    
    stats_text = f"""
📊 **YOUR STATISTICS** 📊

👤 **ACCOUNT INFO:**
• User ID: `{user_id}`
• Username: @{update.effective_user.username or 'N/A'}
• Joined: `{joined_date}`
• Status: `{'🚫 BANNED' if user_data.get('is_banned') else '✅ ACTIVE'}`

⬇️ **DOWNLOAD STATS:**
• Downloads Left: `{user_data['downloads_left']}`
• Total Downloads: `{user_data['total_downloads']}`
• Subscription: `{user_data['subscription'].upper()}`

📅 **LAST ACTIVE:** `{last_active}`

{'♾️ **OWNER PRIVILEGES:** Unlimited Downloads' if is_owner(user_id) else ''}
    """
    
    await query.edit_message_text(
        stats_text,
        reply_markup=get_main_menu(),
        parse_mode=ParseMode.MARKDOWN
    )

async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """User statistics command"""
    user_id = update.effective_user.id
    user_data = get_user_stats(user_id)
    
    # Format dates
    joined_date = datetime.fromisoformat(user_data['joined_date']).strftime('%d %b %Y')
    last_active = datetime.fromisoformat(user_data['last_active']).strftime('%I:%M %p, %d %b')
    
    stats_text = f"""
📊 **YOUR STATISTICS** 📊

👤 **ACCOUNT INFO:**
• User ID: `{user_id}`
• Username: @{update.effective_user.username or 'N/A'}
• Joined: `{joined_date}`
• Status: `{'🚫 BANNED' if user_data.get('is_banned') else '✅ ACTIVE'}`

⬇️ **DOWNLOAD STATS:**
• Downloads Left: `{user_data['downloads_left']}`
• Total Downloads: `{user_data['total_downloads']}`
• Subscription: `{user_data['subscription'].upper()}`

📅 **LAST ACTIVE:** `{last_active}`

{'♾️ **OWNER PRIVILEGES:** Unlimited Downloads' if is_owner(user_id) else ''}
    """
    
    await update.message.reply_text(
        stats_text,
        reply_markup=get_main_menu(),
        parse_mode=ParseMode.MARKDOWN
    )

# ===================== ACTIVATE KEY (Z4X System) =====================
async def activate_key_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Activate subscription key"""
    user_id = update.effective_user.id
    
    if context.args and len(context.args) > 0:
        key = context.args[0].upper()
        result = activate_key(key, user_id)
        
        if result["success"]:
            key_data = result["data"]
            await update.message.reply_text(
                f"✅ **SUBSCRIPTION ACTIVATED!**\n\n"
                f"🔑 Key: `{key}`\n"
                f"📦 Plan: {key_data['plan']}\n"
                f"⬇️ Downloads: {key_data['downloads']}\n"
                f"📅 Valid Until: {datetime.fromisoformat(key_data['expires_at']).strftime('%d %b %Y')}\n\n"
                f"🎉 Enjoy your subscription!",
                parse_mode=ParseMode.MARKDOWN
            )
        else:
            await update.message.reply_text(
                f"❌ **INVALID KEY!**\n\n"
                f"Key `{key}` is invalid or already used.\n"
                f"Contact {OWNER_USERNAME} for help."
            )
    else:
        await update.message.reply_text(
            "🔑 **ACTIVATE SUBSCRIPTION KEY**\n\n"
            "Usage: `/activate <key>`\n\n"
            "Example: `/activate Z4X-ABC123`\n\n"
            "Get keys from @z4x_silent_boy",
            parse_mode=ParseMode.MARKDOWN
        )

# ===================== GENERATE KEY (Z4X System) =====================
async def generate_key_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Generate subscription key (admin only)"""
    user_id = update.effective_user.id
    
    if not is_admin(user_id):
        await update.message.reply_text("❌ **ADMIN ONLY!**")
        return
    
    if context.args and len(context.args) >= 1:
        plan = context.args[0].lower()
        days = int(context.args[1]) if len(context.args) > 1 else 30
        downloads = 100
        
        if plan == "basic":
            downloads = 10
        elif plan == "pro":
            downloads = 29
        elif plan == "premium":
            downloads = 100
        
        key = generate_key(plan, days, downloads)
        await update.message.reply_text(
            f"🔑 **SUBSCRIPTION KEY GENERATED** 🔑\n\n"
            f"Key: `{key}`\n"
            f"Plan: {plan.upper()}\n"
            f"Downloads: {downloads}\n"
            f"Days: {days}\n"
            f"Expires: {(datetime.now() + timedelta(days=days)).strftime('%d %b %Y')}\n\n"
            f"**Send this key to user:**\n"
            f"`/activate {key}`",
            parse_mode=ParseMode.MARKDOWN
        )
    else:
        await update.message.reply_text(
            "🔑 **GENERATE SUBSCRIPTION KEY**\n\n"
            "Usage: `/generate <plan> <days>`\n\n"
            "**Plans:** basic, pro, premium\n"
            "**Example:** `/generate premium 30`",
            parse_mode=ParseMode.MARKDOWN
        )

# ===================== ADMIN COMMAND HANDLERS (Z4X System) =====================
async def handle_add_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle add admin from callback"""
    query = update.callback_query
    user_id = update.effective_user.id
    
    if not is_owner(user_id):
        await query.answer("❌ Owner Only!", show_alert=True)
        return
    
    await query.edit_message_text(
        "🔧 **ADD ADMIN**\n\n"
        "Please reply with the user ID to make admin:\n"
        "Format: `addadmin <user_id>`\n\n"
        "Example: `addadmin 1234567890`",
        parse_mode=ParseMode.MARKDOWN
    )
    context.user_data['awaiting_addadmin'] = True

async def handle_remove_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle remove admin from callback"""
    query = update.callback_query
    user_id = update.effective_user.id
    
    if not is_owner(user_id):
        await query.answer("❌ Owner Only!", show_alert=True)
        return
    
    await query.edit_message_text(
        "🗑️ **REMOVE ADMIN**\n\n"
        "Please reply with the user ID to remove as admin:\n"
        "Format: `removeadmin <user_id>`\n\n"
        "Example: `removeadmin 1234567890`",
        parse_mode=ParseMode.MARKDOWN
    )
    context.user_data['awaiting_removeadmin'] = True

async def handle_ban_user(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle ban user from callback"""
    query = update.callback_query
    user_id = update.effective_user.id
    
    if not is_admin(user_id):
        await query.answer("❌ Admin Only!", show_alert=True)
        return
    
    await query.edit_message_text(
        "🚫 **BAN USER**\n\n"
        "Please reply with the user ID to ban:\n"
        "Format: `ban <user_id> <reason>`\n\n"
        "Example: `ban 1234567890 Spamming`",
        parse_mode=ParseMode.MARKDOWN
    )
    context.user_data['awaiting_ban'] = True

async def handle_unban_user(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle unban user from callback"""
    query = update.callback_query
    user_id = update.effective_user.id
    
    if not is_admin(user_id):
        await query.answer("❌ Admin Only!", show_alert=True)
        return
    
    await query.edit_message_text(
        "✅ **UNBAN USER**\n\n"
        "Please reply with the user ID to unban:\n"
        "Format: `unban <user_id>`\n\n"
        "Example: `unban 1234567890`",
        parse_mode=ParseMode.MARKDOWN
    )
    context.user_data['awaiting_unban'] = True

async def handle_broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle broadcast from callback"""
    query = update.callback_query
    user_id = update.effective_user.id
    
    if not is_admin(user_id):
        await query.answer("❌ Admin Only!", show_alert=True)
        return
    
    await query.edit_message_text(
        "📢 **BROADCAST MESSAGE**\n\n"
        "Reply to this message with text to broadcast:",
        parse_mode=ParseMode.MARKDOWN
    )
    context.user_data['awaiting_broadcast'] = True

# ===================== REPLY TO USER (Z4X System) =====================
async def handle_reply_user(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle reply to user"""
    query = update.callback_query
    user_id = update.effective_user.id
    
    if not is_admin(user_id):
        await query.answer("❌ Admin Only!", show_alert=True)
        return
    
    await query.edit_message_text(
        "↩️ **REPLY TO USER**\n\n"
        "Please reply with:\n"
        "`reply <user_id> <message>`\n\n"
        "Example: `reply 1234567890 Hello! How can I help you?`",
        parse_mode=ParseMode.MARKDOWN
    )
    context.user_data['awaiting_reply'] = True

# ===================== GENERATE KEY FROM CALLBACK (Z4X System) =====================
async def handle_generate_key(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle generate key from callback"""
    query = update.callback_query
    user_id = update.effective_user.id
    
    if not is_admin(user_id):
        await query.answer("❌ Admin Only!", show_alert=True)
        return
    
    keyboard = [
        [InlineKeyboardButton("🔑 BASIC KEY (10 DL)", callback_data="genkey_basic")],
        [InlineKeyboardButton("🔑 PRO KEY (29 DL)", callback_data="genkey_pro")],
        [InlineKeyboardButton("🔑 PREMIUM KEY (100 DL)", callback_data="genkey_premium")],
        [InlineKeyboardButton("🔙 ADMIN MENU", callback_data="admin_menu")]
    ]
    
    await query.edit_message_text(
        "🔑 **GENERATE SUBSCRIPTION KEY**\n\n"
        "Select plan for key generation:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def show_users_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show users list - Z4X System"""
    query = update.callback_query
    user_id = update.effective_user.id
    
    if not is_admin(user_id):
        await query.answer("❌ Admin Only!", show_alert=True)
        return
    
    # Get all users sorted by last active
    sorted_users = sorted(
        users_db.items(),
        key=lambda x: datetime.fromisoformat(x[1]['last_active']),
        reverse=True
    )
    
    users_text = "👥 **USERS LIST** 👥\n\n"
    count = 0
    
    for uid_str, user_data in sorted_users[:20]:
        count += 1
        username = user_data.get('username', 'N/A')
        first_name = user_data.get('first_name', '')
        downloads = user_data.get('total_downloads', 0)
        last_active = datetime.fromisoformat(user_data['last_active']).strftime('%d/%m')
        status = "🚫" if user_data.get('is_banned', False) else "✅"
        
        users_text += f"{count}. {status} `{uid_str}`\n"
        users_text += f"   👤 @{username} | {first_name}\n"
        users_text += f"   📥 {downloads} DL | 📅 {last_active}\n\n"
    
    users_text += f"\n📊 **Total Users:** {len(users_db)}"
    users_text += f"\n🚫 **Banned:** {sum(1 for u in users_db.values() if u.get('is_banned', False))}"
    
    await query.edit_message_text(
        users_text,
        reply_markup=get_back_button("admin_menu"),
        parse_mode=ParseMode.MARKDOWN
    )

# ===================== URL DOWNLOAD =====================
async def handle_url_download(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle URL download"""
    query = update.callback_query
    user_id = update.effective_user.id
    
    await query.edit_message_text(
        "🌐 **URL DOWNLOAD**\n\n"
        "Simply send me any website URL starting with http:// or https://\n\n"
        "**Example:**\n"
        "`https://example.com`\n"
        "`http://test-site.org`\n\n"
        "**Note:** You need downloads balance to use this feature.",
        reply_markup=get_download_menu(),
        parse_mode=ParseMode.MARKDOWN
    )

async def process_url_download(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Process URL download"""
    user_id = update.effective_user.id
    message_text = update.message.text
    user_data = get_user_stats(user_id)
    
    # Check maintenance
    if settings_db.get("maintenance"):
        await update.message.reply_text("🔧 **Bot is under maintenance. Please try later.**")
        return
    
    # Check ban status
    if user_data.get("is_banned"):
        await update.message.reply_text("🚫 **Your account is banned!**")
        return
    
    # Check downloads
    if user_data["downloads_left"] <= 0 and not is_owner(user_id):
        await update.message.reply_text(
            "❌ **No downloads left!**\nUse BUY button to purchase more.",
            reply_markup=get_buy_menu()
        )
        return
    
    # Clean URL
    url = clean_url(message_text)
    context.user_data['download_url'] = url
    
    # Ask for download type
    await update.message.reply_text(
        f"🌐 **Website URL Received**\n\n{url}\n\nPlease choose download type:",
        reply_markup=get_download_type_keyboard(),
        parse_mode=ParseMode.MARKDOWN
    )

async def process_download(update: Update, context: ContextTypes.DEFAULT_TYPE, download_type: str):
    """Process the actual download"""
    query = update.callback_query
    user_id = update.effective_user.id
    user_data = get_user_stats(user_id)
    
    url = context.user_data.get('download_url')
    if not url:
        await query.answer("❌ No URL found!", show_alert=True)
        return
    
    await query.answer()
    await query.edit_message_text(f"⏳ **Starting {download_type.upper()} download...**")
    
    try:
        # Download and create zip
        zip_buffer, file_count = create_direct_zip(url, download_type)
        
        file_size = zip_buffer.getbuffer().nbytes
        file_size_mb = file_size / 1024 / 1024
        
        if file_size > MAX_FILE_SIZE:
            await query.edit_message_text(
                f"❌ **File Too Large**\n\nSize: {file_size_mb:.1f}MB\nLimit: 50MB\n\nTry partial download instead."
            )
            return
        
        # Create filename
        domain = url.replace("https://", "").replace("http://", "").split("/")[0]
        filename = f"{domain}_{download_type}_{int(time.time())}.zip"
        
        # Send file
        await query.edit_message_text("📤 Sending file...")
        
        caption = f"""
✅ **Website Source Downloaded!**

**Details:**
• Website: {url}
• Type: {download_type.upper()} Download
• File Size: {file_size_mb:.2f} MB
• Files: {file_count}

Made By 💤 Z4X Silent Boy 💤
Admin: {OWNER_USERNAME}
{PROMOTION_CHANNEL}
{PROMOTION_GROUPS[0]}
"""
        
        await context.bot.send_document(
            chat_id=query.message.chat_id,
            document=zip_buffer,
            filename=filename,
            caption=caption,
            parse_mode=ParseMode.MARKDOWN
        )
        
        # Update user stats
        if not is_owner(user_id):
            user_data["downloads_left"] -= 1
        user_data["total_downloads"] += 1
        users_db[str(user_id)] = user_data
        save_json(USERS_FILE, users_db)
        
        await query.edit_message_text(f"✅ **Done!** File sent successfully.\n\nFiles: {file_count}\nSize: {file_size_mb:.1f}MB")
        
    except Exception as e:
        logger.error(f"Download error: {e}")
        await query.edit_message_text(
            f"❌ **Error**\n\n{str(e)[:200]}",
            parse_mode=ParseMode.MARKDOWN
        )

# ===================== CALLBACK QUERY HANDLER =====================
async def callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle button callbacks"""
    query = update.callback_query
    await query.answer()
    
    user_id = update.effective_user.id
    data = query.data
    
    # Download type handlers
    if data == "full_download":
        await process_download(update, context, "full")
        return
    elif data == "partial_download":
        await process_download(update, context, "partial")
        return
    
    # Key generation handlers
    elif data.startswith("genkey_"):
        plan = data[7:]
        if plan in ["basic", "pro", "premium"]:
            downloads = 100
            if plan == "basic":
                downloads = 10
            elif plan == "pro":
                downloads = 29
            
            key = generate_key(plan, 30, downloads)
            await query.edit_message_text(
                f"🔑 **KEY GENERATED** 🔑\n\n"
                f"Key: `{key}`\n"
                f"Plan: {plan.upper()}\n"
                f"Downloads: {downloads}\n"
                f"Days: 30\n\n"
                f"**Send to user:**\n"
                f"`/activate {key}`",
                reply_markup=get_back_button("admin_menu"),
                parse_mode=ParseMode.MARKDOWN
            )
        return
    
    # QR Code handlers
    elif data.startswith("qr_"):
        plan = data[3:]
        plan_details = {
            "basic": {"price": 39, "downloads": 10},
            "pro": {"price": 99, "downloads": 29},
            "premium": {"price": 199, "downloads": 100}
        }
        
        if plan in plan_details:
            details = plan_details[plan]
            
            # Send QR code image
            await context.bot.send_photo(
                chat_id=query.message.chat_id,
                photo=QR_CODE_URL,
                caption=f"📱 **QR CODE FOR {plan.upper()} PLAN**\n\n"
                       f"**Amount:** ₹{details['price']}\n"
                       f"**Plan:** {plan.upper()}\n"
                       f"**Downloads:** {details['downloads']}\n\n"
                       f"**Instructions:**\n"
                       f"1. Scan QR code\n"
                       f"2. Pay ₹{details['price']}\n"
                       f"3. Take screenshot\n"
                       f"4. Click SEND SCREENSHOT button",
                parse_mode=ParseMode.MARKDOWN
            )
            
            await query.answer("✅ QR Code sent!")
        return
    
    # Screenshot handlers
    elif data.startswith("screenshot_"):
        plan = data[11:]
        plan_details = {
            "basic": {"price": 39},
            "pro": {"price": 99},
            "premium": {"price": 199}
        }
        
        if plan in plan_details:
            await query.edit_message_text(
                f"📸 **SEND PAYMENT SCREENSHOT**\n\n"
                f"**Plan:** {plan.upper()}\n"
                f"**Amount Paid:** ₹{plan_details[plan]['price']}\n\n"
                f"**Next Steps:**\n"
                f"1. Send payment screenshot\n"
                f"2. Forward it to {OWNER_USERNAME}\n"
                f"3. Wait for account activation\n\n"
                f"**Your downloads will be added within 24 hours**",
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=get_main_menu()
            )
        return
    
    # Common handlers
    handlers = {
        "main_menu": lambda: query.edit_message_text(
            "🏠 **MAIN MENU**\nSelect an option:",
            reply_markup=get_main_menu(),
            parse_mode=ParseMode.MARKDOWN
        ),
        "download_menu": lambda: query.edit_message_text(
            "📥 **DOWNLOAD MENU**\n\n"
            "Send any website URL to download.\n\n"
            "**Examples:**\n"
            "• https://example.com\n"
            "• example.com\n"
            "• http://test-site.org",
            reply_markup=get_download_menu(),
            parse_mode=ParseMode.MARKDOWN
        ),
        "buy_menu": lambda: query.edit_message_text(
            "💰 **PURCHASE DOWNLOADS** 💰\n\n"
            "**PLANS:**\n"
            "• ₹39 → 10 downloads\n"
            "• ₹99 → 29 downloads\n"
            "• ₹199 → 100 downloads\n\n"
            "**Select a plan:**",
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=get_buy_menu()
        ),
        "my_stats": lambda: show_user_stats(update, context),
        "activate_key_menu": lambda: query.edit_message_text(
            "🔑 **ACTIVATE SUBSCRIPTION KEY**\n\n"
            "To activate a subscription key:\n\n"
            "**Method 1:** Use command\n"
            "`/activate YOUR_KEY_HERE`\n\n"
            "**Method 2:** Send key directly\n\n"
            "**Example:**\n"
            "`/activate Z4X-ABC123`\n\n"
            "**Get keys from:** {OWNER_USERNAME}",
            reply_markup=get_back_button("main_menu"),
            parse_mode=ParseMode.MARKDOWN
        ),
        "help": lambda: help_command(update, context),
        "owner_info": lambda: query.edit_message_text(
            f"👑 **BOT OWNER** 👑\n\n"
            f"**Name:** {OWNER_NAME}\n"
            f"**Username:** {OWNER_USERNAME}\n"
            f"**ID:** `{OWNER_ID}`\n\n"
            "📞 **Contact for:**\n"
            "• Subscription keys\n"
            "• Custom bot development\n"
            "• Technical support",
            reply_markup=get_main_menu(),
            parse_mode=ParseMode.MARKDOWN
        ),
        "admin_menu": lambda: admin_command(update, context),
        "url_download": lambda: handle_url_download(update, context),
        "quick_dl": lambda: query.edit_message_text(
            "⚡ **QUICK DOWNLOAD**\n\n"
            "This feature is coming soon!\n\n"
            "For now, use URL download option.",
            reply_markup=get_download_menu(),
            parse_mode=ParseMode.MARKDOWN
        ),
        "admin_broadcast": lambda: handle_broadcast(update, context),
        "admin_users": lambda: show_users_list(update, context),
        "admin_ban": lambda: handle_ban_user(update, context),
        "admin_unban": lambda: handle_unban_user(update, context),
        "admin_maintenance": lambda: toggle_maintenance(update, context),
        "admin_stats": lambda: admin_command(update, context),
        "admin_add": lambda: handle_add_admin(update, context),
        "admin_remove": lambda: handle_remove_admin(update, context),
        "admin_gen_key": lambda: handle_generate_key(update, context),
        "admin_reply_user": lambda: handle_reply_user(update, context)
    }
    
    if data in handlers:
        await handlers[data]()
    
    # Buy handlers
    elif data.startswith("buy_"):
        plan = data[4:]
        plans = {
            "basic": "₹39 → 10 downloads",
            "pro": "₹99 → 29 downloads",
            "premium": "₹199 → 100 downloads"
        }
        
        if plan in plans:
            await query.edit_message_text(
                f"🛒 **PLAN SELECTED: {plan.upper()}** 🛒\n\n"
                f"{plans[plan]}\n\n"
                f"**To purchase:**\n"
                f"1. Click VIEW QR CODE button\n"
                f"2. Scan QR code to pay\n"
                f"3. After payment, click SEND SCREENSHOT\n"
                f"4. Send payment screenshot to {OWNER_USERNAME}\n\n"
                f"**Your account will be activated within 24 hours**",
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=create_qr_keyboard(plan)
            )

async def toggle_maintenance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Toggle maintenance mode"""
    query = update.callback_query
    user_id = update.effective_user.id
    
    if not is_admin(user_id):
        await query.answer("❌ Admin Only!", show_alert=True)
        return
    
    settings_db['maintenance'] = not settings_db.get('maintenance', False)
    save_json(SETTINGS_FILE, settings_db)
    status = "✅ ON" if settings_db['maintenance'] else "❌ OFF"
    await query.edit_message_text(
        f"⚙️ **MAINTENANCE MODE:** {status}\n\n"
        f"Bot is now {'under maintenance' if settings_db['maintenance'] else 'operational'}.",
        reply_markup=get_admin_menu(),
        parse_mode=ParseMode.MARKDOWN
    )

# ===================== MESSAGE HANDLER =====================
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle all messages - COMBINED SYSTEM"""
    user_id = update.effective_user.id
    message_text = update.message.text
    
    update_user_activity(user_id, update.effective_user.username, update.effective_user.first_name)
    
    # Update message count
    user_data = get_user_stats(user_id)
    user_data["messages_sent"] = user_data.get("messages_sent", 0) + 1
    users_db[str(user_id)] = user_data
    save_json(USERS_FILE, users_db)
    
    # Check maintenance
    if settings_db.get("maintenance") and not is_admin(user_id):
        if any(prefix in message_text for prefix in ['http://', 'https://', 'www.']) or '.' in message_text or message_text.startswith('/'):
            await update.message.reply_text("🔧 **Bot is under maintenance. Please try later.**")
        return
    
    # Check ban status
    if user_data.get("is_banned"):
        if any(prefix in message_text for prefix in ['http://', 'https://', 'www.']) or '.' in message_text or message_text.startswith('/'):
            await update.message.reply_text("🚫 **Your account is banned!**")
        return
    
    # Handle admin commands in messages
    if context.user_data.get('awaiting_broadcast') and is_admin(user_id):
        # Broadcast message
        success = 0
        failed = 0
        
        await update.message.reply_text(f"📢 Broadcasting to {len(users_db)} users...")
        
        for uid_str in users_db.keys():
            try:
                await context.bot.send_message(
                    chat_id=int(uid_str),
                    text=f"📢 **BROADCAST:**\n\n{message_text}",
                    parse_mode=ParseMode.MARKDOWN
                )
                success += 1
            except:
                failed += 1
        
        await update.message.reply_text(
            f"✅ **Broadcast Complete!**\n\n"
            f"✅ Success: {success}\n"
            f"❌ Failed: {failed}"
        )
        context.user_data['awaiting_broadcast'] = False
        return
    
    elif context.user_data.get('awaiting_addadmin') and is_owner(user_id):
        # Add admin
        parts = message_text.strip().split()
        if len(parts) >= 2 and parts[0].lower() == "addadmin":
            try:
                target_id = int(parts[1])
                if add_admin(target_id):
                    await update.message.reply_text(f"✅ **Admin added successfully!**\nUser ID: `{target_id}`")
                else:
                    await update.message.reply_text("❌ User is already admin or invalid!")
            except ValueError:
                await update.message.reply_text("❌ Invalid user ID!")
        context.user_data['awaiting_addadmin'] = False
        return
    
    elif context.user_data.get('awaiting_removeadmin') and is_owner(user_id):
        # Remove admin
        parts = message_text.strip().split()
        if len(parts) >= 2 and parts[0].lower() == "removeadmin":
            try:
                target_id = int(parts[1])
                if remove_admin(target_id):
                    await update.message.reply_text(f"✅ **Admin removed successfully!**\nUser ID: `{target_id}`")
                else:
                    await update.message.reply_text("❌ User is not admin or cannot remove owner!")
            except ValueError:
                await update.message.reply_text("❌ Invalid user ID!")
        context.user_data['awaiting_removeadmin'] = False
        return
    
    elif context.user_data.get('awaiting_ban') and is_admin(user_id):
        # Ban user
        parts = message_text.strip().split()
        if len(parts) >= 2 and parts[0].lower() == "ban":
            try:
                target_id = int(parts[1])
                reason = " ".join(parts[2:]) if len(parts) > 2 else "No reason provided"
                
                if ban_user(target_id, reason):
                    await update.message.reply_text(f"✅ **User banned successfully!**\nID: `{target_id}`\nReason: {reason}")
                else:
                    await update.message.reply_text("❌ User already banned or invalid!")
            except ValueError:
                await update.message.reply_text("❌ Invalid user ID!")
        context.user_data['awaiting_ban'] = False
        return
    
    elif context.user_data.get('awaiting_unban') and is_admin(user_id):
        # Unban user
        parts = message_text.strip().split()
        if len(parts) >= 2 and parts[0].lower() == "unban":
            try:
                target_id = int(parts[1])
                if unban_user(target_id):
                    await update.message.reply_text(f"✅ **User unbanned successfully!**\nID: `{target_id}`")
                else:
                    await update.message.reply_text("❌ User not banned or invalid!")
            except ValueError:
                await update.message.reply_text("❌ Invalid user ID!")
        context.user_data['awaiting_unban'] = False
        return
    
    # Reply to user feature
    elif context.user_data.get('awaiting_reply') and is_admin(user_id):
        # Reply to user
        parts = message_text.strip().split()
        if len(parts) >= 3 and parts[0].lower() == "reply":
            try:
                target_id = int(parts[1])
                reply_message = " ".join(parts[2:])
                
                # Send message to target user
                try:
                    await context.bot.send_message(
                        chat_id=target_id,
                        text=f"📨 **MESSAGE FROM ADMIN**\n\n{reply_message}",
                        parse_mode=ParseMode.MARKDOWN
                    )
                    
                    await update.message.reply_text(
                        f"✅ **Message sent successfully!**\n\n"
                        f"👤 To User ID: `{target_id}`\n"
                        f"📝 Message: {reply_message[:100]}...",
                        parse_mode=ParseMode.MARKDOWN
                    )
                except Exception as e:
                    await update.message.reply_text(f"❌ Failed to send message: {str(e)}")
                
            except ValueError:
                await update.message.reply_text("❌ Invalid user ID!")
        context.user_data['awaiting_reply'] = False
        return
    
    # Handle URL downloads
    elif message_text and re.match(r'^https?://', message_text):
        await process_url_download(update, context)
        return
    
    # Handle subscription key activation
    elif message_text and len(message_text) > 5 and "-" in message_text:
        # Might be a subscription key
        if message_text.upper().startswith("Z4X-"):
            result = activate_key(message_text.upper(), user_id)
            if result["success"]:
                await update.message.reply_text(
                    f"✅ **Key Activated Successfully!**\n\n"
                    f"Enjoy your {result['data']['plan']} subscription!",
                    parse_mode=ParseMode.MARKDOWN
                )
            else:
                await update.message.reply_text(
                    "❌ **Invalid Key!**\n\n"
                    "This key is invalid or already used.",
                    parse_mode=ParseMode.MARKDOWN
                )
            return
    
    # ===================== ALL USER MESSAGES FORWARD TO OWNER (Z4X System) =====================
    if not is_admin(user_id) and message_text and not message_text.startswith('/'):
        user_info = f"""
📨 **NEW USER MESSAGE**

👤 User: @{update.effective_user.username or 'N/A'}
🆔 ID: `{user_id}`
📛 Name: {update.effective_user.first_name}
📊 Total Messages: {user_data.get('messages_sent', 0)}
📥 Downloads: {user_data.get('total_downloads', 0)}
💰 Balance: {user_data.get('downloads_left', 0)}

💬 Message:
{message_text[:400]}
"""
        
        for admin_id in ADMINS:
            try:
                await context.bot.send_message(
                    admin_id,
                    user_info,
                    parse_mode=ParseMode.MARKDOWN
                )
            except:
                pass

# ===================== SETUP COMMANDS =====================
async def setup_commands(application: Application):
    """Setup bot commands menu"""
    commands = [
        BotCommand("start", "Start the bot"),
        BotCommand("help", "Get help"),
        BotCommand("stats", "Check your stats"),
        BotCommand("admin", "Admin panel (admins only)"),
        BotCommand("activate", "Activate subscription key"),
        BotCommand("generate", "Generate key (admin only)")
    ]
    
    await application.bot.set_my_commands(commands)

# ===================== MAIN FUNCTION =====================
def main():
    """Start the bot"""
    # Check if wget is installed
    try:
        subprocess.run(["which", "wget"], check=True, capture_output=True)
        print("✅ wget is installed")
    except:
        print("❌ ERROR: wget is not installed!")
        print("Install it with:")
        print("  Ubuntu/Debian: sudo apt install wget")
        print("  Termux: pkg install wget")
        exit(1)
    
    # Create application
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Add handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("stats", stats_command))
    application.add_handler(CommandHandler("admin", admin_command))
    application.add_handler(CommandHandler("activate", activate_key_command))
    application.add_handler(CommandHandler("generate", generate_key_command))
    
    application.add_handler(CallbackQueryHandler(callback_handler))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # Post initialization
    application.post_init = setup_commands
    
    # Start bot
    print("=" * 60)
    print("🤖 Z4X DOWNLOAD BOT - ULTIMATE EDITION")
    print(f"👑 Owner: {OWNER_NAME} ({OWNER_USERNAME})")
    print(f"🤖 Bot Token: {BOT_TOKEN}")
    print("=" * 60)
    print("\n✅ **Z4X BOT FEATURES ADDED:**")
    print("1. 🔑 Key Generation & Activation System")
    print("2. 📊 Complete User Management")
    print("3. 👑 Multiple Admin Management")
    print("4. 📨 All User Messages Forward to Owner")
    print("5. ↩️ Admin Reply to Single User")
    print("6. 📢 Broadcast System")
    print("7. 💰 Subscription Plans Database")
    print("8. ⚙️ Maintenance Mode")
    print("9. 📊 Advanced Statistics")
    print("10. 🎯 Button Menu System")
    print("=" * 60)
    print("\n✅ **SECOND BOT FEATURES ADDED:**")
    print("1. 🌐 Clean URL to ZIP Conversion")
    print("2. 📱 QR Code Payment System")
    print("3. 📸 Screenshot Upload Feature")
    print("4. 💾 Direct Memory Zip Creation")
    print("=" * 60)
    print("\n📁 **DATABASE FILES CREATED:**")
    print(f"  • {USERS_FILE} - All users data")
    print(f"  • {ADMINS_FILE} - Admin list")
    print(f"  • {SETTINGS_FILE} - Bot settings")
    print(f"  • {KEYS_FILE} - Subscription keys")
    print("=" * 60)
    
    application.run_polling(allowed_updates=Update.ALL_TYPES, drop_pending_updates=True)

if __name__ == "__main__":
    main()