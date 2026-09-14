"""
Charge les CSV du dossier data/ dans une base SQLite locale (db/finance_africa.db)
en appliquant sql/schema.sql.

Usage:
    python scripts/build_database.py
"""

import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
DB_PATH = ROOT / "db" / "finance_africa.db"
SCHEMA_PATH = ROOT / "sql" / "schema.sql"

# (fichier CSV, table cible, colonnes booléennes à convertir en 0/1)
TABLES = [
    ("01_dim_sites.csv", "dim_sites", ["HasGrinding"]),
    ("02_dim_calendar.csv", "dim_calendar", ["IsActualClosed", "IsForecastPeriod"]),
    ("03_fact_production_kpis.csv", "fact_production_kpis", []),
    ("04_fact_sourcing_costs.csv", "fact_sourcing_costs", []),
    ("05_fact_sustainability_kpis.csv", "fact_sustainability_kpis", []),
    ("06_fact_financials_actual_budget_forecast.csv", "fact_financials", []),
    ("07_fact_capex.csv", "fact_capex", []),
    ("08_fact_kpi_summary.csv", "fact_kpi_summary", []),
    ("09_fact_cost_benchmark.csv", "fact_cost_benchmark", []),
]


def main() -> None:
    DB_PATH.parent.mkdir(exist_ok=True)
    if DB_PATH.exists():
        DB_PATH.unlink()

    conn = sqlite3.connect(DB_PATH)
    try:
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))

        for csv_name, table, bool_cols in TABLES:
            df = pd.read_csv(DATA_DIR / csv_name)
            for col in bool_cols:
                df[col] = df[col].astype(bool).astype(int)
            df.to_sql(table, conn, if_exists="append", index=False)
            print(f"{table:<28} {len(df):>6} lignes chargees depuis {csv_name}")

        conn.commit()
    finally:
        conn.close()

    print(f"\nBase SQLite prete : {DB_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
