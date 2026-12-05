import os


# Kode warna ANSI standar (kompatibel di Linux & Windows 10+)
class Colors:
    RED = "\033[91m"
    YELLOW = "\033[93m"
    GREEN = "\033[92m"
    CYAN = "\033[96m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    RESET = "\033[0m"


def enable_windows_ansi() -> None:
    """Mengaktifkan dukungan warna ANSI jika dijalankan di CMD/PowerShell Windows 10+."""
    if os.name == "nt":
        os.system("")


def clear_screen() -> None:
    os.system("cls" if os.name == "nt" else "clear")


def print_banner() -> None:
    clear_screen()
    print(f"{Colors.GREEN}{Colors.BOLD}============================================================{Colors.RESET}")
    print(f"{Colors.GREEN}{Colors.BOLD}   SISM - Sistem Inferensi Skrining Medis (CLI v1.0)        {Colors.RESET}")
    print(f"{Colors.GREEN}{Colors.BOLD}============================================================{Colors.RESET}")
    print(f"{Colors.DIM}Catatan: Hasil skrining ini bersifat indikatif berbasis dataset")
    print(f"dan bukan pengganti diagnosis medis dokter profesional.{Colors.RESET}\n")


def format_symptom_question(symptom_code: str) -> str:
    """Mengubah 'high_fever' menjadi kalimat pertanyaan yang ramah dibaca."""
    readable = symptom_code.replace("_", " ").title()
    return f"Seberapa parah Anda mengalami gejala: {Colors.BOLD}{readable}{Colors.RESET}?"


def ask_scale_question(step_label: str, question: str) -> int:
    """Menampilkan pertanyaan skala 1-4 dan memvalidasi input user."""
    print(f"\n{Colors.CYAN}[{step_label}]{Colors.RESET} {question}")
    print(f"  {Colors.DIM}1 = Tidak mengalami | 2 = Ringan | 3 = Sedang | 4 = Parah{Colors.RESET}")

    while True:
        raw = input(f"{Colors.BOLD}Jawaban Anda (1-4): {Colors.RESET}").strip()

        if raw in ("1", "2", "3", "4"):
            return int(raw)

        print(f"{Colors.RED}Input tidak valid! Masukkan angka 1, 2, 3, atau 4.{Colors.RESET}")

def print_results(results: list[dict]) -> None:
    print(f"\n{Colors.GREEN}{Colors.BOLD}============================================================{Colors.RESET}")
    print(f"{Colors.GREEN}{Colors.BOLD}   HASIL ANALISIS SKRINING & PERSENTASE KECOCOKAN           {Colors.RESET}")
    print(f"{Colors.GREEN}{Colors.BOLD}============================================================{Colors.RESET}\n")

    if not results or results[0]["percentage"] == 0:
        print(f"{Colors.RED}Tidak ditemukan indikasi gejala yang signifikan dari jawaban Anda.{Colors.RESET}")
        return

    for idx, item in enumerate(results, start=1):
        pct = item["percentage"]
        # Warna indikator berdasarkan tingkat kecocokan
        if pct >= 60:
            color = Colors.RED
        elif pct >= 30:
            color = Colors.YELLOW
        else:
            color = Colors.GREEN

        # Buat visual bar panjang 20 karakter
        filled = int((pct / 100) * 20)
        bar = "█" * filled + "░" * (20 - filled)

        print(f"{Colors.BOLD}{idx}. {item['disease']}{Colors.RESET}")
        print(f"   Kecocokan : {color}[{bar}] {pct}%{Colors.RESET}")

        if item["precautions"]:
            prec_text = ", ".join(item["precautions"])
            print(f"   Saran Awal: {Colors.DIM}{prec_text}{Colors.RESET}")
        print()