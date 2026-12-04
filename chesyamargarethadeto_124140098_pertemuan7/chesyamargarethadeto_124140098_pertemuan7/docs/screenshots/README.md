# Screenshot pengujian Pertemuan 7

Bukti visual tiap ketentuan modul. Detail lengkap ada di `README.md` root.

| File | Membuktikan |
|---|---|
| `01_get_products.png` | GET daftar produk (200) + relasi `category` di respons |
| `04_post_duplicate_sku.png` | POST SKU duplikat (400, pesan persis) |
| `06_put_sku_immutable.png` | PUT parsial; `sku` tidak berubah walau dikirim `HACKED` |
| `09_psql_is_active_false.png` | `psql`: baris masih ada dengan `is_active = f` (soft delete) |
| `10_category_products.png` | GET produk per kategori (relasi one-to-many via HTTP) |
| `12_pytest_passed.png` | `pytest` → 15 passed |
