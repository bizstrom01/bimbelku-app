# Bimbelku Onesender Demo

Contoh implementasi sederhana untuk bimbel multi-cabang yang mencatat presensi, membuat tagihan, dan mengirim notifikasi WhatsApp via [Onesender](https://documenter.getpostman.com/view/11282121/Uyr8md8U).

> **Apa yang baru:** alur dibuat lebih modern tanpa isian berulang. Data roster/tagihan dummy otomatis tersedia, guru cukup ceklis siswa dari daftar yang sudah ada, dan admin hanya memilih invoice yang belum lunas. Di backend, penyimpanan JSON kini memakai helper `JsonStore/DictStore` agar tidak ada kode pengulangan load/save per layanan.

## Menjalankan secara lokal
1. Pastikan Python 3.11+ tersedia.
2. Instal dependensi:
   ```bash
   pip install -r requirements.txt
   ```
3. Atur environment variable Onesender:
   - `ONESENDER_TOKEN`: token API Anda.
   - `ONESENDER_DEVICE_ID`: device ID dari dashboard Onesender. Ini adalah identitas perangkat/nomor WhatsApp yang sudah terdaftar di Onesender; salin nilai **Device ID** dari menu **Devices** di dashboard atau dari kolom `device_id` ketika membuat/menguji pesan di Onesender API playground. **Device ID bukan nomor tujuan pesan.**
   - **Jika dashboard hanya menampilkan "Phone number" tanpa Device ID**, isi `ONESENDER_PHONE_NUMBER` (atau `ONESENDER_SENDER_PHONE`) dengan nomor pengirim yang tercatat, mis. `6282324523918`. Aplikasi akan otomatis menggunakan nilai ini sebagai `device_id` di payload Onesender.
   - Opsional: `ONESENDER_API_URL` bila endpoint berbeda, `BIMBELKU_DATA_DIR` untuk lokasi penyimpanan file JSON.
   - Endpoint default sudah disesuaikan ke contoh dashboard Onesender: `https://wa5720.oneapi.my.id/api/v1` dan rute pengiriman memakai `/messages`.

   > **Nomor HP/WA yang dipakai di form/CLI adalah nomor penerima (wali/orang tua siswa) dalam format internasional tanpa plus, misal `62812xxxx`. Jangan menggunakan Device ID pada kolom nomor penerima.**

   Contoh memakai data perangkat dari dashboard (sesuaikan dengan milik Anda):
   ```bash
   export ONESENDER_TOKEN="ubc82a4c5b2f4c3.."   # API Key
   # Jika dashboard menampilkan Device ID, gunakan baris di bawah; jika hanya ada Phone number, isi variabel PHONE_NUMBER dan hapus baris DEVICE_ID
   export ONESENDER_DEVICE_ID="752a934f05c3.."    # Device ID dari dashboard (opsional bila hanya ada Phone number)
   export ONESENDER_PHONE_NUMBER="6282324523918"  # Pengirim bila dashboard hanya menampilkan Phone number
   export ONESENDER_API_URL="https://wa5720.oneapi.my.id/api/v1"
   ```

### Backend web (FastAPI + Onesender)
Menjalankan server yang menyediakan REST API dan menyajikan frontend mobile-friendly di `/`:

```bash
uvicorn app.web_app:app --reload --host 0.0.0.0 --port 8000
```

> Jika muncul pesan `bash: uvicorn: command not found`, pastikan dependensi sudah diinstal dengan `python -m pip install -r requirements.txt` (atau `pip install -r requirements.txt` di dalam virtual environment). Anda juga bisa menjalankan server dengan `python -m uvicorn app.web_app:app --host 0.0.0.0 --port 8000` atau langsung `python -m app.web_app --host 0.0.0.0 --port 8000` setelah dependensi terpasang.

Endpoint utama:
- `POST /api/registrations` – pendaftaran siswa.
- `POST /api/attendance` – catat presensi & kirim WA ke wali.
- `POST /api/attendance/bulk` – presensi checklist berdasarkan siswa terdaftar.
- `POST /api/invoices` – buat tagihan & kirim WA jatuh tempo.
- `POST /api/invoices/remind` – kirim ulang pengingat WA untuk invoice tertentu.
- `GET /api/invoices/outstanding` – daftar invoice belum lunas.
- `GET /api/students` – daftar siswa terdaftar (untuk checklist guru/admin).
- `GET /api/summary` – ringkasan presensi, tagihan, registrasi, log notifikasi.
- `GET/POST /api/onesender-config` – baca/simpan konfigurasi Onesender (API URL, Device ID/nomor pengirim, API Key) secara manual oleh admin.
- `GET /` – frontend HTML responsif untuk input cepat.

### Frontend mobile-friendly
Halaman `static/index.html` meniru menu aplikasi mobile (Cek Data Saya, Pendaftaran, Presensi, Tagihan, Video/Latihan). Semua form memanggil API backend di `/api`. Bisa diakses via browser desktop/mobile ketika server FastAPI berjalan. Admin dapat menyesuaikan `Phone number/Device ID`, `API URL`, dan `API Key` Onesender langsung dari form **Konfigurasi Onesender** tanpa mengubah environment variable; nilai tersebut disimpan ke `.data/onesender_settings.json`. Guru tidak perlu mengetik manual: terdapat **Presensi Checklist** untuk memilih siswa terdaftar dan **Tagihan Nunggak** untuk memilih invoice belum lunas lalu mengirim pengingat WA.

Form terhubung ke API melalui helper JavaScript tunggal, sehingga alur pendaftaran, presensi, dan tagihan memakai pola yang sama tanpa logika duplikat. Ringkasan data dan konfigurasi Onesender bisa dimuat ulang dari tile di halaman utama.

Repo otomatis menyiapkan data dummy pertama kali (`.data/*.json`) agar langsung terisi roster siswa dan tagihan belum lunas:

- Siswa: `STD-001` (Alya Pratama, 6285359055584) dan `STD-002` (Rafi Ramadhan, 6282225420732).
- Tagihan belum lunas: `INV-001` dan `INV-002` atas dua siswa di atas.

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
- Mengirim pesan WhatsApp melalui endpoint `/messages` Onesender dengan payload `device_id`, `phone`, dan `message`.

## Alur yang dicontohkan
- **Presensi**: record presensi → kirim pesan ke wali/orang tua → log respons API.
- **Tagihan**: buat invoice → kirim pengingat jatuh tempo via WhatsApp → log respons API.

Anda bisa memperluas demo ini menjadi backend REST/GraphQL atau worker queue sesuai kebutuhan produksi.

## Menjalankan di GitHub
Ingin mencoba langsung di GitHub? Ada dua opsi praktis:

### 1) GitHub Codespaces (GUI)
- Klik **Code → Codespaces → Create codespace on main** di repositori.
- Setelah workspace aktif, jalankan:
  ```bash
  pip install -r requirements.txt
  export ONESENDER_TOKEN="<api_key>"
  # Pilih salah satu: Device ID dari dashboard, atau nomor pengirim jika hanya itu yang tersedia
  export ONESENDER_DEVICE_ID="<device_id>"       # gunakan bila tersedia
  export ONESENDER_PHONE_NUMBER="<phone_number>" # gunakan bila dashboard hanya menampilkan Phone number
  uvicorn app.web_app:app --host 0.0.0.0 --port 8000
  ```
- Buka port 8000 lewat tab **Ports** untuk mengakses frontend mobile-friendly di Codespaces browser.

### 2) GitHub Codespaces (CLI `gh`)
- Jika lebih nyaman via terminal lokal, jalankan:
  ```bash
  gh auth login
  gh codespace create -r <org>/<repo> -b main -d standardLinux
  gh codespace ssh -c <codespace-name>
  pip install -r requirements.txt
  export ONESENDER_TOKEN="<api_key>"
  # Pilih salah satu: Device ID dari dashboard, atau nomor pengirim jika hanya itu yang tersedia
  export ONESENDER_DEVICE_ID="<device_id>"       # gunakan bila tersedia
  export ONESENDER_PHONE_NUMBER="<phone_number>" # gunakan bila dashboard hanya menampilkan Phone number
  uvicorn app.web_app:app --host 0.0.0.0 --port 8000
  ```

### 3) GitHub Actions (CI)
- Workflow `CI` akan otomatis berjalan pada push/PR dan menjalankan `python -m compileall app` dengan Python 3.11.
- Untuk menguji pengiriman WA di lingkungan Actions, tambahkan secret repo:
  - `ONESENDER_TOKEN`
  - Salah satu: `ONESENDER_DEVICE_ID` **atau** `ONESENDER_PHONE_NUMBER`
  - Opsional `ONESENDER_API_URL` & `BIMBELKU_DATA_DIR`
- Anda bisa menyalin workflow ini dan menambah langkah e2e (mis. menjalankan `uvicorn` + tes integrasi) sesuai kebutuhan.

> Panduan lebih rinci tersedia di [`docs/GITHUB_GUIDE.md`](docs/GITHUB_GUIDE.md) termasuk tips verifikasi cepat dan pembersihan Codespace.
