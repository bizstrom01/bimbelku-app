"""Interactive console menu mirroring the home tiles shown in the mockup."""
from __future__ import annotations

from typing import Callable

from app.registration_service import register_student
from app.storage import load_json
from app.config import storage_settings


def _prompt(text: str) -> str:
    return input(text).strip()


def _print_header() -> None:
    print("=" * 40)
    print("Go Bimbel - Menu Utama")
    print("Aplikasi lebih baik diakses dengan koneksi stabil.")
    print("=" * 40)


def handle_check_data() -> None:
    student_id = _prompt("Masukkan ID Siswa: ")
    attendance = [a for a in load_json(storage_settings.attendance_path()) if a.get("student_id") == student_id]
    invoices = [i for i in load_json(storage_settings.invoices_path()) if i.get("student_id") == student_id]

    if not attendance and not invoices:
        print("Data tidak ditemukan untuk ID tersebut.")
        return

    print(f"Ringkasan untuk {student_id}:")
    if attendance:
        last_att = attendance[-1]
        print(f"- Presensi terakhir: {last_att['class_name']} di {last_att['branch']} ({last_att['status']}) pada {last_att['session_time']}")
    else:
        print("- Belum ada presensi.")

    if invoices:
        last_invoice = invoices[-1]
        print(
            f"- Tagihan terakhir #{last_invoice['invoice_number'] if 'invoice_number' in last_invoice else '?'} "
            f"sebesar Rp{last_invoice['amount']:,.0f} jatuh tempo {last_invoice['due_date']}"
        )
    else:
        print("- Belum ada tagihan.")


def handle_registration() -> None:
    print("Pendaftaran Online")
    student_id = _prompt("ID Siswa: ")
    name = _prompt("Nama Lengkap: ")
    phone = _prompt("No. WA Wali: ")
    branch = _prompt("Cabang: ")
    entry = register_student(
        student_id=student_id,
        student_name=name,
        guardian_phone=phone,
        branch=branch,
    )
    print("Pendaftaran tersimpan:")
    print(entry)


def handle_practice() -> None:
    print("Latihan Soal Online")
    print("Akses latihan: https://contoh-bimbelku.com/latihan")
    print("Gunakan akun siswa untuk melihat paket soal terbaru.")


def handle_video() -> None:
    print("Video Belajar")
    print("Tonton materi: https://contoh-bimbelku.com/video")
    print("Video terkurasi berdasarkan jenjang dan mata pelajaran.")


def handle_bimbel_video() -> None:
    print("Bimbel Video")
    print("Gabungkan video dan latihan interaktif untuk pendalaman materi.")


def handle_bimbel() -> None:
    print("BIMBEL")
    print("Hubungi admin cabang untuk jadwal tatap muka atau kelas online.")


MENU_ITEMS: list[tuple[str, str, Callable[[], None]]] = [
    ("1", "Cek Data Saya", handle_check_data),
    ("2", "Pendaftaran", handle_registration),
    ("3", "Latihan", handle_practice),
    ("4", "Video", handle_video),
    ("5", "Bimbel Video", handle_bimbel_video),
    ("6", "BIMBEL", handle_bimbel),
]


def run_menu() -> None:
    _print_header()
    while True:
        for key, label, _ in MENU_ITEMS:
            print(f"[{key}] {label}")
        print("[0] Keluar")

        choice = _prompt("Pilih menu: ")
        if choice == "0":
            print("Terima kasih telah menggunakan Go Bimbel.")
            break

        matched = next((item for item in MENU_ITEMS if item[0] == choice), None)
        if matched:
            _, label, handler = matched
            print(f"--- {label} ---")
            handler()
            print("\n")
        else:
            print("Pilihan tidak dikenal, coba lagi.\n")
