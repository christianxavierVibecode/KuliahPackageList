import os
import sys
import shutil
import subprocess
from datetime import datetime

# ==========================================
# CONSTANTS & CONFIGURATION (Cloud Warehouse)
# ==========================================
BASE_WAREHOUSE_PATH = (
    r"C:\CostumFiles\Python Script For Automation\KuliahPackageList\mainData\S2"
)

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
    ),
}

# ==========================================
# ANSI COLOR & STYLE CONSTANTS
# ==========================================
C_RESET = "\033[0m"
C_BOLD = "\033[1m"
C_DIM = "\033[2m"

C_RED = "\033[91m"
C_GREEN = "\033[92m"
C_YELLOW = "\033[93m"
C_BLUE = "\033[94m"
C_MAGENTA = "\033[95m"
C_CYAN = "\033[96m"
C_WHITE = "\033[97m"
C_GRAY = "\033[90m"

BG_BLUE = "\033[44m"
BG_GREEN = "\033[42m"
BG_RED = "\033[41m"

# ==========================================
# UI HELPER FUNCTIONS
# ==========================================

W = 58  # Lebar box utama


def line(char="─", color=C_GRAY, width=W):
    print(f"{color}{char * width}{C_RESET}")


def box_top(color=C_CYAN):
    print(f"{color}╔{'═' * (W - 2)}╗{C_RESET}")


def box_bottom(color=C_CYAN):
    print(f"{color}╚{'═' * (W - 2)}╝{C_RESET}")


def box_row(text="", color=C_CYAN, text_color=C_WHITE, center=True):
    inner = W - 4
    padded = text.center(inner) if center else text.ljust(inner)
    print(f"{color}║ {text_color}{padded}{color} ║{C_RESET}")


def box_divider(color=C_CYAN):
    print(f"{color}╠{'═' * (W - 2)}╣{C_RESET}")


def section_header(title):
    print()
    print(f"{C_CYAN}┌{'─' * (W - 2)}┐{C_RESET}")
    print(f"{C_CYAN}│ {C_BOLD}{C_WHITE}{title:<{W - 4}}{C_RESET}{C_CYAN} │{C_RESET}")
    print(f"{C_CYAN}└{'─' * (W - 2)}┘{C_RESET}")


def log_ok(msg):
    print(f"  {C_GREEN}✔  {C_RESET}{msg}")


def log_warn(msg):
    print(f"  {C_YELLOW}⚠  {C_RESET}{C_YELLOW}{msg}{C_RESET}")


def log_info(msg):
    print(f"  {C_CYAN}➜  {C_RESET}{msg}")


def log_error(msg):
    print(f"  {C_RED}✖  {C_RESET}{C_RED}{C_BOLD}{msg}{C_RESET}")


def log_auto(msg):
    print(f"  {C_MAGENTA}⚡ {C_RESET}{C_MAGENTA}{msg}{C_RESET}")


def prompt_input(label, hint=""):
    hint_str = f" {C_DIM}{C_GRAY}({hint}){C_RESET}" if hint else ""
    return input(f"  {C_CYAN}▸ {C_WHITE}{label}{hint_str}{C_CYAN} : {C_RESET}").strip()


def print_banner():
    box_top()
    box_row()
    box_row("K U L I A H   P A C K A G E   L I S T", text_color=C_BOLD + C_CYAN)
    box_row("S E T U P   A U T O M A T I O N", text_color=C_BOLD + C_WHITE)
    box_row()
    box_divider()
    now = datetime.now().strftime("%d %B %Y  |  %H:%M:%S")
    box_row(f"{now}", text_color=C_GRAY)
    box_row("NIM: 255410048  |  Xavier Christian Rihi", text_color=C_GRAY)
    box_row()
    box_bottom()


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


def defaultValueReferensiMateri(modul, matkul, materi):
    return f"Modul {modul} {matkul} - {materi}.pdf"


def defaultValueReferensiTemplate(matkul):
    return f"Template Laporan {matkul}.pdf"


def open_file_by_os(filepath):
    """Membuka file menggunakan text editor default sesuai Sistem Operasi"""
    if sys.platform.startswith("win"):
        os.startfile(filepath)
    elif sys.platform.startswith("darwin"):
        subprocess.call(("open", filepath))
    else:
        subprocess.call(("xdg-open", filepath))


# ==========================================
# SUMMARY PRINTER
# ==========================================


def print_summary(
    jenis_label,
    matkul_nama,
    modul,
    materi,
    folder_utama_path,
    laporan_base_name,
    flag_img,
    flag_src,
    flag_note,
    flag_prompt,
    ref_materi,
    ref_template,
    template_found,
):
    W2 = W
    print()
    print(f"{C_GREEN}╔{'═' * (W2 - 2)}╗{C_RESET}")

    title = "  SETUP SELESAI — RINGKASAN EKSEKUSI"
    print(f"{C_GREEN}║{C_BOLD}{C_WHITE}{title:<{W2 - 2}}{C_RESET}{C_GREEN}║{C_RESET}")
    print(f"{C_GREEN}╠{'═' * (W2 - 2)}╣{C_RESET}")

    def row(label, value, val_color=C_WHITE):
        label_col = 20
        label_str = f"  {C_GRAY}{label:<{label_col}}{C_RESET}"
        val_str = f"{val_color}{value}{C_RESET}"
        inner = label_str + val_str
        print(f"{C_GREEN}║{C_RESET}{inner}")

    def divrow(title_text):
        print(f"{C_GREEN}╠{'─' * (W2 - 2)}╣{C_RESET}")
        print(
            f"{C_GREEN}║ {C_CYAN}{C_BOLD}{title_text:<{W2 - 4}}{C_RESET}{C_GREEN} ║{C_RESET}"
        )
        print(f"{C_GREEN}╠{'─' * (W2 - 2)}╣{C_RESET}")

    # -- Identitas
    divrow("IDENTITAS LAPORAN")
    row("Jenis Laporan", jenis_label, C_CYAN)
    row("Mata Kuliah", matkul_nama, C_CYAN)
    row("Modul", f"Modul {modul}", C_WHITE)
    row("Materi", materi, C_WHITE)

    # -- Output
    divrow("OUTPUT YANG DIHASILKAN")
    row("Folder Utama", os.path.basename(folder_utama_path), C_YELLOW)
    row(
        "File Laporan",
        f"{laporan_base_name}.docx",
        C_YELLOW if template_found else C_YELLOW + C_DIM,
    )

    if not template_found:
        row("  ↳ Status", "Template tidak ditemukan — folder kosong", C_YELLOW)

    if flag_img:
        row("Folder Img", "✔ Dibuat", C_GREEN)
    if flag_src:
        row("Folder Src", "✔ Dibuat", C_GREEN)
    if flag_note:
        row("File Note", "✔ Dibuat", C_GREEN)
    if flag_prompt:
        row("MergedPrompt", "✔ Dibuat", C_GREEN)

    # -- Referensi Prompt (hanya tampil jika flag_prompt aktif)
    if flag_prompt:
        divrow("REFERENSI PROMPT")
        row("Ref. Materi", ref_materi, C_MAGENTA)
        row("Ref. Template", ref_template, C_MAGENTA)

    # -- Pasca-setup
    divrow("OTOMATISASI PASCA-SETUP")
    row(
        "Buka VS Code",
        "✔ Dijalankan" if flag_src else "— Dilewati",
        C_GREEN if flag_src else C_GRAY,
    )
    row(
        "Buka Note",
        "✔ Dijalankan" if flag_note else "— Dilewati",
        C_GREEN if flag_note else C_GRAY,
    )
    row(
        "Buka Prompt",
        "✔ Dijalankan" if flag_prompt else "— Dilewati",
        C_GREEN if flag_prompt else C_GRAY,
    )

    # -- Footer
    print(f"{C_GREEN}╠{'═' * (W2 - 2)}╣{C_RESET}")
    ts = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    footer = f"  Selesai pada {ts}"
    print(f"{C_GREEN}║{C_GRAY}{footer:<{W2 - 2}}{C_RESET}{C_GREEN}║{C_RESET}")
    print(f"{C_GREEN}╚{'═' * (W2 - 2)}╝{C_RESET}")
    print()


# ==========================================
# MAIN INTERACTION FLOW
# ==========================================


def main():
    print_banner()

    # 1. Pilih Jenis Laporan
    section_header("LANGKAH 1 › Jenis Laporan")
    print(f"  {C_GRAY}1){C_RESET} Teori")
    print(f"  {C_GRAY}2){C_RESET} Praktikum")
    try:
        pilih_jenis = int(prompt_input("Masukkan pilihan", "1 atau 2"))
        if pilih_jenis not in [1, 2]:
            log_error("Pilihan tidak valid. Masukkan angka 1 atau 2.")
            sys.exit(1)
    except ValueError:
        log_error("Input harus berupa angka.")
        sys.exit(1)

    jenis_label = "Teori" if pilih_jenis == 1 else "Praktikum"

    # 2. Pilih Mata Kuliah
    if pilih_jenis == 1:
        section_header("LANGKAH 2 › Mata Kuliah Teori")
        for k, v in MATKUL_TEORI.items():
            print(f"  {C_GRAY}{k}){C_RESET} {v[0]}")
        mapping_dict = MATKUL_TEORI
    else:
        section_header("LANGKAH 2 › Mata Kuliah Praktikum")
        for k, v in MATKUL_PRAKTIKUM.items():
            print(f"  {C_GRAY}{k}){C_RESET} {v[0]}")
        mapping_dict = MATKUL_PRAKTIKUM

    try:
        pilih_id = int(prompt_input(f"Pilih ID Matkul", f"1 – {len(mapping_dict)}"))
        if pilih_id not in mapping_dict:
            log_error("ID mata kuliah tidak ditemukan dalam daftar.")
            sys.exit(1)
    except ValueError:
        log_error("Input harus berupa angka.")
        sys.exit(1)

    matkul_nama, template_file = mapping_dict[pilih_id]

    # EXCEPTION GUARD: Jaringan Nirkabel / template None
    if template_file is None:
        log_error(
            f"Template untuk mata kuliah {C_BOLD}{matkul_nama}{C_RESET}{C_RED} tidak ditemukan di Cloud Warehouse!"
        )
        log_error("Eksekusi script dihentikan.")
        sys.exit(1)

    # 3. Input Data Modul & Materi
    section_header("LANGKAH 3 › Data Modul")
    modul = prompt_input("Nomor Modul", "contoh: 10")
    materi = prompt_input("Nama Materi", "contoh: Double Linked List")

    if not modul or not materi:
        log_error("Nomor modul dan nama materi tidak boleh kosong.")
        sys.exit(1)

    # Inisialisasi path
    cwd = os.getcwd()
    folder_utama_nama = f"Pertemuan_{modul}_{materi}"
    folder_utama_path = os.path.join(cwd, folder_utama_nama)

    laporan_base_name = generateFileName(modul, materi, pilih_jenis, matkul_nama)
    note_base_name = generateNoteName(modul, materi, pilih_jenis, matkul_nama)

    file_laporan_final = os.path.join(folder_utama_path, f"{laporan_base_name}.docx")
    file_note_final = os.path.join(folder_utama_path, f"{note_base_name}.txt")
    file_prompt_final = os.path.join(folder_utama_path, "MergedPrompt.txt")

    sub_folder_type = "Teori" if pilih_jenis == 1 else "Praktikum"
    full_subfolder_name = f"{pilih_id}. {matkul_nama}"
    template_source_path = os.path.join(
        BASE_WAREHOUSE_PATH,
        "Matkul",
        sub_folder_type,
        full_subfolder_name,
        template_file,
    )

    # 4. Opsi Fitur Tambahan
    section_header("LANGKAH 4 › Konfigurasi Tambahan")

    def yn(label):
        val = prompt_input(label, "y / n").lower()
        return val == "y"

    flag_img = yn("Tambah Folder Img?")
    flag_src = yn("Tambah Folder SourceCode?")
    flag_note = yn("Tambah File Note Kosong?")
    flag_prompt = yn("Tambah File Prompt Merged?")

    ref_materi = ""
    ref_template = ""
    if flag_prompt:
        print()
        default_ref_materi = defaultValueReferensiMateri(modul, matkul_nama, materi)
        default_ref_template = defaultValueReferensiTemplate(matkul_nama)

        ref_materi_input = prompt_input(
            "Referensi Materi", f"default: {default_ref_materi}"
        )
        ref_template_input = prompt_input(
            "Referensi Template", f"default: {default_ref_template}"
        )

        ref_materi = ref_materi_input if ref_materi_input else default_ref_materi
        ref_template = (
            ref_template_input if ref_template_input else default_ref_template
        )

    # 5. Konfirmasi Eksekusi
    print()
    line("─", C_YELLOW)
    log_info(f"Target folder  : {C_WHITE}{C_BOLD}{folder_utama_path}{C_RESET}")
    log_info(f"Jenis laporan  : {C_WHITE}{jenis_label}{C_RESET}")
    log_info(f"Mata kuliah    : {C_WHITE}{matkul_nama}{C_RESET}")
    log_info(f"Modul          : {C_WHITE}{modul} — {materi}{C_RESET}")
    line("─", C_YELLOW)
    print()

    konfirmasi = prompt_input(
        f"{C_BOLD}Jalankan Setup Sekarang?{C_RESET}", "y / n"
    ).lower()
    if konfirmasi != "y":
        print()
        log_warn("Setup dibatalkan oleh pengguna.")
        print()
        sys.exit(0)

    # ==========================================
    # PROCESS EXECUTION (GENERATE)
    # ==========================================
    section_header("EKSEKUSI › Membangun Struktur Berkas")
    template_found = False

    try:
        # 1. Buat Folder Utama
        os.makedirs(folder_utama_path, exist_ok=True)
        log_ok(f"Folder utama dibuat  : {C_DIM}{folder_utama_nama}{C_RESET}")

        # 2. Copy & Rename File Template dari Cloud Warehouse
        if os.path.exists(template_source_path):
            shutil.copy(template_source_path, file_laporan_final)
            template_found = True
            log_ok(f"File laporan disalin  : {C_DIM}{laporan_base_name}.docx{C_RESET}")
        else:
            log_warn(f"Template tidak ditemukan di Cloud Warehouse.")
            log_warn(f"Path  : {template_source_path}")
            log_warn("Folder utama tetap dibuat, file .docx tidak tersedia.")

        # 3. Buat Folder Img
        if flag_img:
            os.makedirs(os.path.join(folder_utama_path, "Img"), exist_ok=True)
            log_ok("Folder /Img berhasil dibuat.")

        # 4. Buat Folder SourceCode
        if flag_src:
            os.makedirs(os.path.join(folder_utama_path, "SourceCode"), exist_ok=True)
            log_ok("Folder /SourceCode berhasil dibuat.")

        # 5. Buat File Note Kosong
        if flag_note:
            with open(file_note_final, "w", encoding="utf-8") as f:
                f.write("")
            log_ok(f"File Note dibuat     : {C_DIM}{note_base_name}.txt{C_RESET}")

        # 6. Buat File Prompt Merged
        if flag_prompt:
            prompt_content = generateMergedPrompt(
                materi, matkul_nama, ref_materi, ref_template
            )
            with open(file_prompt_final, "w", encoding="utf-8") as f:
                f.write(prompt_content)
            log_ok("File MergedPrompt.txt berhasil di-generate.")

        # ==========================================
        # PASCA-SETUP AUTOMATION (SAFE RUNNER)
        # ==========================================
        section_header("OTOMATISASI › Membuka Aplikasi")

        # 1. Buka VS Code
        if flag_src and os.path.exists(os.path.join(folder_utama_path, "SourceCode")):
            source_code_path = os.path.join(folder_utama_path, "SourceCode")
            log_auto("Membuka VS Code di folder SourceCode...")
            try:
                subprocess.Popen(["code", source_code_path], shell=True)
            except Exception:
                log_warn(
                    "Gagal membuka VS Code. Pastikan CLI 'code' terdaftar di PATH."
                )

        # 2. Buka File Note
        if flag_note and os.path.exists(file_note_final):
            log_auto("Membuka file Note di editor default...")
            open_file_by_os(file_note_final)

        # 3. Buka File MergedPrompt
        if flag_prompt and os.path.exists(file_prompt_final):
            log_auto("Membuka file MergedPrompt di editor default...")
            open_file_by_os(file_prompt_final)

        # ==========================================
        # SUMMARY
        # ==========================================
        print_summary(
            jenis_label,
            matkul_nama,
            modul,
            materi,
            folder_utama_path,
            laporan_base_name,
            flag_img,
            flag_src,
            flag_note,
            flag_prompt,
            ref_materi,
            ref_template,
            template_found,
        )

    except Exception as e:
        print()
        log_error(f"Terjadi kegagalan sistem saat menulis berkas:")
        log_error(f"Detail : {e}")
        print()
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print()
        print()
        line("─", C_YELLOW)
        print(f"  {C_YELLOW}{C_BOLD}  Eksekusi Dihentikan{C_RESET}")
        print(
            f"  {C_GRAY}  Kamu menekan Ctrl+C — script dihentikan dengan aman.{C_RESET}"
        )
        print(f"  {C_GRAY}  Tidak ada berkas yang rusak atau tertinggal.{C_RESET}")
        line("─", C_YELLOW)
        print()
        sys.exit(0)
