import os
import sys
import shutil
import subprocess

# ==========================================
# CONSTANTS & CONFIGURATION (Cloud Warehouse)
# ==========================================
BASE_WAREHOUSE_PATH = r"C:\Users\Administrator\Downloads\KuliahPackageList\mainData\S2"

MATKUL_TEORI = {
    1: ("BAHASA INGGRIS", "Bahasa_Inggris_Template_Laporan.docx"),
    2: ("JARINGAN NIRKABEL", None),  # Kasus khusus file kosong / tidak ditemukan
    3: ("MATEMATIKA KOMPUTASI", "Matematika_Komputasi_Template_Laporan.docx"),
    4: ("PANCASILA", "Pancasila_Template_Laporan.docx"),
    5: (
        "PEMROGRAMAN SISI FROND END",
        "Pemrograman_Sisi_Front_End_Template_Laporan.docx",
    ),
    6: ("STATISTIKA", "Statistika_Template_Laporan.docx"),
    7: ("STRUKTUR DATA", "Struktur_Data_Laporan.docx"),
    8: ("SISTEM BASIS DATA", "Sistem_Basis_Data_Template_Laporan.docx"),
}

MATKUL_PRAKTIKUM = {
    1: ("PRAKTIKUM STATISTIKA", "Praktikum_Statistika_Template_Listing.docx"),
    2: (
        "PRAKTIKUM PEMROGRAMAN SISI FROND END",
        "Praktikum_Pemrograman_Sisi_Front_End_Template_Laporan.docx",
    ),
    3: (
        "PRAKTIKUM STRUKTUR DATA",
        "Praktikum_Struktur_Data_Template_Laporan.docx",
    ),  # Default utama
}

# ==========================================
# CORE FUNCTIONS
# ==========================================


def generateFileName(modul, materi, pilih_jenis, matkul):
    jenis = "Tugas" if pilih_jenis == 1 else "Praktikum"
    return f"255410048_{matkul}_{jenis} {modul}_{materi}_XAVIER_CHRISTIAN_RIHI"


def generateNoteName(modul, materi, pilih_jenis, matkul):
    jenis = "Tugas" if pilih_jenis == 1 else "Praktikum"
    return f"Note_255410048_{matkul}_{jenis} {modul}_{materi}"


def generateMergedPrompt(materi, matkul, ref_materi, ref_template):
    return (
        f"Saya sedang mengerjakan laporan praktikum mata kuliah {matkul} dengan materi {materi}, "
        f"saya perlu bantuan anda untuk membuat sebuah teks penjelasan untuk bagian sub bab tujuan praktikum, "
        f"dasar teori dan kesimpulan.\n\n"
        f"Saya melampirkan 2 buah file di antaranya :\n"
        f'1. File modul dengan judul "{ref_materi}" : Tugas anda ialah menganalisi dan mempelajari isinya untuk di gunakan sebagai referensi materi.\n'
        f'2. file template laporan dengan judul "{ref_template}" : Tugas anda ialah menganalisi dan mempelajari isinya untuk dijadikan sebagai referensi gaya penulisan untuk isi tujuan praktikum yang akan anda berikan.'
    )


def open_file_by_os(filepath):
    """Membuka file menggunakan text editor default sesuai Sistem Operasi"""
    if sys.platform.startswith("win"):
        os.startfile(filepath)
    elif sys.platform.startswith("darwin"):  # macOS
        subprocess.call(("open", filepath))
    else:  # Linux
        subprocess.call(("xdg-open", filepath))


# ==========================================
# MAIN INTERACTION FLOW
# ==========================================


def main():
    print("=" * 50)
    print("      KULIAH PACKAGE LIST - SETUP AUTOMATION      ")
    print("=" * 50)

    # 1. Pilih Jenis Laporan
    print("Pilih Jenis Laporan:")
    print("1) Teori")
    print("2) Praktikum")
    try:
        pilih_jenis = int(input("Masukkan pilihan (1/2): "))
        if pilih_jenis not in [1, 2]:
            print("[ERROR] Pilihan tidak valid.")
            sys.exit(1)
    except ValueError:
        print("[ERROR] Input harus berupa angka.")
        sys.exit(1)

    # 2. Pilih Mata Kuliah & Validasi Eksistensi Aset
    if pilih_jenis == 1:
        print("\n--- LIST MATA KULIAH TEORI ---")
        for k, v in MATKUL_TEORI.items():
            print(f"{k}) {v[0]}")
        mapping_dict = MATKUL_TEORI
    else:
        print("\n--- LIST MATA KULIAH PRAKTIKUM ---")
        for k, v in MATKUL_PRAKTIKUM.items():
            print(f"{k}) {v[0]}")
        mapping_dict = MATKUL_PRAKTIKUM

    try:
        pilih_id = int(input(f"Pilih ID Matkul (1-{len(mapping_dict)}): "))
        if pilih_id not in mapping_dict:
            print("[ERROR] ID Mata kuliah tidak ditemukan.")
            sys.exit(1)
    except ValueError:
        print("[ERROR] Input harus berupa angka.")
        sys.exit(1)

    matkul_nama, template_file = mapping_dict[pilih_id]

    # EXCEPTION GUARD: Interupsi Kasus Jaringan Nirkabel / File Kosong
    if template_file is None:
        print(
            f"\n[ERROR] Template file untuk mata kuliah {matkul_nama} tidak ditemukan di Cloud Warehouse!"
        )
        print("Eksekusi script dihentikan.")
        sys.exit(1)

    # 3. Input Data Modul & Materi
    print("\n--- INPUT DATA MODUL ---")
    modul = input("Masukkan Nomor Modul (Contoh: 3): ").strip()
    materi = input("Masukkan Nama Materi (Contoh: JavaScript): ").strip()

    if not modul or not materi:
        print("[ERROR] Modul dan Materi tidak boleh kosong.")
        sys.exit(1)

    # Inisialisasi Nama Folder & File berdasarkan Current Working Directory (CWD)
    cwd = os.getcwd()
    folder_utama_nama = f"Pertemuan_{modul}_{materi}"
    folder_utama_path = os.path.join(cwd, folder_utama_nama)

    laporan_base_name = generateFileName(modul, materi, pilih_jenis, matkul_nama)
    note_base_name = generateNoteName(modul, materi, pilih_jenis, matkul_nama)

    file_laporan_final = os.path.join(folder_utama_path, f"{laporan_base_name}.docx")
    file_note_final = os.path.join(folder_utama_path, f"{note_base_name}.txt")
    file_prompt_final = os.path.join(folder_utama_path, "MergedPrompt.txt")

    # Path Sumber Template di Cloud Warehouse
    sub_folder_type = "Teori" if pilih_jenis == 1 else "Praktikum"
    # Menangani penomoran folder statis di Windows Cloud Warehouse Anda
    full_subfolder_name = f"{pilih_id}. {matkul_nama}"
    template_source_path = os.path.join(
        BASE_WAREHOUSE_PATH,
        "Matkul",
        sub_folder_type,
        full_subfolder_name,
        template_file,
    )

    # 4. Opsi Fitur Tambahan
    print("\n--- KONFIGURASI TAMBAHAN ---")
    flag_img = input("Apakah ingin tambah Folder Img? (y/n): ").strip().lower() == "y"
    flag_src = (
        input("Apakah ingin tambah Folder SourceCode? (y/n): ").strip().lower() == "y"
    )
    flag_note = (
        input("Apakah ingin tambah File Note Kosong? (y/n): ").strip().lower() == "y"
    )

    flag_prompt = (
        input("Apakah ingin tambah File Prompt Merged? (y/n): ").strip().lower() == "y"
    )
    ref_materi = ""
    ref_template = ""
    if flag_prompt:
        ref_materi = input(
            "Masukkan referensiMateri (Contoh: Modul 8 - JavaScript.pdf): "
        ).strip()
        ref_template = input(
            "Masukkan referensiTemplateModul (Contoh: Template Laporan.pdf): "
        ).strip()

    # 5. Konfirmasi Eksekusi
    print("\n" + "=" * 40)
    print(f"Target Pembuatan: {folder_utama_path}")
    print("=" * 40)
    konfirmasi = input("Jalankan Setup Sekarang? (y/n): ").strip().lower()
    if konfirmasi != "y":
        print("[INFO] Setup dibatalkan oleh pengguna.")
        sys.exit(0)

    # ==========================================
    # PROCESS EXECUTION (GENERATE)
    # ==========================================
    print("\n[PROSES] Memulai pembuatan struktur berkas...")

    try:
        # 1. Buat Folder Utama
        os.makedirs(folder_utama_path, exist_ok=True)

        # 2. Copy & Rename File Template dari Cloud Warehouse
        if os.path.exists(template_source_path):
            shutil.copy(template_source_path, file_laporan_final)
            print(f"[SUKSES] File laporan dibuat: {laporan_base_name}.docx")
        else:
            print(
                f"[WARNING] File master template tidak ditemukan di path: {template_source_path}"
            )
            print("Folder utama tetap dibuat namun file cetakan .docx kosong.")

        # 3. Buat Folder Img
        if flag_img:
            os.makedirs(os.path.join(folder_utama_path, "Img"), exist_ok=True)
            print("[SUKSES] Folder 'Img' berhasil dibuat.")

        # 4. Buat Folder SourceCode
        if flag_src:
            os.makedirs(os.path.join(folder_utama_path, "SourceCode"), exist_ok=True)
            print("[SUKSES] Folder 'SourceCode' berhasil dibuat.")

        # 5. Buat File Note Kosong
        if flag_note:
            with open(file_note_final, "w", encoding="utf-8") as f:
                f.write("")
            print(f"[SUKSES] File catatan dibuat: {note_base_name}.txt")

        # 6. Buat File Prompt Merged
        if flag_prompt:
            prompt_content = generateMergedPrompt(
                materi, matkul_nama, ref_materi, ref_template
            )
            with open(file_prompt_final, "w", encoding="utf-8") as f:
                f.write(prompt_content)
            print("[SUKSES] File 'MergedPrompt.txt' berhasil di-generate.")

        print("\n" + "=" * 40)
        print("          SETUP BERHASIL DIJALANKAN          ")
        print("=" * 40)

        # ==========================================
        # PASCA-SETUP AUTOMATION (SAFE RUNNER)
        # ==========================================
        # 1. Buka VS Code di folder SourceCode jika foldernhas ditandai ada
        if flag_src and os.path.exists(os.path.join(folder_utama_path, "SourceCode")):
            source_code_path = os.path.join(folder_utama_path, "SourceCode")
            print("[OTOMATISASI] Membuka VS Code di folder SourceCode...")
            try:
                # Menggunakan shell=True agar command 'code' bawaan VS Code terpanggil aman di Windows/Linux
                subprocess.Popen(["code", source_code_path], shell=True)
            except Exception:
                print(
                    "[WARNING] Gagal membuka VS Code otomatis. Pastikan CLI 'code' sudah terdaftar di PATH OS Anda."
                )

        # 2. Buka File Note
        if flag_note and os.path.exists(file_note_final):
            print("[OTOMATISASI] Membuka file Note...")
            open_file_by_os(file_note_final)

        # 3. Buka File MergedPrompt
        if flag_prompt and os.path.exists(file_prompt_final):
            print("[OTOMATISASI] Membuka file MergedPrompt...")
            open_file_by_os(file_prompt_final)

    except Exception as e:
        print(f"\n[CRITICAL ERROR] Terjadi kegagalan sistem saat menulis berkas: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
