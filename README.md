
# Cendrawasih-Style Store Bot (Starter Kit)

Starter minimal untuk membuat bot Telegram model "toko" seperti pada screenshot — menu tombol besar, saldo, top up dummy, dan kerangka transaksi.

## Fitur di Starter
- `/start` dengan banner, status akun, saldo
- Menu utama dengan tombol: Paket Manual, Cek Kuota, Beli VPN, Top Up Saldo, Top Up Otomatis (QRIS), dst.
- DB SQLite via `aiosqlite`
- Buat transaksi top up **dummy** dan riwayat top up
- Command `/profil` untuk lihat data user
- Struktur siap dikembangkan (produk, pesanan, payment gateway)

> Catatan: Belum terintegrasi gateway pembayaran. Anda tinggal menambahkan Tripay/Xendit/Midtrans (QRIS/VA) dan webhook untuk auto-saldo.

## Setup Cepat
1. Buat bot di BotFather → dapatkan **BOT_TOKEN**.
2. Clone folder ini, lalu buat virtualenv & install:
   ```bash
   pip install -r requirements.txt
   ```
3. Salin `.env.sample` menjadi `.env` dan isi BOT_TOKEN.
4. Jalankan:
   ```bash
   python main.py
   ```

## Integrasi Pembayaran (Garis Besar)
- **Tripay**: Buat transaksi (endpoint `/transaction/create`), pilih channel `QRIS`. Simpan `reference` & `amount` di `transactions` (status `pending`).
- Set **webhook** Tripay ke endpoint Anda (misal FastAPI/Express). Saat status `PAID`, update `transactions.status='success'` dan tambah saldo user.
- Lakukan hal serupa untuk **Xendit** atau **Midtrans**.
- Untuk starter ini (polling), webhook bisa dijalankan pada service terpisah; produksi disarankan pakai webhook + HTTPS.

## Skema Data (minimum)
- `users(tg_id, name, balance, created_at)`
- `transactions(id, tg_id, type, amount, status, note, created_at)`
- (opsional) `products`, `orders` (lihat `schema.sql`)

## Ide Lanjutan
- Admin panel (web) untuk kelola produk & harga
- Pre-order & auto-issue akun (VPN/akun game) via API supplier
- Cek kuota/nomor via API aggregator
- Rate limit, anti-spam, dan logging
- Pindah DB ke PostgreSQL + Redis cache
- Deploy: Railway / Render / VPS + Caddy/Nginx + systemd

## Keamanan
- Validasi event webhook (signature HMAC)
- Jangan proses nominal di client; periksa di server
- Catat audit trail

Selamat membangun 🚀
