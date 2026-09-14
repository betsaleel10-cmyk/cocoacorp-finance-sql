-- ============================================================================
-- Vues enrichies — dataset dérivé pour l'analyse Finance Barry Callebaut Africa
-- Livrable "Dataset enrichi" : ajoute les colonnes dérivées demandées.
--   - Variance Budget vs Actual (et vs estimation fin d'année)  -> vw_financials_variance
--   - Utilisation de la capacité de broyage                     -> vw_grinding_utilization
--   - Segmentation de performance EBIT (Faible/Moyen/Élevé)     -> vw_kpi_performance_segment
-- Le "coût par tonne" existe déjà en colonne brute dans fact_sourcing_costs
-- et fact_cost_benchmark : pas de vue dédiée nécessaire pour ce point.
-- ============================================================================

DROP VIEW IF EXISTS vw_financials_variance;
CREATE VIEW vw_financials_variance AS
SELECT
    f.Date,
    f.SiteID,
    s.SiteName,
    f.CostCategory,
    f.Budget_USD,
    f.Actual_USD,
    f.Forecast_USD,
    ROUND(f.Actual_USD - f.Budget_USD, 2) AS Variance_Actual_vs_Budget_USD,
    ROUND((f.Actual_USD - f.Budget_USD) * 100.0 / NULLIF(f.Budget_USD, 0), 2)
        AS Variance_Actual_vs_Budget_pct,
    ROUND(COALESCE(f.Actual_USD, 0) + COALESCE(f.Forecast_USD, 0) - f.Budget_USD, 2)
        AS Variance_FullYearEstimate_vs_Budget_USD
FROM fact_financials f
JOIN dim_sites s ON s.SiteID = f.SiteID;

DROP VIEW IF EXISTS vw_grinding_utilization;
CREATE VIEW vw_grinding_utilization AS
SELECT
    s.SiteID,
    s.SiteName,
    c.Year,
    s.BaseGrindingCapacity_ktpa,
    ROUND(SUM(p.Grinding_tons) / 1000.0, 2) AS Grinding_Volume_kt,
    ROUND((SUM(p.Grinding_tons) / 1000.0) * 100.0 / NULLIF(s.BaseGrindingCapacity_ktpa, 0), 1)
        AS Capacity_Utilization_pct
FROM fact_production_kpis p
JOIN dim_sites s ON s.SiteID = p.SiteID
JOIN dim_calendar c ON c.Date = p.Date
WHERE s.HasGrinding = 1
GROUP BY s.SiteID, s.SiteName, c.Year, s.BaseGrindingCapacity_ktpa;

DROP VIEW IF EXISTS vw_kpi_performance_segment;
CREATE VIEW vw_kpi_performance_segment AS
WITH ranked AS (
    SELECT
        s.SiteID,
        s.SiteName,
        k.FiscalYear,
        k.Quarter,
        k.EBIT_USD_M,
        k.EBIT_Margin_pct,
        k.ROIC_pct,
        NTILE(3) OVER (ORDER BY k.EBIT_USD_M) AS EBIT_Tercile
    FROM fact_kpi_summary k
    JOIN dim_sites s ON s.SiteID = k.SiteID
)
SELECT
    *,
    CASE EBIT_Tercile
        WHEN 1 THEN 'Faible'
        WHEN 2 THEN 'Moyen'
        WHEN 3 THEN 'Élevé'
    END AS EBIT_Performance_Segment
FROM ranked;
