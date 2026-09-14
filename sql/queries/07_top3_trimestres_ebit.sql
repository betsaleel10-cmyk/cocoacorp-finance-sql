-- Q7. Identifiez les 3 meilleurs trimestres (site x trimestre) en termes
--     d'EBIT.
SELECT
    s.SiteID,
    s.SiteName,
    k.FiscalYear,
    k.Quarter,
    k.EBIT_USD_M
FROM fact_kpi_summary k
JOIN dim_sites s ON s.SiteID = k.SiteID
ORDER BY k.EBIT_USD_M DESC
LIMIT 3;
