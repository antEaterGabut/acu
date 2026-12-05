import sqlite3
from pathlib import Path

# Konversi jawaban skala 1 - 4 menjadi pengali intensitas (0.0 - 1.0)
SCALE_MULTIPLIER = {
    1: 0.0,   # Tidak mengalami
    2: 0.35,  # Ringan
    3: 0.70,  # Sedang
    4: 1.0    # Parah
}


class DiagnosisEngine:
    def __init__(self, db_path: Path):
        self.db_path = db_path

    def _connect(self):
        return sqlite3.connect(self.db_path)

    def get_general_categories(self) -> list[dict]:
        """Mengambil daftar pertanyaan general berdasarkan kategori."""
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT DISTINCT category_code, category_name, general_question
            FROM disease_categories
            ORDER BY id
        """)
        rows = cursor.fetchall()
        conn.close()

        return [
            {"code": r[0], "name": r[1], "question": r[2]}
            for r in rows
        ]

    def get_specific_symptoms(self, selected_category_codes: list[str], limit: int = 10) -> list[str]:
        """Mengambil gejala paling relevan dari kategori yang dipilih user."""
        conn = self._connect()
        cursor = conn.cursor()

        if selected_category_codes:
            placeholders = ",".join("?" for _ in selected_category_codes)
            query = f"""
                SELECT ds.symptom_name, MAX(ds.weight) as max_w
                FROM disease_symptoms ds
                JOIN disease_categories dc ON ds.disease_id = dc.disease_id
                WHERE dc.category_code IN ({placeholders})
                GROUP BY ds.symptom_name
                ORDER BY max_w DESC, COUNT(ds.disease_id) ASC
                LIMIT ?
            """
            cursor.execute(query, (*selected_category_codes, limit))
        else:
            cursor.execute("""
                SELECT symptom_name, MAX(weight) as max_w
                FROM disease_symptoms
                GROUP BY symptom_name
                ORDER BY max_w DESC
                LIMIT ?
            """, (limit,))

        symptoms = [row[0] for row in cursor.fetchall()]
        conn.close()
        return symptoms

    def calculate_results(self, user_answers: dict[str, int], top_n: int = 5) -> list[dict]:
        """Menghitung persentase kecocokan tiap penyakit berdasarkan jawaban 1-4."""
        conn = self._connect()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, name, precaution_1, precaution_2, precaution_3, precaution_4
            FROM diseases
        """)
        diseases = cursor.fetchall()

        results = []

        for d_id, name, p1, p2, p3, p4 in diseases:
            cursor.execute("""
                SELECT symptom_name, weight
                FROM disease_symptoms
                WHERE disease_id = ?
            """, (d_id,))
            disease_syms = cursor.fetchall()

            if not disease_syms:
                continue

            total_possible_weight = 0.0
            matched_weight = 0.0

            for sym_name, weight in disease_syms:
                total_possible_weight += weight
                clean_sym_name = sym_name.strip().lower()

                if clean_sym_name in user_answers:
                    answer = user_answers[clean_sym_name]
                    multiplier = SCALE_MULTIPLIER.get(answer, 0.0)
                    matched_weight += weight * multiplier

            percentage = round((matched_weight / total_possible_weight) * 100, 1) if total_possible_weight > 0 else 0.0
            precautions = [p for p in (p1, p2, p3, p4) if p]

            results.append({
                "disease": name,
                "percentage": percentage,
                "precautions": precautions
            })

        conn.close()
        results.sort(key=lambda x: x["percentage"], reverse=True)
        return results[:top_n]