# Kalkulator Diskon

Aplikasi web penghitung diskon (Python Flask) dengan penerapan **Factory Method** dan **Template Method Pattern**.

## Struktur

```
kalkulator_diskon/
├── app.py                  # aplikasi Flask
├── requirements.txt
├── patterns/
│   ├── calculators.py      # Template Method
│   └── factories.py        # Factory Method
├── services/currency.py    # konversi mata uang
├── tampilan/               # index.html, style.css, script.js
└── tests/test_pola.py
```

## Prasyarat

- Python 3.10 atau lebih baru. Cek dengan `python --version`.
  Jika belum ada, unduh dari https://www.python.org/downloads/ dan centang **Add Python to PATH** saat instalasi.

## Cara menjalankan (Windows)

### 1. Buka terminal sebagai Administrator

Klik **Start**, ketik `PowerShell` (atau `Command Prompt`), klik kanan, lalu pilih **Run as administrator**.

### 2. Masuk ke folder proyek

Ganti path sesuai lokasi folder hasil ekstrak.

```powershell
cd C:\Users\NamaAnda\Downloads\kalkulator_diskon
```


### 3. Buat virtual environment

```powershell
python -m venv .venv
```

### 4. Aktifkan virtual environment

PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Command Prompt:

```cmd
.venv\Scripts\activate.bat
```

Jika PowerShell menampilkan error *"running scripts is disabled on this system"*, jalankan perintah ini lalu ulangi langkah aktivasi:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Jika berhasil, awal baris terminal akan tertulis `(.venv)`.

### 5. Pasang dependensi

```powershell
pip install -r requirements.txt
```

### 6. Jalankan aplikasi

```powershell
python app.py
```

### 7. Buka di browser

Buka http://127.0.0.1:5000

Untuk menghentikan aplikasi, tekan `Ctrl + C` di terminal.

## Menjalankan unit test (opsional)

```powershell
python -m unittest discover -s tests -v
```

## macOS / Linux

```bash
cd kalkulator_diskon
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

## Catatan

- Riwayat perhitungan disimpan di browser (`localStorage`), jadi tersimpan per perangkat dan hilang jika data situs dihapus.
- Kurs mata uang diambil dari internet. Jika tidak terhubung, aplikasi memakai kurs perkiraan dan menampilkan catatan di bawah hasil konversi.
