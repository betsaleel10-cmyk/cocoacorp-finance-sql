# Finance Analytics — CocoaCorp Africa (projet SQL)

Analyse SQL fictive de la performance financière, opérationnelle et durable de 5 sites
africains d'une division cacao (Global Cocoa Africa), sur la période **FY2023 à FY2026**
(FY2026 clôturé jusqu'à août ; sept-déc 2026 en forecast). Toutes les données sont
synthétiques — voir `scripts/generate_dataset.py`.

Le projet répond à 15 questions business de la direction Finance Afrique : chaque question a sa requête
dans `sql/queries/` et sa réponse synthétique dans `deliverables/insights.md`.

## Structure du projet

```
data/                    9 fichiers CSV sources (dimensions + faits)
db/finance_africa.db     Base SQLite construite à partir des CSV
docs/data_dictionary.md  Dictionnaire de données (tables, colonnes, relations)
scripts/
  generate_dataset.py    Génère les CSV synthétiques
  build_database.py      Charge les CSV dans db/finance_africa.db (schéma sql/schema.sql)
  run_analysis.py        Exécute les vues enrichies + les 15 requêtes, exporte les résultats
sql/
  schema.sql             DDL : 9 tables (dim_sites, dim_calendar + 7 tables de faits)
  views_enriched.sql     3 vues dérivées (dataset enrichi, voir plus bas)
  queries/                15 requêtes SQL, une par question business (01_ à 15_)
deliverables/
  insights.md             Synthèse des résultats + recommandations
  results/                 Export CSV de chaque requête et de chaque vue enrichie
```

## Modèle de données

Modèle en étoile : `dim_sites` (5 sites) et `dim_calendar` (48 mois) au centre, reliés à
7 tables de faits (`fact_production_kpis`, `fact_sourcing_costs`,
`fact_sustainability_kpis`, `fact_financials`, `fact_capex`, `fact_kpi_summary`,
`fact_cost_benchmark`). Détail complet des colonnes : `docs/data_dictionary.md`.

**Hypothèses / limites à connaître :**
- `fact_capex` et `fact_cost_benchmark` sont à grain **annuel** et ne sont pas reliées à
  `dim_calendar` (incompatibilité de grain) : elles se filtrent par leur propre colonne
  `Year`.
- `Factory Costs` n'existe pas pour les sites sans broyage (Douala `CMR-DLA`, Lagos
  `NGA-LAG`) : absence de ligne, pas de zéro.
- L'année fiscale correspond à l'année calendaire (FY2023 = 2023, etc.).
- FY2026 n'a que 8 mois d'actuals (jusqu'à août) : toute agrégation annuelle sur FY2026 est
  donc une année partielle, pas comparable telle quelle à FY2023-FY2025 (voir mise en garde
  dans `deliverables/insights.md`, section utilisation de la capacité de broyage).

## Reproduire l'analyse

```bash
python scripts/generate_dataset.py   # régénère les CSV (optionnel, déjà présents)
python scripts/build_database.py     # (re)construit db/finance_africa.db depuis data/
python scripts/run_analysis.py       # crée les vues enrichies, exécute les 15 requêtes,
                                      # exporte tout dans deliverables/results/
```

## Dataset enrichi (colonnes dérivées)

Livré sous forme de **vues SQL** (`sql/views_enriched.sql`), matérialisées en CSV par
`run_analysis.py` dans `deliverables/results/` :

| Vue | Colonnes dérivées ajoutées |
|---|---|
| `vw_financials_variance` | Écart Actual vs Budget (valeur et %), écart estimation fin d'année (Actual + Forecast) vs Budget |
| `vw_grinding_utilization` | Volume broyé annuel (kt) et taux d'utilisation de la capacité (%) |
| `vw_kpi_performance_segment` | Segment de performance EBIT (Faible / Moyen / Élevé, par tercile) |

Le coût par tonne existe déjà en colonne brute (`fact_sourcing_costs`,
`fact_cost_benchmark`) et n'a pas nécessité de vue dédiée.

## Livrables

1. **Scripts SQL complets** — `sql/queries/01_*.sql` à `15_*.sql`, un fichier par question,
   commenté avec l'énoncé de la question.
2. **Dataset enrichi** — `sql/views_enriched.sql` (3 vues) + export CSV dans
   `deliverables/results/`.
3. **Document Insights** — `deliverables/insights.md` : réponses synthétiques aux 15
   questions et recommandations pour la direction Finance Afrique.
4. **README** — ce fichier.
