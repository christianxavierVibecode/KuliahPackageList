# Kuliah Package List — Setup Automation

Script Python CLI untuk mengotomatisasi pembuatan struktur folder dan berkas laporan kuliah per pertemuan. Dijalankan sekali sebelum mengerjakan tugas atau praktikum, script ini langsung menyiapkan semua file yang dibutuhkan sekaligus membuka aplikasi terkait secara otomatis.

---

## Daftar Isi

- [Gambaran Umum](#gambaran-umum)
- [Cuplikan Tampilan](#cuplikan-tampilan)
- [Arsitektur](#arsitektur)
- [Workflow & Pipeline](#workflow--pipeline)
- [Fitur](#fitur)
- [Struktur Output](#struktur-output)
- [Konfigurasi](#konfigurasi)
- [Cara Menjalankan](#cara-menjalankan)
- [Referensi Fungsi](#referensi-fungsi)
- [Penanganan Error](#penanganan-error)

---

## Gambaran Umum

```
Bahasa  : Python 3.x
Platform: Windows (utama), macOS, Linux
Tipe    : CLI Interactive Script
Modul   : os, sys, shutil, subprocess, datetime (semua stdlib)
```

Script ini dirancang untuk kebutuhan pribadi dalam mengelola berkas perkuliahan semester S1 Informatika (NIM 255410048). Setiap kali ada pertemuan atau modul baru, script dijalankan untuk meng-generate folder dan file laporan secara konsisten dengan format penamaan yang sudah baku.

---

## Cuplikan Tampilan

### Alur Setup di Terminal

Tampilan interaksi langkah per langkah saat script dijalankan — dari banner pembuka, pemilihan mata kuliah, konfigurasi tambahan, hingga konfirmasi eksekusi.

|           Langkah 1 & 2           |             Langkah 3 & 4              |         Eksekusi & Summary          |
| :-------------------------------: | :------------------------------------: | :---------------------------------: |
| ![Tampilan Setup 1](/img/001.PNG) |   ![Tampilan Setup 2](/img/002.PNG)    |  ![Tampilan Setup 3](/img/003.PNG)  |
| Banner, pilih jenis & mata kuliah | Input modul, materi & konfigurasi flag | Proses eksekusi dan ringkasan akhir |

### Hasil Pasca-Setup

Setelah eksekusi selesai, script secara otomatis membuka aplikasi dan file yang dibutuhkan.

**VS Code terbuka otomatis di folder SourceCode**

![VS Code terbuka otomatis](/img/004.PNG)

**Dua file `.txt` yang di-generate terbuka di editor default**

![File TXT hasil generate](/img/005.PNG)

**Struktur folder dan file hasil generate script**

![Struktur file dan folder output](/img/006.PNG)

---

## Arsitektur

Script terdiri dari empat lapisan yang bekerja secara berurutan:

```
┌─────────────────────────────────────────────────────┐
│                   CONFIGURATION                      │
│  BASE_WAREHOUSE_PATH · MATKUL_TEORI · MATKUL_PRAKTIKUM│
└───────────────────────┬─────────────────────────────┘
                        │
┌───────────────────────▼─────────────────────────────┐
│                   UI LAYER                           │
│  ANSI Colors · Box/Section Helpers · log_* · Banner  │
└───────────────────────┬─────────────────────────────┘
                        │
┌───────────────────────▼─────────────────────────────┐
│                  CORE FUNCTIONS                      │
│  generateFileName · generateNoteName                 │
│  generateMergedPrompt · defaultValueReferensi*       │
│  open_file_by_os · print_summary                     │
└───────────────────────┬─────────────────────────────┘
                        │
┌───────────────────────▼─────────────────────────────┐
│              MAIN INTERACTION FLOW                   │
│  Input Collection → Validation → Execution → Summary │
└─────────────────────────────────────────────────────┘
```

### Lapisan Konfigurasi

Semua data statis disimpan di bagian atas file sebagai konstanta:

- `BASE_WAREHOUSE_PATH` — path absolut ke folder Cloud Warehouse di mesin lokal, tempat semua file template `.docx` master disimpan.
- `MATKUL_TEORI` — dictionary berisi 8 mata kuliah teori, masing-masing dipetakan ke nama file template-nya di warehouse.
- `MATKUL_PRAKTIKUM` — dictionary berisi 3 mata kuliah praktikum dengan mapping yang sama.

Format dictionary: `{ id: (nama_matkul, nama_file_template) }`

Nilai `None` pada `nama_file_template` menandakan mata kuliah tanpa template (kasus khusus Jaringan Nirkabel), yang akan menyebabkan script berhenti dengan pesan error sebelum eksekusi.

### Lapisan UI

Kumpulan fungsi helper yang membangun tampilan terminal menggunakan ANSI escape codes. Fungsi-fungsi ini tidak mengandung logika bisnis — murni untuk presentasi.

| Fungsi                      | Kegunaan                                            |
| --------------------------- | --------------------------------------------------- |
| `print_banner()`            | Header pembuka dengan box double-line dan timestamp |
| `section_header(title)`     | Sub-header per langkah interaksi                    |
| `log_ok(msg)`               | Pesan sukses dengan ikon ✔ hijau                    |
| `log_warn(msg)`             | Pesan peringatan dengan ikon ⚠ kuning               |
| `log_error(msg)`            | Pesan error dengan ikon ✖ merah tebal               |
| `log_info(msg)`             | Pesan informasi dengan ikon ➜ cyan                  |
| `log_auto(msg)`             | Pesan otomatisasi dengan ikon ⚡ magenta            |
| `prompt_input(label, hint)` | Input prompt yang konsisten dengan hint opsional    |
| `print_summary(...)`        | Ringkasan hasil eksekusi di akhir script            |

### Lapisan Core Functions

Fungsi-fungsi murni yang menerima parameter dan mengembalikan nilai tanpa side effect pada filesystem:

- `generateFileName()` — menghasilkan nama file laporan dengan format baku: `NIM_MATKUL_Jenis Modul_Materi_NAMA`
- `generateNoteName()` — menghasilkan nama file catatan dengan prefix `Note_`
- `generateMergedPrompt()` — menghasilkan teks prompt AI siap pakai untuk kebutuhan laporan praktikum
- `defaultValueReferensiMateri()` — nilai default nama file modul referensi
- `defaultValueReferensiTemplate()` — nilai default nama file template laporan referensi
- `open_file_by_os()` — membuka file dengan aplikasi default, kompatibel Windows/macOS/Linux

### Main Interaction Flow

Fungsi `main()` adalah orchestrator yang menjalankan pipeline dari awal hingga akhir. Semua operasi filesystem terjadi di sini.

---

## Workflow & Pipeline

Pipeline berjalan secara linear dari atas ke bawah. Setiap tahap validasi dapat menghentikan eksekusi sebelum ada perubahan pada filesystem.

```
START
  │
  ▼
[BANNER] Tampilkan header dan timestamp
  │
  ▼
[LANGKAH 1] Pilih Jenis Laporan
  ├─ Input: 1 (Teori) atau 2 (Praktikum)
  └─ Validasi: harus angka, harus 1 atau 2
  │
  ▼
[LANGKAH 2] Pilih Mata Kuliah
  ├─ Tampilkan daftar sesuai jenis yang dipilih
  ├─ Input: nomor ID mata kuliah
  ├─ Validasi: ID harus ada di dictionary
  └─ Guard: jika template_file == None → EXIT dengan error
  │
  ▼
[LANGKAH 3] Input Data Modul
  ├─ Input: nomor modul (contoh: 10)
  ├─ Input: nama materi (contoh: Double Linked List)
  ├─ Validasi: keduanya tidak boleh kosong
  └─ Generate semua path: folder, file laporan, note, prompt
  │
  ▼
[LANGKAH 4] Konfigurasi Tambahan (flag-based)
  ├─ flag_img    → apakah perlu folder /Img?
  ├─ flag_src    → apakah perlu folder /SourceCode?
  ├─ flag_note   → apakah perlu file Note .txt?
  └─ flag_prompt → apakah perlu file MergedPrompt.txt?
       └─ Jika ya: input ref_materi dan ref_template
                  (dengan nilai default otomatis jika Enter ditekan)
  │
  ▼
[KONFIRMASI] Preview target + konfirmasi eksekusi
  └─ Jika tidak 'y' → EXIT normal
  │
  ▼
[EKSEKUSI] Operasi filesystem (dalam try/except)
  ├─ 1. os.makedirs(folder_utama)         ← selalu dijalankan
  ├─ 2. shutil.copy(template → laporan)   ← jika template ada di warehouse
  ├─ 3. os.makedirs(/Img)                 ← jika flag_img
  ├─ 4. os.makedirs(/SourceCode)          ← jika flag_src
  ├─ 5. open + write file Note            ← jika flag_note
  └─ 6. generateMergedPrompt + write      ← jika flag_prompt
  │
  ▼
[PASCA-SETUP] Buka aplikasi otomatis
  ├─ subprocess.Popen("code", /SourceCode) ← jika flag_src
  ├─ open_file_by_os(file_note)            ← jika flag_note
  └─ open_file_by_os(file_prompt)          ← jika flag_prompt
  │
  ▼
[SUMMARY] Tampilkan ringkasan hasil eksekusi
  │
  ▼
END
```

### Logika Path Generation

Sebelum fase eksekusi, semua path dikalkulasi dan disimpan di variabel lokal:

```
CWD/
└── Pertemuan_{modul}_{materi}/           ← folder_utama_path
    ├── {NIM}_{MATKUL}_{Jenis} {modul}_{materi}_{NAMA}.docx
    ├── Note_{NIM}_{MATKUL}_{Jenis} {modul}_{materi}.txt
    ├── MergedPrompt.txt
    ├── Img/                               ← opsional
    └── SourceCode/                        ← opsional
```

Path sumber template dikonstruksi dari warehouse:

```
BASE_WAREHOUSE_PATH/
└── Matkul/
    └── {Teori|Praktikum}/
        └── {id}. {NAMA_MATKUL}/
            └── {nama_file_template}.docx
```

---

## Fitur

### Pembuatan Struktur Berkas Otomatis

Script membuat folder dan file dengan satu kali jalankan. Folder utama diberi nama `Pertemuan_{modul}_{materi}` dan dibuat di dalam direktori kerja saat script dijalankan (CWD), sehingga lokasi output bisa dikontrol sepenuhnya dari mana script dipanggil.

### Penamaan File yang Konsisten

Nama file laporan mengikuti format baku yang sudah ditetapkan:

```
255410048_{MATKUL}_{Jenis} {modul}_{materi}_XAVIER_CHRISTIAN_RIHI.docx
```

Format ini dihasilkan oleh fungsi `generateFileName()` dan tidak bisa diubah melalui input — memastikan konsistensi penamaan di semua pertemuan.

### Copy Template dari Cloud Warehouse

Script mencari file template `.docx` master dari path warehouse yang sudah dikonfigurasi, menyalin, dan menamainya ulang sesuai format baku. Jika template tidak ditemukan, script tetap membuat folder utama dan menampilkan WARNING — eksekusi tidak dibatalkan total.

### Flag-Based Optional Outputs

Empat output bersifat opsional dan dikontrol lewat input `y/n`:

- **Folder `/Img`** — untuk menyimpan screenshot atau gambar dokumentasi
- **Folder `/SourceCode`** — untuk menyimpan file kode program
- **File Note `.txt`** — catatan kosong siap diisi
- **File `MergedPrompt.txt`** — prompt AI siap pakai untuk membantu penulisan laporan

### Generator Prompt AI (MergedPrompt)

Ketika `flag_prompt` aktif, script menghasilkan teks prompt terstruktur yang siap di-copy ke ChatGPT atau Claude. Prompt berisi instruksi untuk menganalisis dua file referensi (modul dan template laporan) guna menghasilkan teks tujuan praktikum, dasar teori, dan kesimpulan.

Nilai referensi file diisi otomatis dengan format default jika user menekan Enter:

- Referensi materi: `Modul {N} {MATKUL} - {Materi}.pdf`
- Referensi template: `Template Laporan {MATKUL}.pdf`

### Pasca-Setup Automation

Setelah semua file berhasil dibuat, script secara otomatis membuka:

- VS Code di folder `/SourceCode` via CLI `code` (jika `flag_src` aktif)
- File Note di editor teks default OS (jika `flag_note` aktif)
- File MergedPrompt di editor teks default OS (jika `flag_prompt` aktif)

Setiap aksi otomatisasi dilindungi dengan pengecekan ganda — cek flag dan cek keberadaan file di disk — sebelum dijalankan.

### Ringkasan Eksekusi

Di akhir script, ditampilkan summary box berwarna hijau yang memuat:

- Identitas laporan (jenis, matkul, modul, materi)
- Daftar output yang berhasil dibuat
- Referensi prompt (jika aktif)
- Status tiap aksi otomatisasi
- Timestamp selesai

### Tampilan Terminal Berwarna

Seluruh output menggunakan ANSI escape codes untuk membedakan jenis pesan secara visual:

| Warna   | Makna                               |
| ------- | ----------------------------------- |
| Cyan    | Header, prompt input, info navigasi |
| Hijau   | Sukses, summary selesai             |
| Kuning  | Warning, garis konfirmasi           |
| Merah   | Error, kegagalan kritis             |
| Magenta | Aksi otomatisasi pasca-setup        |
| Abu-abu | Label, hint, teks sekunder          |

### Penanganan Ctrl+C

`KeyboardInterrupt` ditangkap di level `__main__`, bukan di dalam `main()`. Ini memastikan pesan kustom muncul kapanpun user menekan Ctrl+C — termasuk saat menunggu input — tanpa meninggalkan traceback Python di terminal.

---

## Struktur Output

Contoh output untuk modul 10 mata kuliah Struktur Data, materi Double Linked List, dengan semua opsi aktif:

```
Pertemuan_10_Double Linked List/
├── 255410048_STRUKTUR DATA_Tugas 10_Double Linked List_XAVIER_CHRISTIAN_RIHI.docx
├── Note_255410048_STRUKTUR DATA_Tugas 10_Double Linked List.txt
├── MergedPrompt.txt
├── Img/
└── SourceCode/
```

---

## Konfigurasi

Untuk menyesuaikan script dengan kebutuhan, ubah nilai konstanta di bagian atas file:

### Mengubah Path Warehouse

```python
BASE_WAREHOUSE_PATH = r"C:\path\ke\folder\warehouse\kamu"
```

### Menambah Mata Kuliah Teori

```python
MATKUL_TEORI = {
    # ... entri yang sudah ada ...
    9: ("NAMA MATA KULIAH BARU", "Nama_File_Template.docx"),
}
```

### Menambah Mata Kuliah Praktikum

```python
MATKUL_PRAKTIKUM = {
    # ... entri yang sudah ada ...
    4: ("PRAKTIKUM NAMA BARU", "Nama_File_Template_Praktikum.docx"),
}
```

Jika mata kuliah belum memiliki template, gunakan `None` sebagai nilai kedua — script akan menampilkan error sebelum eksekusi bila mata kuliah tersebut dipilih.

---

## Cara Menjalankan

**Prasyarat:** Python 3.6 atau lebih baru. Tidak ada dependensi eksternal — semua modul yang digunakan adalah bagian dari Python Standard Library.

**Jalankan dari direktori yang diinginkan sebagai lokasi output:**

```bash
# Pindah ke folder tujuan terlebih dahulu
cd D:\Kuliah\Semester2\StrukturData

# Jalankan script
python setupTugas.py
```

Script akan membuat folder output di dalam direktori aktif saat dijalankan.

**Hentikan kapanpun dengan Ctrl+C** — script akan keluar dengan bersih tanpa meninggalkan file yang rusak atau setengah jadi.

---

## Referensi Fungsi

| Fungsi                          | Parameter                                | Return | Keterangan                           |
| ------------------------------- | ---------------------------------------- | ------ | ------------------------------------ |
| `generateFileName`              | modul, materi, pilih_jenis, matkul       | `str`  | Nama file laporan tanpa ekstensi     |
| `generateNoteName`              | modul, materi, pilih_jenis, matkul       | `str`  | Nama file catatan tanpa ekstensi     |
| `generateMergedPrompt`          | materi, matkul, ref_materi, ref_template | `str`  | Teks prompt AI multi-baris           |
| `defaultValueReferensiMateri`   | modul, matkul, materi                    | `str`  | Default nama file modul referensi    |
| `defaultValueReferensiTemplate` | matkul                                   | `str`  | Default nama file template referensi |
| `open_file_by_os`               | filepath                                 | `None` | Buka file di aplikasi default OS     |
| `print_summary`                 | _(13 parameter)_                         | `None` | Cetak ringkasan eksekusi ke terminal |

---

## Penanganan Error

| Kondisi                                   | Perilaku                           |
| ----------------------------------------- | ---------------------------------- |
| Input bukan angka saat pilih jenis/matkul | `log_error` + `sys.exit(1)`        |
| ID mata kuliah tidak ada di dictionary    | `log_error` + `sys.exit(1)`        |
| Template mata kuliah bernilai `None`      | `log_error` + `sys.exit(1)`        |
| Modul atau materi dikosongkan             | `log_error` + `sys.exit(1)`        |
| Konfirmasi eksekusi dijawab selain `y`    | `log_warn` + `sys.exit(0)`         |
| Template tidak ditemukan di warehouse     | `log_warn` — eksekusi dilanjutkan  |
| VS Code CLI tidak terdaftar di PATH       | `log_warn` — eksekusi dilanjutkan  |
| Error filesystem saat menulis berkas      | `log_error` detail + `sys.exit(1)` |
| Ctrl+C ditekan kapanpun                   | Pesan kustom + `sys.exit(0)`       |

Exit code `0` berarti berhenti normal (dibatalkan user). Exit code `1` berarti berhenti karena error.

---

_255410048 · Xavier Christian Rihi · S1 Informatika_
