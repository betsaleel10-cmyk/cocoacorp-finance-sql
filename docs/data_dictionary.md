# Dictionnaire de données

Toutes les dates sont au format `YYYY-MM-DD` (premier jour du mois ou du trimestre). Toutes les
valeurs monétaires sont en USD, devise de reporting groupe fictive.

## 01_dim_sites.csv
| Colonne | Description |
|---|---|
| SiteID | Identifiant unique du site (ex. `CIV-ABJ`) |
| SiteName | Nom du site |
| Country | Pays |
| Region | Sous-région Afrique |
| SiteType | Grinding / Export / Sourcing |
| Division | Division Groupe (fictive : Global Cocoa Africa) |
| HasGrinding | Booléen — le site broie-t-il du cacao ? |
| BaseGrindingCapacity_ktpa | Capacité de broyage annuelle de référence (kilotonnes/an) |

## 02_dim_calendar.csv
| Colonne | Description |
|---|---|
| Date | Premier jour du mois |
| Year / Month / MonthName / Quarter / FiscalYear | Attributs calendaires |
| IsActualClosed | Vrai si le mois est clôturé (Actual disponible) |
| IsForecastPeriod | Vrai si le mois est dans la fenêtre de forecast FY2026 (Sept-Déc) |

## 03_fact_production_kpis.csv (mensuel, actuals uniquement)
| Colonne | Description |
|---|---|
| Date, SiteID | Clés |
| Purchases_tons | Achats de fèves de cacao (tonnes) |
| Grinding_tons | Volume broyé (0 si le site ne broie pas) |
| Sales_tons | Ventes de produits cacao (liqueur, beurre, poudre) |
| ClosingStock_tons | Stock de clôture |
| Yield_pct | Rendement de broyage (vide si pas de broyage) |

## 04_fact_sourcing_costs.csv (mensuel, actuals uniquement)
| Colonne | Description |
|---|---|
| Date, SiteID | Clés |
| AvgBeanCost_USD_per_ton | Coût moyen de la fève ($/t) — suit le cycle cacao 2023-2026 |
| FreightCost_USD_per_ton | Coût de fret ($/t) |
| OriginPremium_USD_per_ton | Prime d'origine payée aux coopératives ($/t) |
| TotalSourcingCost_USD_per_ton | Somme des 3 composantes ($/t) |
| TotalSourcingCost_USD | Coût total du mois (= coût/t × Purchases_tons) |

## 05_fact_sustainability_kpis.csv (mensuel, actuals uniquement)
| Colonne | Description |
|---|---|
| Date, SiteID | Clés |
| CertifiedVolume_tons | Volume certifié durable (tonnes) |
| PctCertified | % du volume acheté certifié (tendance croissante) |
| FarmersTrained_Cumulative | Nombre cumulé de producteurs formés |
| CO2_Intensity_tCO2e_per_ton | Intensité carbone par tonne (tendance décroissante) |
| WaterUsage_m3_per_ton | Consommation d'eau par tonne (tendance décroissante) |

## 06_fact_financials_actual_budget_forecast.csv (mensuel)
| Colonne | Description |
|---|---|
| Date, SiteID, CostCategory | Clés — CostCategory ∈ {SG&A, Factory Costs, Supply Chain Costs, Sustainability Costs} |
| Budget_USD | Budget FY figé en début d'année |
| Actual_USD | Réalisé — rempli uniquement si `Date ≤ Août 2026` |
| Forecast_USD | Dernier ré-estimé — rempli uniquement pour Sept-Déc 2026 |

Note : `Factory Costs` n'existe pas pour les sites sans broyage (`CMR-DLA`, `NGA-LAG`), donc
absent du fichier pour ces sites (pas de ligne, pas de zéro).

## 07_fact_capex.csv (annuel, par projet)
| Colonne | Description |
|---|---|
| CapexID | Identifiant projet |
| Year, SiteID | Année de la demande, site |
| ProjectName | Nom du projet |
| Category | Expansion / Maintenance / Sustainability / Digitalization |
| CapexRequested_USD | Montant demandé |
| CapexApproved_USD | Montant approuvé (peut être 0 si rejeté/en attente) |
| Status | Completed / Approved - In Progress / Approved - Not Started / Pending Approval / Rejected |
| ExpectedCompletion | Date de fin prévue |

## 08_fact_kpi_summary.csv (trimestriel, actuals uniquement)
| Colonne | Description |
|---|---|
| Date, FiscalYear, Quarter, SiteID | Clés |
| Revenue_USD_M | Chiffre d'affaires du trimestre (M$) |
| EBIT_USD_M | EBIT du trimestre (M$) |
| EBIT_Margin_pct | Marge EBIT (%) |
| WorkingCapital_USD_M | Besoin en fonds de roulement (M$) |
| DirectProfit_USD_per_ton | Profit direct par tonne ($) |
| ROIC_pct | Return on Invested Capital annualisé (%) |
| CashConversionCycle_days | Cycle de conversion de trésorerie (jours) |

## 09_fact_cost_benchmark.csv (annuel, 2023-2025)
| Colonne | Description |
|---|---|
| Year, SiteID, CostCategory | Clés |
| CostPerTon_USD | Coût de la catégorie / tonnes achetées, pour ce site et cette année |
| AfricaAvg_CostPerTon_USD | Moyenne Afrique de la catégorie pour l'année |
| VsAfricaAvg_pct | Écart du site vs moyenne Afrique (%) — positif = plus cher que la moyenne |

## Relations clés (modèle relationnel en étoile — voir `sql/schema.sql`)

```
dim_sites (SiteID) ──┬── fact_production_kpis (SiteID, Date)
                      ├── fact_sourcing_costs (SiteID, Date)
                      ├── fact_sustainability_kpis (SiteID, Date)
                      ├── fact_financials (SiteID, Date, CostCategory)
                      ├── fact_capex (SiteID)
                      ├── fact_kpi_summary (SiteID, Date)
                      └── fact_cost_benchmark (SiteID, Year)

dim_calendar (Date) ── relie tous les fact_* mensuels/trimestriels
```
