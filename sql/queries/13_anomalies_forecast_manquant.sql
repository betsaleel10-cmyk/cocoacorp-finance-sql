-- Q13. Quels sites n'ont pas encore de Forecast renseigne pour un mois de la
--      fenetre Sept-Dec 2026 (controle qualite des donnees) ?
SELECT
    c.Date,
    s.SiteID,
    s.SiteName,
    f.CostCategory,
    f.Budget_USD,
    f.Actual_USD,
    f.Forecast_USD
FROM fact_financials f
JOIN dim_calendar c ON c.Date = f.Date
JOIN dim_sites s    ON s.SiteID = f.SiteID
WHERE c.IsForecastPeriod = 1
  AND f.Forecast_USD IS NULL;
-- Un resultat vide confirme qu'il n'y a aucune anomalie de saisie du forecast.
