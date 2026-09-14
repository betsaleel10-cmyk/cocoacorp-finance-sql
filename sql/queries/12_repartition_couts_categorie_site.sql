-- Q12. Quelle est la repartition des couts realises par categorie et par
--      site ?
SELECT
    s.SiteID,
    s.SiteName,
    f.CostCategory,
    ROUND(SUM(f.Actual_USD), 0) AS Total_Actual_USD
FROM fact_financials f
JOIN dim_sites s ON s.SiteID = f.SiteID
WHERE f.Actual_USD IS NOT NULL
GROUP BY s.SiteID, s.SiteName, f.CostCategory
ORDER BY s.SiteID, Total_Actual_USD DESC;
