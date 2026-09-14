-- Q1. Quel est le chiffre d'affaires total et l'EBIT total sur la derniere
--     annee fiscale cloturee (12 mois d'actuals disponibles) ?
SELECT
    FiscalYear,
    ROUND(SUM(Revenue_USD_M), 2) AS Total_Revenue_USD_M,
    ROUND(SUM(EBIT_USD_M), 2)    AS Total_EBIT_USD_M
FROM fact_kpi_summary
WHERE FiscalYear = (
    SELECT FiscalYear
    FROM dim_calendar
    GROUP BY FiscalYear
    HAVING SUM(IsActualClosed) = COUNT(*)
    ORDER BY FiscalYear DESC
    LIMIT 1
)
GROUP BY FiscalYear;
