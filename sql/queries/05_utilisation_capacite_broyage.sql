-- Q5. Quels sites utilisent le mieux leur capacite de broyage (volume broye
--     vs capacite de reference BaseGrindingCapacity_ktpa) ?
SELECT
    SiteID,
    SiteName,
    Year,
    BaseGrindingCapacity_ktpa,
    Grinding_Volume_kt,
    Capacity_Utilization_pct
FROM vw_grinding_utilization
ORDER BY Year, Capacity_Utilization_pct DESC;
