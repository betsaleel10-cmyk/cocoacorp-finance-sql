-- Q9. Calculez la progression du taux de certification durable (% Certified)
--     par site depuis 2023.
SELECT
    s.SiteID,
    s.SiteName,
    c.Year,
    ROUND(AVG(sus.PctCertified) * 100, 2) AS Avg_PctCertified
FROM fact_sustainability_kpis sus
JOIN dim_sites s    ON s.SiteID = sus.SiteID
JOIN dim_calendar c ON c.Date = sus.Date
GROUP BY s.SiteID, s.SiteName, c.Year
ORDER BY s.SiteID, c.Year;
