-- KPI bulanan dan perbandingan dengan bulan kalender sebelumnya.
WITH bulanan AS (
    SELECT
        substr(tanggal, 1, 7) AS bulan,
        COUNT(*) AS transaksi,
        SUM(jumlah) AS unit_terjual,
        SUM(jumlah * harga_satuan) AS omzet_rp
    FROM transaksi
    GROUP BY substr(tanggal, 1, 7)
)
SELECT
    sekarang.bulan,
    sekarang.transaksi,
    sekarang.unit_terjual,
    sekarang.omzet_rp,
    ROUND(1.0 * sekarang.omzet_rp / sekarang.transaksi, 2) AS rata_rata_transaksi_rp,
    ROUND(100.0 * (sekarang.omzet_rp - lalu.omzet_rp) / lalu.omzet_rp, 2) AS pertumbuhan_omzet_pct
FROM bulanan AS sekarang
LEFT JOIN bulanan AS lalu
    ON lalu.bulan = strftime('%Y-%m', sekarang.bulan || '-01', '-1 month')
ORDER BY sekarang.bulan;
