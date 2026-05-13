from flask import Flask, render_template, jsonify, request, redirect, url_for, flash, session
import sqlite3
import json
import os

app = Flask(__name__)
app.secret_key = 'laptopku_secret_2024'
DB_PATH = 'laptopku.db'


# ── DB HELPERS ──────────────────────────────────────────────────────────────

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create tables and seed data from laptops.json if DB doesn't exist."""
    if os.path.exists(DB_PATH):
        return

    conn = get_db()
    c = conn.cursor()

    c.execute('''
        CREATE TABLE IF NOT EXISTS laptops (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            nama        TEXT    NOT NULL,
            merek       TEXT    NOT NULL,
            harga       INTEGER NOT NULL,
            kategori    TEXT    NOT NULL,
            deskripsi   TEXT,
            gambar_url  TEXT,
            rating      REAL    DEFAULT 0,
            link_pembelian TEXT,
            prosesor    TEXT,
            ram         TEXT,
            storage     TEXT,
            gpu         TEXT,
            sistem_operasi TEXT,
            tahun_rilis INTEGER
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT    UNIQUE NOT NULL,
            password TEXT    NOT NULL
        )
    ''')

    # Seed from laptops.json if available
    json_path = 'laptops.json'
    if os.path.exists(json_path):
        with open(json_path, encoding='utf-8') as f:
            laptops = json.load(f)
        for l in laptops:
            spec = l.get('spesifikasi', {})
            c.execute('''
                INSERT INTO laptops
                (nama, merek, harga, kategori, deskripsi, gambar_url, rating,
                 link_pembelian, prosesor, ram, storage, gpu, sistem_operasi, tahun_rilis)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)
            ''', (
                l.get('nama'), l.get('merek'), l.get('harga'), l.get('kategori'),
                l.get('deskripsi'), l.get('gambar_url'), l.get('rating', 0),
                l.get('link_pembelian'),
                spec.get('prosesor'), spec.get('ram'), spec.get('storage'),
                spec.get('gpu'), spec.get('sistem_operasi'), spec.get('tahun_rilis')
            ))

    conn.commit()
    conn.close()


# ── ROUTES ───────────────────────────────────────────────────────────────────

@app.route('/')
@app.route('/index')
def index():
    return render_template('index.html')


@app.route('/rekomendasi')
def rekomendasi():
    return render_template('rekomendasi.html')


@app.route('/detail/<int:laptop_id>')
def detail(laptop_id):
    conn = get_db()
    laptop = conn.execute('SELECT * FROM laptops WHERE id = ?', (laptop_id,)).fetchone()
    conn.close()
    if not laptop:
        return "Laptop tidak ditemukan.", 404
    return render_template('detail.html', laptop=dict(laptop))


@app.route('/favorites')
def favorites():
    return render_template('favorites.html')


@app.route('/tentang')
def tentang():
    return render_template('tentang.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        conn = get_db()
        user = conn.execute(
            'SELECT * FROM users WHERE username=? AND password=?', (username, password)
        ).fetchone()
        conn.close()
        if user:
            session['user'] = username
            flash('Selamat datang kembali, ' + username + '!', 'success')
            return redirect(url_for('index'))
        flash('Username atau password salah.', 'error')
    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        if not username or not password:
            flash('Username dan password wajib diisi.', 'error')
            return render_template('register.html')
        conn = get_db()
        try:
            conn.execute('INSERT INTO users (username, password) VALUES (?,?)', (username, password))
            conn.commit()
            flash('Akun berhasil dibuat! Silakan login.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Username sudah dipakai, coba yang lain.', 'error')
        finally:
            conn.close()
    return render_template('register.html')


@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('index'))


# ── API ───────────────────────────────────────────────────────────────────────

@app.route('/api/laptops')
def api_laptops():
    harga    = request.args.get('harga', '')
    kategori = request.args.get('kategori', '')
    merek    = request.args.get('merek', '')
    search   = request.args.get('q', '')

    query  = 'SELECT * FROM laptops WHERE 1=1'
    params = []

    if harga == '1-5':
        query += ' AND harga BETWEEN 1000000 AND 5000000'
    elif harga == '5-10':
        query += ' AND harga BETWEEN 5000001 AND 10000000'
    elif harga == '10-15':
        query += ' AND harga BETWEEN 10000001 AND 15000000'
    elif harga == '15plus':
        query += ' AND harga > 15000000'

    if kategori:
        query += ' AND LOWER(kategori) LIKE ?'
        params.append(f'%{kategori.lower()}%')

    if merek:
        query += ' AND LOWER(merek) LIKE ?'
        params.append(f'%{merek.lower()}%')

    if search:
        query += ' AND (LOWER(nama) LIKE ? OR LOWER(merek) LIKE ? OR LOWER(kategori) LIKE ?)'
        params.extend([f'%{search.lower()}%'] * 3)

    conn   = get_db()
    rows   = conn.execute(query, params).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@app.route('/api/laptops/<int:laptop_id>')
def api_laptop_detail(laptop_id):
    conn   = get_db()
    laptop = conn.execute('SELECT * FROM laptops WHERE id = ?', (laptop_id,)).fetchone()
    conn.close()
    if not laptop:
        return jsonify({'error': 'Laptop tidak ditemukan'}), 404
    return jsonify(dict(laptop))


if __name__ == '__main__':
    init_db()
    app.run(debug=True)
