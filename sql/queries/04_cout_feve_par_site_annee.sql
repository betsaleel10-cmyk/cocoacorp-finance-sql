-- Q4. Quel est le cout moyen de la feve de cacao par tonne, par site et par
--     annee ?
SELECT
    s.SiteID,
    s.SiteName,
    c.Year,
    ROUND(AVG(f.AvgBeanCost_USD_per_ton), 2) AS Avg_Bean_Cost_USD_per_ton
FROM fact_sourcing_costs f
JOIN dim_sites s    ON s.SiteID = f.SiteID
JOIN dim_calendar c ON c.Date = f.Date
GROUP BY s.SiteID, s.SiteName, c.Year
ORDER BY s.SiteID, c.Year;
