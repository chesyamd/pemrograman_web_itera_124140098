# ProductsAPI — Pertemuan 7

REST API sederhana dibangun dengan **Pyramid + SQLAlchemy + Alembic + Marshmallow**
yang mengelola dua model berelasi: **Category** (satu) dan **Product** (banyak).

| | |
|---|---|
| **Nama** | Chesya Margaretha Deto |
| **NIM** | 124140098 |
| **Mata Kuliah** | Pemrograman Web (Praktikum) |
| **Pertemuan** | 7 |
| **Domain** | Category – Product (relasi one-to-many) |

---

## 1. Deskripsi Relasi

Satu **Category** memiliki banyak **Product**. Setiap **Product** dimiliki tepat
satu **Category**.

```
Category (1) ──────< (N) Product
   id                    id
   name (unik)           name
   description           description
                         price
                         sku (unik)
                         is_active
                         category_id  → FK ke categories.id
```

Diterapkan di SQLAlchemy (`models/category.py`, `models/product.py`):

- `Product.category_id` → `ForeignKey('categories.id', ondelete='CASCADE')`
- `Product.category` → `relationship('Category', back_populates='products')`
- `Category.products` → `relationship('Product', back_populates='category', cascade='all, delete-orphan', passive_deletes=True)`

Relasi ditegakkan di tiga lapis:

1. **Database** — foreign key dengan `ON DELETE CASCADE`.
2. **ORM** — `back_populates` dua arah (`product.category` dan `category.products`).
3. **API** — `category_id` wajib ada; jika kategori tidak ditemukan, `POST` mengembalikan `400`.

---

## 2. Endpoint

Base URL: `http://localhost:6543`

### Produk

| Method | Path | Keterangan | Status sukses |
|---|---|---|---|
| GET | `/api/v1/products` | Daftar semua produk aktif | 200 |
| POST | `/api/v1/products` | Buat produk baru | 201 |
| GET | `/api/v1/products/{id}` | Detail satu produk | 200 |
| PUT | `/api/v1/products/{id}` | Ubah produk (parsial) | 200 |
| DELETE | `/api/v1/products/{id}` | Nonaktifkan produk (soft delete) | 204 |

### Kategori

| Method | Path | Keterangan | Status sukses |
|---|---|---|---|
| GET | `/api/v1/categories` | Daftar semua kategori | 200 |
| POST | `/api/v1/categories` | Buat kategori baru | 201 |
| GET | `/api/v1/categories/{id}` | Detail satu kategori | 200 |
| PUT | `/api/v1/categories/{id}` | Ubah kategori | 200 |
| DELETE | `/api/v1/categories/{id}` | Hapus kategori (hard delete) | 204 |
| GET | `/api/v1/categories/{id}/products` | Semua produk dalam kategori | 200 |

### Status error yang dipakai

| Status | Kapan |
|---|---|
| 400 | Validasi gagal (Marshmallow) / SKU duplikat / `category_id` tidak ada |
| 404 | Resource tidak ditemukan, atau `id` bukan angka (`{id:\d+}`) |
| 409 | Nama kategori duplikat |

Contoh payload `POST /api/v1/products`:

```json
{
  "name": "Keyboard Mekanik",
  "description": "Keyboard gaming",
  "price": 75.5,
  "sku": "KB5001",
  "category_id": 2,
  "is_active": true
}
```

Contoh respons `GET /api/v1/products`:

```json
[
  {
    "id": 1,
    "name": "Laptop Premium",
    "description": "High performance laptop",
    "price": 1299.99,
    "sku": "LP1001",
    "is_active": true,
    "category": { "id": 1, "name": "Elektronik" },
    "created_at": "2026-11-30T14:27:10.974799",
    "updated_at": "2026-11-30T14:27:10.974800"
  }
]
```

Perhatikan `category_id` **tidak** muncul di respons (`load_only`), sedangkan objek
`category` **muncul** (`Nested`) — lihat `schemas/product.py`.

---

## 3. Keputusan Desain

Beberapa perilaku tidak ditentukan modul, sehingga dipilih secara sadar dan
didokumentasikan di sini.

### a. Hapus kategori = CASCADE (hard delete)

`DELETE /api/v1/categories/{id}` menghapus kategori **dan semua produknya**
dari database. Diterapkan lewat `ondelete='CASCADE'` di foreign key.

### b. Hapus produk = soft delete

`DELETE /api/v1/products/{id}` **tidak** menghapus baris. Hanya mengubah
`is_active = false`. Produk tetap ada di database tetapi hilang dari daftar
dan detail (404).

### c. PUT mengabaikan field asing (`unknown = EXCLUDE`)

`CategoryUpdateSchema` dan `ProductUpdateSchema` memakai `unknown = marshmallow.EXCLUDE`.
Artinya field yang tidak dikenal (misalnya `sku` saat mengubah produk) **dibuang
diam-diam**, bukan ditolak. Ini mencegah klien mengubah field yang dilindungi.
Schema untuk **POST** tetap `RAISE` agar salah ketik field langsung terdeteksi.

### d. Nama kategori duplikat → 409 Conflict

Modul tidak menentukan status untuk kategori duplikat. Dipilih **409** karena
merupakan konflik dengan state server. Untuk **produk**, SKU duplikat tetap
**400** dengan pesan persis `Product with this SKU already exists`.

---

## 4. Struktur Folder

```
chesyamargarethadeto_124140098_pertemuan7/      ← root proyek (di sini development.ini)
├── development.ini                            ← konfigurasi PostgreSQL
├── production.ini
├── testing.ini                                ← konfigurasi SQLite untuk test
├── pyproject.toml
├── .env.example                               ← contoh variabel lingkungan
├── .gitignore
├── tests/
│   ├── conftest.py                            ← fixture pytest
│   ├── test_products.py                       ← test level model
│   └── test_api.py                            ← test level endpoint
└── chesyamargarethadeto_124140098_pertemuan7/ ← package Python
    ├── __init__.py
    ├── routes.py
    ├── alembic/
    │   └── versions/                          ← migrasi
    ├── models/                                ← Category, Product
    ├── schemas/                               ← validasi Marshmallow
    ├── services/                              ← logika bisnis (tanpa HTTP)
    ├── views/                                 ← endpoint (hanya HTTP)
    └── scripts/initialize_db.py               ← data seed
```

Pemisahan **services** (logika) dari **views** (HTTP) memungkinkan logika diuji
tanpa server. Service tidak mengimpor `request`, `HTTP*`, atau `view_config`.

---

## 5. Cara Menjalankan

### Prasyarat

- Python 3.10–3.12
- PostgreSQL berjalan di `localhost:5432`

### a. Virtual environment

```bash
python3.12 -m venv venv
source venv/bin/activate
pip install -e ".[testing]"
pip install "psycopg[binary]" "python-dotenv>=1.0.0" "marshmallow>=3.19.0,<4.0.0"
```

### b. Konfigurasi `.env`

Salin contoh lalu isi password PostgreSQL:

```bash
cp .env.example .env
```

Isi `.env`:

```
DB_USER=postgres
DB_PASSWORD=password_postgres_anda
DB_HOST=localhost
DB_PORT=5432
DB_NAME=products_api_db
```

> `.env` **tidak** di-commit ke Git (berisi kredensial). Hanya `.env.example`
> yang di-commit.

### c. Siapkan database

```bash
createdb -U postgres products_api_db
```

### d. Jalankan migrasi Alembic

```bash
alembic -c development.ini upgrade head
```

Perintah terkait:

```bash
alembic -c development.ini current                 # revisi aktif
alembic -c development.ini revision --autogenerate -m "pesan"
alembic -c development.ini downgrade -1            # mundur satu revisi
```

### e. Isi data awal

```bash
initialize_chesyamargarethadeto_124140098_pertemuan7_db development.ini
```

### f. Jalankan test

```bash
pytest -q
```

Hasil yang diharapkan:

```
15 passed
```

Test memakai **SQLite** (`testing.ini`, `testing.sqlite`) dan menjalankan
migrasi Alembic di awal sesi. Database PostgreSQL **tidak** tersentuh.

### g. Jalankan server

```bash
pserve development.ini
```

Akses: `http://localhost:6543`. Uji cepat:

```bash
curl http://localhost:6543/api/v1/products
```

---

## 6. Bukti Pengujian

Screenshot ada di [`docs/screenshots/`](docs/screenshots/).

| No | Screenshot | Membuktikan |
|---|---|---|
| 1 | `01_get_products.png` | GET daftar produk (200) + relasi `category` di respons |
| 2 | `02_post_product.png` | POST produk baru (201) |
| 3 | `03_post_category_not_found.png` | POST dengan `category_id` palsu (400) |
| 4 | `04_post_duplicate_sku.png` | POST SKU duplikat (400, pesan persis) |
| 5 | `05_get_detail_404.png` | GET detail (200) lalu 404 untuk id tidak ada |
| 6 | `06_put_sku_immutable.png` | PUT parsial; `sku` tidak berubah walau dikirim |
| 7 | `07_validation_price.png` | Validasi Marshmallow `price=0` (400) |
| 8 | `08_delete_soft_delete.png` | DELETE (204) + list kosong + detail 404 |
| 9 | `09_psql_is_active_false.png` | `psql` menunjukkan baris masih ada, `is_active = f` |
| 10 | `10_category_crud.png` | CRUD kategori + `GET /categories/{id}/products` |
| 11 | `11_cors_preflight.png` | OPTIONS preflight (200) + header CORS |
| 12 | `12_pytest_passed.png` | `pytest` → 15 passed |

### Hasil test otomatis

```
tests/test_products.py::test_product_model PASSED
tests/test_products.py::test_category_product_relationship PASSED
tests/test_api.py — 13 test endpoint PASSED
----------------------------------------------------
15 passed
```

---

## 7. Catatan Teknis

### `pyramid_tm` dan transaksi per-request

Aplikasi memakai `pyramid_tm`: setiap request adalah satu transaksi. View
tidak memanggil `commit()` — commit dilakukan otomatis di akhir request yang
sukses, rollback jika ada exception.

### Sesi injeksi untuk test

`tests/conftest.py` menyuntikkan sesi lewat `environ['app.dbsession']`.
`models/__init__.py` memeriksa nilai itu lebih dulu agar `request.dbsession`
memakai sesi yang **sama** dengan fixture `dbsession`. Tanpa ini, data yang
disiapkan test tidak terlihat oleh view (dua sesi berbeda). Di server, nilai
itu tidak ada sehingga perilaku tetap normal.

### Guard lingkungan test

`testing.ini` memakai SQLite. `__init__.py` dan `alembic/env.py` memiliki
penjaga agar konfigurasi test tidak pernah menimpa database PostgreSQL —
mencegah `alembic_version` produksi terhapus saat `pytest` berjalan.

---

## 8. Referensi

- Modul Praktikum Pertemuan 7 — <https://praktikum-paw20262027.vercel.app/pertemuan/7>
- Pyramid — <https://docs.pylonsproject.org/projects/pyramid/en/latest/>
- SQLAlchemy 2.x — <https://docs.sqlalchemy.org/en/20/>
- Alembic — <https://alembic.sqlalchemy.org/>
- Marshmallow — <https://marshmallow.readthedocs.io/>
- `pyramid_tm` — <https://docs.pylonsproject.org/projects/pyramid-tm/en/latest/>
- PostgreSQL — <https://www.postgresql.org/docs/>
