-- ============================================================================
-- Schema — Barry Callebaut Africa Finance Dataset (SQLite)
-- Modele en etoile : dim_sites / dim_calendar au centre, 7 tables de faits.
-- Voir docs/data_dictionary.md pour la description complete des colonnes.
-- ============================================================================

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS fact_cost_benchmark;
DROP TABLE IF EXISTS fact_kpi_summary;
DROP TABLE IF EXISTS fact_capex;
DROP TABLE IF EXISTS fact_financials;
DROP TABLE IF EXISTS fact_sustainability_kpis;
DROP TABLE IF EXISTS fact_sourcing_costs;
DROP TABLE IF EXISTS fact_production_kpis;
DROP TABLE IF EXISTS dim_calendar;
DROP TABLE IF EXISTS dim_sites;

-- ----------------------------------------------------------------------------
-- Dimensions
-- ----------------------------------------------------------------------------

CREATE TABLE dim_sites (
    SiteID                      TEXT PRIMARY KEY,
    SiteName                    TEXT NOT NULL,
    Country                     TEXT NOT NULL,
    Region                      TEXT NOT NULL,
    SiteType                    TEXT NOT NULL,
    Division                    TEXT NOT NULL,
    HasGrinding                 INTEGER NOT NULL CHECK (HasGrinding IN (0, 1)),
    BaseGrindingCapacity_ktpa   REAL
);

CREATE TABLE dim_calendar (
    Date              TEXT PRIMARY KEY,   -- YYYY-MM-DD, premier jour du mois
    Year              INTEGER NOT NULL,
    Month             INTEGER NOT NULL,
    MonthName         TEXT NOT NULL,
    Quarter           TEXT NOT NULL,
    FiscalYear        TEXT NOT NULL,
    IsActualClosed    INTEGER NOT NULL CHECK (IsActualClosed IN (0, 1)),
    IsForecastPeriod  INTEGER NOT NULL CHECK (IsForecastPeriod IN (0, 1))
);

-- ----------------------------------------------------------------------------
-- Faits mensuels (actuals uniquement)
-- ----------------------------------------------------------------------------

CREATE TABLE fact_production_kpis (
    Date               TEXT NOT NULL REFERENCES dim_calendar(Date),
    SiteID             TEXT NOT NULL REFERENCES dim_sites(SiteID),
    Purchases_tons     REAL,
    Grinding_tons      REAL,
    Sales_tons         REAL,
    ClosingStock_tons  REAL,
    Yield_pct          REAL,
    PRIMARY KEY (Date, SiteID)
);

CREATE TABLE fact_sourcing_costs (
    Date                            TEXT NOT NULL REFERENCES dim_calendar(Date),
    SiteID                          TEXT NOT NULL REFERENCES dim_sites(SiteID),
    AvgBeanCost_USD_per_ton         REAL,
    FreightCost_USD_per_ton         REAL,
    OriginPremium_USD_per_ton       REAL,
    TotalSourcingCost_USD_per_ton   REAL,
    TotalSourcingCost_USD           REAL,
    PRIMARY KEY (Date, SiteID)
);

CREATE TABLE fact_sustainability_kpis (
    Date                         TEXT NOT NULL REFERENCES dim_calendar(Date),
    SiteID                       TEXT NOT NULL REFERENCES dim_sites(SiteID),
    CertifiedVolume_tons         REAL,
    PctCertified                 REAL,
    FarmersTrained_Cumulative    INTEGER,
    CO2_Intensity_tCO2e_per_ton  REAL,
    WaterUsage_m3_per_ton        REAL,
    PRIMARY KEY (Date, SiteID)
);

-- CostCategory in {SG&A, Factory Costs, Supply Chain Costs, Sustainability Costs}
-- Factory Costs absent pour les sites sans broyage (CMR-DLA, NGA-LAG).
CREATE TABLE fact_financials (
    Date          TEXT NOT NULL REFERENCES dim_calendar(Date),
    SiteID        TEXT NOT NULL REFERENCES dim_sites(SiteID),
    CostCategory  TEXT NOT NULL,
    Budget_USD    REAL,
    Actual_USD    REAL,   -- rempli seulement si Date <= Aout 2026
    Forecast_USD  REAL,   -- rempli seulement pour Sept-Dec 2026
    PRIMARY KEY (Date, SiteID, CostCategory)
);

-- ----------------------------------------------------------------------------
-- Faits trimestriels (actuals uniquement)
-- ----------------------------------------------------------------------------

CREATE TABLE fact_kpi_summary (
    Date                       TEXT NOT NULL REFERENCES dim_calendar(Date),
    FiscalYear                 TEXT NOT NULL,
    Quarter                    TEXT NOT NULL,
    SiteID                     TEXT NOT NULL REFERENCES dim_sites(SiteID),
    Revenue_USD_M              REAL,
    EBIT_USD_M                 REAL,
    EBIT_Margin_pct            REAL,
    WorkingCapital_USD_M       REAL,
    DirectProfit_USD_per_ton   REAL,
    ROIC_pct                   REAL,
    CashConversionCycle_days   REAL,
    PRIMARY KEY (Date, SiteID)
);

-- ----------------------------------------------------------------------------
-- Faits annuels — grain incompatible avec dim_calendar (pas de FK sur Date)
-- ----------------------------------------------------------------------------

CREATE TABLE fact_capex (
    CapexID              TEXT PRIMARY KEY,
    Year                 INTEGER NOT NULL,
    SiteID                TEXT NOT NULL REFERENCES dim_sites(SiteID),
    ProjectName          TEXT NOT NULL,
    Category             TEXT NOT NULL,   -- Expansion / Maintenance / Sustainability / Digitalization
    CapexRequested_USD   REAL,
    CapexApproved_USD    REAL,
    Status               TEXT NOT NULL,   -- Completed / Approved - In Progress / Approved - Not Started / Pending Approval / Rejected
    ExpectedCompletion   TEXT
);

CREATE TABLE fact_cost_benchmark (
    Year                       INTEGER NOT NULL,
    SiteID                     TEXT NOT NULL REFERENCES dim_sites(SiteID),
    CostCategory               TEXT NOT NULL,
    CostPerTon_USD             REAL,
    AfricaAvg_CostPerTon_USD   REAL,
    VsAfricaAvg_pct            REAL,
    PRIMARY KEY (Year, SiteID, CostCategory)
);

-- ----------------------------------------------------------------------------
-- Index utiles pour les requetes d'analyse (filtres frequents par site/periode)
-- ----------------------------------------------------------------------------

CREATE INDEX idx_fact_financials_site_cat ON fact_financials(SiteID, CostCategory);
CREATE INDEX idx_fact_capex_site_status   ON fact_capex(SiteID, Status);
CREATE INDEX idx_fact_kpi_summary_fy      ON fact_kpi_summary(FiscalYear, Quarter);
