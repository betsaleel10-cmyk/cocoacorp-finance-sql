-- Q6. Classez les sites par ROIC trimestriel moyen, du plus eleve au plus
--     faible.
SELECT
    s.SiteID,
    s.SiteName,
    ROUND(AVG(k.ROIC_pct) * 100, 2) AS Avg_ROIC_pct
FROM fact_kpi_summary k
JOIN dim_sites s ON s.SiteID = k.SiteID
GROUP BY s.SiteID, s.SiteName
ORDER BY Avg_ROIC_pct DESC;
