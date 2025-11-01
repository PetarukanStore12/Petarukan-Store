
import asyncio
import logging
import os
from datetime import datetime

import aiosqlite
from aiogram import Bot, Dispatcher, Router, F
from aiogram.types import (
    Message, CallbackQuery,
    ReplyKeyboardMarkup, KeyboardButton,
    InlineKeyboardMarkup, InlineKeyboardButton
)
from aiogram.filters import Command

BOT_TOKEN = os.getenv("BOT_TOKEN")

router = Router()

DB_PATH = os.getenv("DB_PATH", "bot.db")

WELCOME_BANNER = "✨ Cendrawasih Store ✨"
MOTD = (
    "Waktu adalah aset paling berharga.\n"
    "Transaksi cepat di sini membantumu menghemat lebih banyak waktu."
)

MAIN_MENU_BUTTONS = [
    "📦 Paket Manual (Circle & Akrab Murah)",
    "🔎 Cek Kuota Sidompul",
    "🌐 Beli Akun VPN",
    "💰 Top Up Saldo",
    "🤖 Top Up Otomatis (QRIS)",
    "✍️ Kritik & Saran",
    "📢 Gabung Channel Info",
    "💬 Hubungi Admin",
]

async def ensure_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                tg_id INTEGER PRIMARY KEY,
                name TEXT,
                balance INTEGER DEFAULT 0,
                created_at TEXT
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tg_id INTEGER,
                type TEXT, -- 'topup' | 'order'
                amount INTEGER,
                status TEXT, -- 'pending'|'success'|'failed'
                note TEXT,
                created_at TEXT
            )
        """)
        await db.commit()

async def get_or_create_user(tg_id: int, name: str):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT tg_id, name, balance FROM users WHERE tg_id = ?", (tg_id,))
        row = await cur.fetchone()
        if row:
            return {"tg_id": row[0], "name": row[1], "balance": row[2]}
        await db.execute(
            "INSERT INTO users (tg_id, name, created_at) VALUES (?, ?, ?)",
            (tg_id, name, datetime.utcnow().isoformat())
        )
        await db.commit()
        return {"tg_id": tg_id, "name": name, "balance": 0}

def main_menu_kb() -> ReplyKeyboardMarkup:
    # Build a tall menu like in the screenshot (buttons stacked)
    rows = [[KeyboardButton(text=label)] for label in MAIN_MENU_BUTTONS]
    return ReplyKeyboardMarkup(
        keyboard=rows, resize_keyboard=True, input_field_placeholder="Pilih menu…"
    )

def akrab_menu_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="👥 Paket Akrab V1 (Otomatis)", callback_data="akrab_v1")],
        [InlineKeyboardButton(text="♻️ Akrab Bekasann V1", callback_data="akrab_bekas_v1")]
    ])

@router.message(Command("start"))
async def cmd_start(msg: Message):
    user = await get_or_create_user(msg.from_user.id, msg.from_user.full_name)
    text = (
        f"{WELCOME_BANNER}\n\n"
        f"Halo {msg.from_user.first_name}, selamat datang!\n"
        f"📅 {datetime.now().strftime('%A, %d %B %Y')}\n\n"
        "• Status Akun Anda •\n"
        f"🪪 ID: {user['tg_id']}\n"
        f"💰 Saldo: Rp {user['balance']}\n"
        "💡 Saldo kamu kosong nih, yuk top up dulu agar bisa full cuan juragan!\n\n"
        f"✨ Pesan Hari Ini:\n{MOTD}\n\n"
        "🚀 Silakan pilih menu di bawah ini untuk memulai bertransaksi.\n"
        "Tim Admin & CS kami siap melayani dengan sepenuh hati!"
    )
    await msg.answer(text, reply_markup=main_menu_kb())

@router.message(F.text == "📦 Paket Manual (Circle & Akrab Murah)")
async def paket_manual(msg: Message):
    await msg.answer("Silakan pilih paket:", reply_markup=akrab_menu_kb())

@router.callback_query(F.data == "akrab_v1")
async def akrab_v1(cb: CallbackQuery):
    await cb.message.edit_text(
        "👥 Paket Akrab V1 (Otomatis)\n\n"
        "Contoh alur: pilih paket → bayar → sistem proses otomatis.\n"
        "Fitur ini belum dihubungkan ke payment gateway pada starter kit ini."
    )
    await cb.answer()

@router.callback_query(F.data == "akrab_bekas_v1")
async def akrab_bekas_v1(cb: CallbackQuery):
    await cb.message.edit_text("♻️ Akrab Bekasann V1 — coming soon.")
    await cb.answer()

@router.message(F.text == "💰 Top Up Saldo")
async def topup_manual(msg: Message):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Buat Kode Top Up (Dummy)", callback_data="make_topup")],
        [InlineKeyboardButton(text="Cek Riwayat Top Up", callback_data="topup_history")]
    ])
    await msg.answer("Pilih opsi top up:", reply_markup=kb)

@router.callback_query(F.data == "make_topup")
async def make_topup(cb: CallbackQuery):
    # Dummy: create pending transaction
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO transactions (tg_id, type, amount, status, note, created_at) VALUES (?, 'topup', ?, 'pending', ?, ?)",
            (cb.from_user.id, 10000, "QRIS DUMMY", datetime.utcnow().isoformat())
        )
        await db.commit()
    await cb.message.answer(
        "✅ Kode top up dibuat (dummy Rp 10.000).\n"
        "Biasanya di sini kamu akan mendapatkan QRIS / VA dari gateway pembayaran.\n"
        "Pada starter ini belum terhubung ke gateway—silakan integrasikan sendiri."
    )
    await cb.answer()

@router.callback_query(F.data == "topup_history")
async def topup_history(cb: CallbackQuery):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            "SELECT id, amount, status, created_at FROM transactions WHERE tg_id = ? AND type='topup' ORDER BY id DESC LIMIT 10",
            (cb.from_user.id,)
        )
        rows = await cur.fetchall()
    if not rows:
        await cb.message.answer("Belum ada riwayat top up.")
    else:
        lines = ["🧾 Riwayat Top Up (10 terakhir):"]
        for rid, amount, status, ts in rows:
            lines.append(f"#{rid} • Rp {amount:,} • {status} • {ts}")
        await cb.message.answer("\n".join(lines))
    await cb.answer()

@router.message(F.text == "🤖 Top Up Otomatis (QRIS)")
async def topup_qris(msg: Message):
    await msg.answer(
        "Top Up Otomatis (QRIS)\n\n"
        "Integrasikan ke Tripay/Xendit/Midtrans untuk membuat QRIS dinamis.\n"
        "Lalu terima notifikasi pembayaran via webhook dan update saldo user."
    )

@router.message(F.text == "🔎 Cek Kuota Sidompul")
async def cek_kuota(msg: Message):
    await msg.answer("Masukkan nomor yang ingin dicek (fitur dummy).")

@router.message(F.text == "🌐 Beli Akun VPN")
async def beli_vpn(msg: Message):
    await msg.answer("Daftar produk VPN belum diisi (dummy).")

@router.message(F.text == "✍️ Kritik & Saran")
async def kritik(msg: Message):
    await msg.answer("Ketik kritik/saranmu, nanti admin akan membacanya.")

@router.message(F.text == "📢 Gabung Channel Info")
async def channel(msg: Message):
    await msg.answer("Link channel info: t.me/your_channel (ganti sendiri).")

@router.message(F.text == "💬 Hubungi Admin")
async def admin(msg: Message):
    await msg.answer("Kontak admin: @username_admin (ganti sendiri).")

@router.message(Command("profil"))
async def cmd_profil(msg: Message):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT name, balance FROM users WHERE tg_id = ?", (msg.from_user.id,))
        row = await cur.fetchone()
    if not row:
        await msg.answer("Data profil tidak ditemukan. Ketik /start dahulu.")
        return
    name, balance = row
    await msg.answer(f"👤 Nama: {name}\n🪪 ID: {msg.from_user.id}\n💰 Saldo: Rp {balance}")

async def main():
    logging.basicConfig(level=logging.INFO)
    await ensure_db()

    if not BOT_TOKEN:
        raise RuntimeError("Set BOT_TOKEN environment variable first.")

    bot = Bot(BOT_TOKEN, parse_mode="HTML")
    dp = Dispatcher()
    dp.include_router(router)

    print("Bot is running. Press Ctrl+C to stop.")
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        print("Bot stopped.")
