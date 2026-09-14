-- Q10. Quels sites concentrent le plus de projets CAPEX approuves, et pour
--      quel montant ?
SELECT
    s.SiteID,
    s.SiteName,
    COUNT(*) AS Nb_Projets_Approuves,
    ROUND(SUM(cx.CapexApproved_USD), 0) AS Total_Capex_Approuve_USD
FROM fact_capex cx
JOIN dim_sites s ON s.SiteID = cx.SiteID
WHERE cx.CapexApproved_USD > 0
GROUP BY s.SiteID, s.SiteName
ORDER BY Total_Capex_Approuve_USD DESC;
