# Bimbelku Onesender Demo

Contoh implementasi sederhana untuk bimbel multi-cabang yang mencatat presensi, membuat tagihan, dan mengirim notifikasi WhatsApp via [Onesender](https://onesender.net/docs/onesender/api/).

## Menjalankan secara lokal
1. Pastikan Python 3.11+ tersedia.
2. Instal dependensi:
   ```bash
   pip install -r requirements.txt
   ```
3. Atur environment variable Onesender:
   - `ONESENDER_TOKEN`: token API Anda.
   - `ONESENDER_DEVICE_ID`: device ID dari dashboard Onesender.
   - Opsional: `ONESENDER_API_URL` bila endpoint berbeda, `BIMBELKU_DATA_DIR` untuk lokasi penyimpanan file JSON.

## Contoh penggunaan CLI
Script `app/demo.py` menyediakan tiga sub-perintah:

### 1. Presensi & notifikasi
```bash
python -m app.demo attendance \
  std-001 "Budi" \
  "62812xxxx" \
  "Cabang A" "Matematika" \
  "Hadir" \
  2024-05-18T14:00
```

### 2. Tagihan & notifikasi
```bash
python -m app.demo invoice \
  inv-2024-05-001 std-001 "Budi" "62812xxxx" "Cabang A" \
  350000 \
  2024-05-25T23:59 \
  https://contoh-pembayaran.com/pay/inv-2024-05-001
```

### 3. Menu utama seperti aplikasi mobile
```bash
python -m app.demo menu
```
Perintah ini menampilkan menu teks yang merepresentasikan tile pada screenshot: Cek Data Saya, Pendaftaran, Latihan, Video, Bimbel Video, dan BIMBEL. Menu akan memandu input sederhana seperti registrasi siswa atau pengecekan presensi/tagihan dari data JSON.

Perintah di atas akan:
- Menyimpan data ke direktori `.data/` dalam format JSON (presensi, invoice, dan log notifikasi).
- Mengirim pesan WhatsApp melalui endpoint `/message` Onesender dengan payload `device_id`, `phone`, dan `message`.

## Alur yang dicontohkan
- **Presensi**: record presensi → kirim pesan ke wali/orang tua → log respons API.
- **Tagihan**: buat invoice → kirim pengingat jatuh tempo via WhatsApp → log respons API.

Anda bisa memperluas demo ini menjadi backend REST/GraphQL atau worker queue sesuai kebutuhan produksi.
