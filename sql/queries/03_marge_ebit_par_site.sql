-- Q3. Quels sites ont la marge EBIT moyenne la plus elevee et la plus faible ?
SELECT
    s.SiteID,
    s.SiteName,
    ROUND(AVG(k.EBIT_Margin_pct) * 100, 2) AS Avg_EBIT_Margin_pct
FROM fact_kpi_summary k
JOIN dim_sites s ON s.SiteID = k.SiteID
GROUP BY s.SiteID, s.SiteName
ORDER BY Avg_EBIT_Margin_pct DESC;
