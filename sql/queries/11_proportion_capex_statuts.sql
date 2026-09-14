-- Q11. Quelle proportion du CAPEX total demande a ete approuvee, rejetee ou
--      reste en attente ?
SELECT
    ROUND(SUM(CapexRequested_USD), 0) AS Total_Requested_USD,
    ROUND(SUM(CapexApproved_USD), 0)  AS Total_Approved_USD,
    ROUND(SUM(CapexApproved_USD) * 100.0 / SUM(CapexRequested_USD), 1) AS Pct_Approved,
    ROUND(SUM(CASE WHEN Status = 'Pending Approval' THEN CapexRequested_USD ELSE 0 END) * 100.0 / SUM(CapexRequested_USD), 1) AS Pct_Pending,
    ROUND(SUM(CASE WHEN Status = 'Rejected' THEN CapexRequested_USD ELSE 0 END) * 100.0 / SUM(CapexRequested_USD), 1) AS Pct_Rejected
FROM fact_capex;
