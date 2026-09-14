-- Q8. Quelles categories de cout affichent le plus grand depassement
--     budgetaire (Actual vs Budget), et sur quels sites ?
-- Comparaison sur les memes mois (Actual et Budget renseignes en parallele),
-- donc base de comparaison coherente (pas de prorata artificiel).
SELECT
    s.SiteID,
    s.SiteName,
    f.CostCategory,
    ROUND(SUM(f.Actual_USD), 0) AS Total_Actual_USD,
    ROUND(SUM(f.Budget_USD), 0) AS Total_Budget_USD,
    ROUND(SUM(f.Actual_USD) - SUM(f.Budget_USD), 0) AS Variance_USD,
    ROUND((SUM(f.Actual_USD) - SUM(f.Budget_USD)) * 100.0 / SUM(f.Budget_USD), 1) AS Variance_pct
FROM fact_financials f
JOIN dim_sites s ON s.SiteID = f.SiteID
WHERE f.Actual_USD IS NOT NULL
GROUP BY s.SiteID, s.SiteName, f.CostCategory
ORDER BY Variance_pct DESC;
