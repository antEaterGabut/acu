import csv
import json
import sqlite3
from collections import defaultdict
from pathlib import Path


def build_database(db_path: Path, precaution_csv: Path, symptoms_csv: Path, categories_json: Path) -> None:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.executescript("""
        DROP TABLE IF EXISTS disease_symptoms;
        DROP TABLE IF EXISTS disease_categories;
        DROP TABLE IF EXISTS diseases;

        CREATE TABLE diseases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            precaution_1 TEXT,
            precaution_2 TEXT,
            precaution_3 TEXT,
            precaution_4 TEXT
        );

        CREATE TABLE disease_symptoms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            disease_id INTEGER NOT NULL,
            symptom_name TEXT NOT NULL,
            weight REAL NOT NULL,
            FOREIGN KEY (disease_id) REFERENCES diseases(id)
        );

        CREATE TABLE disease_categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_code TEXT NOT NULL,
            category_name TEXT NOT NULL,
            general_question TEXT NOT NULL,
            disease_id INTEGER NOT NULL,
            FOREIGN KEY (disease_id) REFERENCES diseases(id)
        );
    """)

    disease_id_map = {}

    # 1. Baca DiseasePrecaution.csv
    with open(precaution_csv, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            name = " ".join(row["Disease"].strip().split())
            p1 = row["Precaution_1"].strip()
            p2 = row["Precaution_2"].strip()
            p3 = row["Precaution_3"].strip()
            p4 = row["Precaution_4"].strip()

            cursor.execute(
                "INSERT INTO diseases (name, precaution_1, precaution_2, precaution_3, precaution_4) VALUES (?, ?, ?, ?, ?)",
                (name, p1, p2, p3, p4)
            )
            disease_id_map[name.lower()] = cursor.lastrowid

    # 2. Baca DiseaseAndSymptoms.csv & hitung frekuensi gejala
    disease_cases = defaultdict(int)
    symptom_counts = defaultdict(lambda: defaultdict(int))

    with open(symptoms_csv, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            name = " ".join(row["Disease"].strip().split())
            disease_cases[name] += 1

            for i in range(1, 18):
                raw_sym = row.get(f"Symptom_{i}", "")
                if raw_sym and raw_sym.strip():
                    clean_sym = raw_sym.strip().replace(" _", "_")
                    symptom_counts[name][clean_sym] += 1

    # 3. Simpan bobot gejala ke tabel disease_symptoms
    for name, sym_dict in symptom_counts.items():
        if name.lower() not in disease_id_map:
            continue

        d_id = disease_id_map[name.lower()]
        total_cases = disease_cases[name]

        for symptom_name, count in sym_dict.items():
            weight = round(count / total_cases, 4)
            cursor.execute(
                "INSERT INTO disease_symptoms (disease_id, symptom_name, weight) VALUES (?, ?, ?)",
                (d_id, symptom_name, weight)
            )

    # 4. Baca categories.json -> Tabel disease_categories
    with open(categories_json, mode="r", encoding="utf-8") as f:
        cat_data = json.load(f)

    for cat in cat_data.get("categories", []):
        for d_name in cat.get("diseases", []):
            clean_name = " ".join(d_name.strip().split())
            if clean_name.lower() in disease_id_map:
                cursor.execute(
                    "INSERT INTO disease_categories (category_code, category_name, general_question, disease_id) VALUES (?, ?, ?, ?)",
                    (cat["id"], cat["name"], cat["general_question"], disease_id_map[clean_name.lower()])
                )
    conn.commit()
    conn.close()


if __name__ == "__main__":
    base_dir = Path(__file__).resolve().parent / "assets"
    db_file = base_dir / "sism.db"
    prec_file = base_dir / "data" / "archive" / "DiseasePrecaution.csv"
    symp_file = base_dir / "data" / "archive" / "DiseaseAndSymptoms.csv"
    cat_file = base_dir / "data" / "categories.json"

    build_database(db_file, prec_file, symp_file, cat_file)
    print(f"Sukses! Database SISM dibangun di: {db_file}")