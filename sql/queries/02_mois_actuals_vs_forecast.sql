-- Q2. Combien de mois d'actuals sont clotures a ce jour, et combien de mois
--     restent en forecast pour FY2026 ?
SELECT
    SUM(IsActualClosed) AS Mois_Actuals_Clotures_Total,
    SUM(CASE WHEN FiscalYear = 'FY2026' THEN IsForecastPeriod ELSE 0 END) AS Mois_Forecast_Restants_FY2026,
    MAX(CASE WHEN IsActualClosed = 1 THEN Date END) AS Dernier_Mois_Cloture
FROM dim_calendar;
