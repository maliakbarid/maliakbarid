# Halo, saya @maliakbarid

**Analisis Data · Data Science · Pemrograman · Pengembangan AI**

Portofolio ini berisi empat proyek demo tentang satu toko ritel fiktif. Proyeknya mengikuti alur dari validasi transaksi hingga pengukuran penjualan, prediksi permintaan, dan pencarian jawaban untuk pelanggan.

## Proyek portofolio

| Bidang | Proyek | Yang bisa dicoba |
| --- | --- | --- |
| Analisis Data | [KPI penjualan bulanan](retail_lab/laporan_penjualan.sql) | Hitung transaksi, unit, omzet, nilai rata-rata transaksi, dan perubahan omzet bulanan dengan SQL. |
| Data Science | [Prediksi penjualan harian](retail_lab/prediksi.py) | Evaluasi model berbasis hari dalam pekan terhadap baseline dengan MAE, lalu proyeksikan penjualan tujuh hari. |
| Pemrograman | [Impor CSV ke SQLite](retail_lab/etl.py) | Jalankan CLI Python yang memvalidasi format, mendeteksi ID duplikat, dan menyimpan transaksi dalam satu operasi database. |
| Pengembangan AI | [Asisten FAQ berbahasa Indonesia](retail_lab/faq.py) | Gunakan TF-IDF dan kemiripan kosinus untuk menemukan jawaban dari basis pengetahuan, lengkap dengan sumbernya. |

## Hasil dari data demo

| Bulan | Transaksi | Unit terjual | Omzet | Perubahan omzet |
| --- | ---: | ---: | ---: | ---: |
| Januari 2025 | 91 | 144 | Rp16.218.000 | — |
| Februari 2025 | 81 | 152 | Rp18.008.000 | +11,04% |
| Maret 2025 | 94 | 155 | Rp17.507.000 | −2,78% |

Februari menghasilkan omzet tertinggi dengan 81 transaksi dan nilai rata-rata transaksi Rp222.320,99. Pada uji prediksi 4–31 Maret, MAE model hari dalam pekan adalah **1,25 unit** dan MAE baseline rata-rata harian adalah **1,58 unit**.

## Menjalankan proyek

Gunakan Python **3.10 atau lebih baru**. Keempat demo memakai pustaka standar Python dan SQLite bawaan. Jalankan perintah dari folder yang berisi README ini.

```bash
python -m retail_lab.etl
python -m retail_lab.analisis --output build/kpi.csv
python -m retail_lab.prediksi
python -m retail_lab.faq "Berapa lama batas pengembalian barang?"
```

Impor menyimpan transaksi ke `build/retail.sqlite` dan mengganti isi tabel `transaksi` pada setiap impor yang berhasil. Laporan SQL tersimpan di `build/kpi.csv`. Prediksi tampil di terminal dan contoh pertanyaan FAQ mengembalikan kebijakan retur serta sumber `FAQ-02`.

## Data dan metode

- [Transaksi sintetis](data/transaksi.csv) mencakup 266 pesanan pada Januari–Maret 2025. Setiap baris berisi ID, tanggal, kanal, kategori, jumlah unit, dan harga satuan dalam rupiah. Omzet dihitung dari jumlah unit dikali harga satuan.
- Uji prediksi menggunakan 62 hari pertama untuk pelatihan dan 28 hari terakhir untuk evaluasi. Model dilatih ulang menggunakan seluruh data untuk proyeksi berikutnya. Untuk CSV lain, hari kosong di antara tanggal pertama dan terakhir dihitung sebagai nol unit terjual.
- [Basis pengetahuan FAQ](data/faq.json) memuat lima kebijakan toko fiktif. Asisten meminta pengguna memperjelas topik saat skor kecocokan rendah atau dua topik memiliki skor yang berdekatan.
