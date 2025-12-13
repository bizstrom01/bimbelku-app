# Panduan Menjalankan di GitHub

Dokumen ini merangkum cara tercepat menjalankan demo Bimbelku langsung di GitHub, baik dengan **Codespaces** maupun **GitHub Actions**. Rujukan API Onesender tersedia di [Postman Docs](https://documenter.getpostman.com/view/11282121/Uyr8md8U).

## 1) Codespaces (GUI)
1. Buka repositori di GitHub.
2. Klik **Code → Codespaces → Create codespace on main**.
3. Setelah workspace aktif, buka terminal bawaan dan jalankan:
   ```bash
   pip install -r requirements.txt
   export ONESENDER_TOKEN="<api_key>"
   # Pilih salah satu: Device ID (jika dashboard memilikinya) atau Phone number pengirim bila Device ID tidak tersedia
   export ONESENDER_DEVICE_ID="<device_id>"       # jika dashboard menampilkan Device ID
   export ONESENDER_PHONE_NUMBER="<phone_number>" # jika dashboard hanya menampilkan Phone number
   uvicorn app.web_app:app --host 0.0.0.0 --port 8000
   ```
4. Di tab **Ports**, publikasikan port 8000 lalu buka URL yang disediakan untuk memakai frontend mobile-friendly.
5. Untuk menguji dengan data gateway tertentu tanpa mengubah environment variable, buka tile **Konfigurasi Onesender** di
   halaman utama dan isi Phone number/Device ID, API URL, serta API Key; nilai ini akan tersimpan di `.data/onesender_settings.json`.

## 2) Codespaces (CLI `gh`)
Jika lebih suka terminal lokal:
1. Pastikan `gh` versi terbaru sudah login: `gh auth login`.
2. Buat Codespace: `gh codespace create -r <org>/<repo> -b main -d standardLinux`.
3. Masuk ke shell Codespace: `gh codespace ssh -c <codespace-name>`.
4. Jalankan perintah yang sama seperti langkah GUI untuk instalasi dependensi dan menjalankan server.

> Jika terminal Codespaces menampilkan `bash: uvicorn: command not found`, jalankan `python -m pip install -r requirements.txt` terlebih dahulu atau gunakan perintah `python -m uvicorn app.web_app:app --host 0.0.0.0 --port 8000` (atau `python -m app.web_app --host 0.0.0.0 --port 8000`) setelah dependensi terpasang.

> **Apa itu `ONESENDER_DEVICE_ID`?** Ini adalah identitas perangkat/nomor WhatsApp yang sudah Anda daftarkan di Onesender. Buka menu **Devices** pada dashboard Onesender dan salin kolom **Device ID**. Pada beberapa akun, dashboard hanya menampilkan kolom **Phone number** tanpa Device ID; dalam kasus ini, isi `ONESENDER_PHONE_NUMBER` (atau `ONESENDER_SENDER_PHONE`) dengan nomor pengirim, dan aplikasi akan memakainya sebagai `device_id`. **Device ID bukan nomor penerima pesan**—nomor penerima tetap nomor WhatsApp wali/orang tua dengan kode negara (contoh `62812xxxx`).

## 3) GitHub Actions (CI/CD)
Workflow CI sudah ada di `.github/workflows/ci.yml`.

- Berjalan otomatis pada `push`/`pull_request` dan menjalankan `python -m compileall app` dengan Python 3.11.
- Untuk menguji pengiriman WhatsApp di pipeline, tambahkan secret repo:
  - `ONESENDER_TOKEN`
  - Salah satu: `ONESENDER_DEVICE_ID` **atau** `ONESENDER_PHONE_NUMBER`
  - Opsional: `ONESENDER_API_URL`, `BIMBELKU_DATA_DIR`
- Anda dapat menyalin workflow ini dan menambah langkah integrasi (mis. menjalankan `uvicorn` dengan tes HTTP) sesuai kebutuhan.

## 4) Tips verifikasi cepat di Codespaces
- Cek versi Python: `python --version`
- Pastikan dependensi terpasang: `pip show fastapi uvicorn onesender-client` (akan menampilkan paket jika sudah terinstal).
- Uji kompilasi cepat (sama seperti CI):
  ```bash
  python -m compileall app
  ```
- Jika butuh data sample tanpa WhatsApp, jalankan CLI menu: `python -m app.demo menu` (data disimpan di `.data/`).

## 5) Membersihkan
- Hentikan server di terminal dengan `Ctrl+C`.
- Hapus Codespace jika selesai: `gh codespace delete -c <codespace-name>` atau via tab **Codespaces** di GitHub.
