"""
Execute les vues enrichies (sql/views_enriched.sql) puis chaque requete de
sql/queries/ contre db/finance_africa.db, affiche les resultats et les
exporte en CSV dans deliverables/results/.

Usage:
    python scripts/run_analysis.py
"""

import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "db" / "finance_africa.db"
VIEWS_PATH = ROOT / "sql" / "views_enriched.sql"
QUERIES_DIR = ROOT / "sql" / "queries"
RESULTS_DIR = ROOT / "deliverables" / "results"


def main() -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    try:
        conn.executescript(VIEWS_PATH.read_text(encoding="utf-8"))

        for sql_file in sorted(QUERIES_DIR.glob("*.sql")):
            df = pd.read_sql_query(sql_file.read_text(encoding="utf-8"), conn)
            out_csv = RESULTS_DIR / f"{sql_file.stem}.csv"
            df.to_csv(out_csv, index=False)

            print(f"\n{'=' * 90}\n{sql_file.name}\n{'=' * 90}")
            print(df.to_string(index=False))

        # Export complet des 3 vues enrichies (dataset enrichi livrable)
        for view in ["vw_financials_variance", "vw_grinding_utilization", "vw_kpi_performance_segment"]:
            df = pd.read_sql_query(f"SELECT * FROM {view};", conn)
            df.to_csv(RESULTS_DIR / f"{view}.csv", index=False)
            print(f"\nVue exportee : {view} ({len(df)} lignes) -> deliverables/results/{view}.csv")

    finally:
        conn.close()


if __name__ == "__main__":
    main()
