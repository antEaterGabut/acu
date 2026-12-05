import sys
from pathlib import Path

# Pastikan folder root proyek dan folder src dikenali di mode dev maupun PyInstaller
BASE_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = Path(__file__).resolve().parent

for path_str in (str(BASE_DIR), str(SRC_DIR)):
    if path_str not in sys.path:
        sys.path.insert(0, path_str)

try:
    from src.database import build_database
    from src.engine import DiagnosisEngine
    from src.ui import (
        Colors,
        ask_scale_question,
        enable_windows_ansi,
        format_symptom_question,
        print_banner,
        print_results,
    )
except ImportError:
    from database import build_database
    from engine import DiagnosisEngine
    from ui import (
        Colors,
        ask_scale_question,
        enable_windows_ansi,
        format_symptom_question,
        print_banner,
        print_results,
    )


def get_resource_path(relative_path: str) -> Path:
    """Mengambil path dataset read-only (CSV/JSON) di dev, pip, maupun PyInstaller."""
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass is not None:
        return Path(meipass) / relative_path
    return Path(__file__).resolve().parent / "assets" / relative_path

def get_db_path() -> Path:
    """Menyimpan database SQLite di folder home user agar selalu writable."""
    app_dir = Path.home() / ".acu"
    app_dir.mkdir(parents=True, exist_ok=True)
    return app_dir / "sism.db"

def main() -> None:
    enable_windows_ansi()

    db_path = get_db_path()
    prec_csv = get_resource_path("data/archive/DiseasePrecaution.csv")
    symp_csv = get_resource_path("data/archive/DiseaseAndSymptoms.csv")
    cat_json = get_resource_path("data/categories.json")

    # Otomatis bangun database jika file sism.db belum ada (mode development)
    if not db_path.exists():
        print("Membangun database SISM untuk pertama kali...")
        build_database(db_path, prec_csv, symp_csv, cat_json)

    engine = DiagnosisEngine(db_path)
    print_banner()

    # TAHAP 1: Pertanyaan General (Penyaringan Kategori)
    print(f"{Colors.BOLD}TAHAP 1: Skrining Area Keluhan Umum{Colors.RESET}")
    categories = engine.get_general_categories()
    selected_categories = []

    for idx, cat in enumerate(categories, start=1):
        ans = ask_scale_question(f"Umum {idx}/{len(categories)}", cat["question"])
        if ans >= 2:
            selected_categories.append(cat["code"])

    # TAHAP 2: Pertanyaan Spesifik (Gejala Terkait Kategori)
    print(f"\n{Colors.BOLD}TAHAP 2: Pendalaman Gejala Spesifik{Colors.RESET}")
    symptoms = engine.get_specific_symptoms(selected_categories, limit=10)
    user_answers = {}

    for idx, sym in enumerate(symptoms, start=1):
        q_text = format_symptom_question(sym)
        ans = ask_scale_question(f"Gejala {idx}/{len(symptoms)}", q_text)
        user_answers[sym] = ans

    # TAHAP 3: Kalkulasi & Tampilkan Hasil
    results = engine.calculate_results(user_answers, top_n=5)
    print_results(results)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{Colors.YELLOW}Program dihentikan oleh pengguna. Sampai jumpa!{Colors.RESET}")