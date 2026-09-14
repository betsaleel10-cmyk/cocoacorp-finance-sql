-- Q14. Segmentez les trimestres (site x trimestre) par niveau de performance
--      EBIT : faible / moyen / eleve (via la vue enrichie, terciles NTILE(3)).
SELECT
    SiteID,
    SiteName,
    FiscalYear,
    Quarter,
    EBIT_USD_M,
    EBIT_Performance_Segment
FROM vw_kpi_performance_segment
ORDER BY EBIT_USD_M DESC;
