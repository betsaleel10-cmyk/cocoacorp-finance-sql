-- Q15. Generez un tableau resume avec les KPIs cles (Revenue, EBIT, Marge
--      EBIT, ROIC, cout moyen de la feve) par site et par annee fiscale.
SELECT
    s.SiteID,
    s.SiteName,
    k.FiscalYear,
    ROUND(SUM(k.Revenue_USD_M), 2)         AS Revenue_USD_M,
    ROUND(SUM(k.EBIT_USD_M), 2)            AS EBIT_USD_M,
    ROUND(AVG(k.EBIT_Margin_pct) * 100, 2) AS Avg_EBIT_Margin_pct,
    ROUND(AVG(k.ROIC_pct) * 100, 2)        AS Avg_ROIC_pct,
    ROUND(AVG(src.AvgBeanCost_USD_per_ton), 1) AS Avg_Bean_Cost_USD_per_ton
FROM fact_kpi_summary k
JOIN dim_sites s ON s.SiteID = k.SiteID
LEFT JOIN fact_sourcing_costs src
    ON src.SiteID = k.SiteID
   AND strftime('%Y', src.Date) = substr(k.FiscalYear, 3, 4)
GROUP BY s.SiteID, s.SiteName, k.FiscalYear
ORDER BY s.SiteID, k.FiscalYear;
