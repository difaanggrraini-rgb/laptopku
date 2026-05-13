# 💻 Laptopku

Platform rekomendasi laptop berbasis Flask + SQLite.

## Struktur Project

```
laptopku/
├── app.py               # Backend Flask utama
├── laptops.json         # Data laptop (seed awal database)
├── requirements.txt     # Dependensi Python
├── Procfile             # Untuk deploy Railway/Render
├── .gitignore
├── static/
│   └── css/style.css    # Stylesheet utama
└── templates/           # Jinja2 HTML templates
    ├── base.html
    ├── index.html
    ├── rekomendasi.html
    ├── detail.html
    ├── favorites.html
    ├── login.html
    ├── register.html
    └── tentang.html
```

## Jalankan Lokal

```bash
# 1. Install dependensi
pip install -r requirements.txt

# 2. Jalankan server (DB otomatis dibuat dari laptops.json)
python app.py

# 3. Buka browser
http://localhost:5000
```

## Deploy ke Railway

1. Push project ke GitHub
2. Buka [railway.app](https://railway.app) → New Project → Deploy from GitHub
3. Pilih repo ini → Railway otomatis detect `Procfile`
4. Tunggu deploy selesai, Railway beri URL otomatis

> **Catatan**: File `laptopku.db` dibuat otomatis saat pertama kali dijalankan.  
> Untuk production, pertimbangkan pakai PostgreSQL agar data tidak hilang saat redeploy.

## Deploy ke Render

1. Push ke GitHub
2. Buka [render.com](https://render.com) → New → Web Service
3. Connect repo → Set:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
4. Deploy!

## Fitur

- 🔍 Filter laptop by harga, kategori, merek + search real-time
- ❤️ Simpan favorit (localStorage)
- 📋 Halaman detail dengan spesifikasi lengkap
- 👤 Login & register (SQLite)
- 📱 Responsive mobile-friendly
