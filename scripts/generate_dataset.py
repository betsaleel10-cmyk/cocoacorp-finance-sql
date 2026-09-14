"""
Generates a fictional Finance dataset modeled on the Barry Callebaut Group
"Finance Data Analyst Africa" role: production/grinding KPIs, sourcing costs,
sustainability KPIs, monthly closing financials (actual/budget/forecast),
CAPEX, quarterly profitability KPIs and cost benchmarking across African sites.

All company names, sites, numbers and figures are entirely fictional and are
built only from the public job description to practice FP&A / data analysis
skills (Excel, Power Query, Power BI, VBA). This is NOT real Barry Callebaut
data.

Run:  python scripts/generate_dataset.py
"""

import numpy as np
import pandas as pd
from pathlib import Path

RNG = np.random.default_rng(42)

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
DATA_DIR.mkdir(exist_ok=True)

# ---------------------------------------------------------------------------
# 1. Reference data
# ---------------------------------------------------------------------------

SITES = pd.DataFrame([
    {"SiteID": "CIV-ABJ", "SiteName": "Abidjan Grinding & Export",  "Country": "Cote d'Ivoire", "Region": "West Africa", "SiteType": "Grinding & Export", "Division": "Global Cocoa Africa", "HasGrinding": True,  "BaseGrindingCapacity_ktpa": 220},
    {"SiteID": "CIV-SPY", "SiteName": "San Pedro Grinding",         "Country": "Cote d'Ivoire", "Region": "West Africa", "SiteType": "Grinding",           "Division": "Global Cocoa Africa", "HasGrinding": True,  "BaseGrindingCapacity_ktpa": 150},
    {"SiteID": "GHA-TEM", "SiteName": "Tema Grinding & Export",     "Country": "Ghana",         "Region": "West Africa", "SiteType": "Grinding & Export", "Division": "Global Cocoa Africa", "HasGrinding": True,  "BaseGrindingCapacity_ktpa": 180},
    {"SiteID": "CMR-DLA", "SiteName": "Douala Sourcing Hub",        "Country": "Cameroon",      "Region": "Central Africa", "SiteType": "Sourcing",        "Division": "Global Cocoa Africa", "HasGrinding": False, "BaseGrindingCapacity_ktpa": 0},
    {"SiteID": "NGA-LAG", "SiteName": "Lagos Export Entity",        "Country": "Nigeria",       "Region": "West Africa", "SiteType": "Sourcing & Export", "Division": "Global Cocoa Africa", "HasGrinding": False, "BaseGrindingCapacity_ktpa": 0},
])
SITES.to_csv(DATA_DIR / "01_dim_sites.csv", index=False)

# Monthly calendar: Jan-2023 -> Aug-2026 = Actuals available (closed)
#                   FY2026 Budget fixed for all of 2026
#                   Sep-2026 -> Dec-2026 = latest Forecast (re-forecast) only
ACTUAL_END = pd.Timestamp("2026-08-31")
CAL_START = pd.Timestamp("2023-01-01")
CAL_END = pd.Timestamp("2026-12-31")

months = pd.date_range(CAL_START, CAL_END, freq="MS")
calendar = pd.DataFrame({"Date": months})
calendar["Year"] = calendar["Date"].dt.year
calendar["Month"] = calendar["Date"].dt.month
calendar["MonthName"] = calendar["Date"].dt.strftime("%b")
calendar["Quarter"] = "Q" + calendar["Date"].dt.quarter.astype(str)
calendar["FiscalYear"] = "FY" + calendar["Year"].astype(str)
calendar["IsActualClosed"] = calendar["Date"] <= ACTUAL_END
calendar["IsForecastPeriod"] = (calendar["Date"] > ACTUAL_END) & (calendar["Year"] == 2026)
calendar.to_csv(DATA_DIR / "02_dim_calendar.csv", index=False)

# ---------------------------------------------------------------------------
# 2. Cocoa bean cost curve (fictional, inspired by the real 2023-2024 cocoa
#    price rally so variance analysis on the dataset feels realistic)
# ---------------------------------------------------------------------------

def bean_cost_curve(date):
    """Fictional USD/ton cocoa bean cost trajectory."""
    t = (date.year - 2023) * 12 + (date.month - 1)
    if t <= 12:          # 2023: 2600 -> 4200
        base = 2600 + (4200 - 2600) * (t / 12)
    elif t <= 20:         # early-mid 2024: spike to ~10,200
        base = 4200 + (10200 - 4200) * ((t - 12) / 8)
    elif t <= 30:         # late 2024 - 2025: cool down to ~6,000
        base = 10200 - (10200 - 6000) * ((t - 20) / 10)
    else:                 # 2026: stabilizing ~5,200-5,800
        base = 6000 - (6000 - 5400) * min((t - 30) / 12, 1)
    return base

# ---------------------------------------------------------------------------
# 3. Production & sourcing KPIs (monthly, actuals only through Aug-2026)
# ---------------------------------------------------------------------------

prod_rows = []
sourcing_rows = []
sustain_rows = []

cumulative_farmers = {sid: RNG.integers(8000, 15000) for sid in SITES["SiteID"]}

for _, site in SITES.iterrows():
    sid = site.SiteID
    base_capacity_kt = site.BaseGrindingCapacity_ktpa / 12  # kt/month
    for date in months:
        if date > ACTUAL_END:
            break  # production KPIs reported only for closed actuals
        seasonality = 1 + 0.08 * np.sin(2 * np.pi * (date.month / 12))
        noise = RNG.normal(1, 0.04)
        bean_cost = bean_cost_curve(date) * RNG.normal(1, 0.03)

        # high bean cost years => slightly lower purchase/grinding volume
        price_effect = 1 - max(0, (bean_cost - 4500) / 4500) * 0.15

        purchases = 0
        grinding = 0
        if site.HasGrinding:
            grinding = max(0, base_capacity_kt * seasonality * noise * price_effect)
            purchases = grinding * RNG.normal(1.02, 0.02)
        else:
            purchases = base_capacity_kt if base_capacity_kt > 0 else RNG.normal(9, 1.5) * seasonality * price_effect

        sales = grinding * RNG.normal(0.97, 0.03) if site.HasGrinding else purchases * RNG.normal(0.98, 0.02)
        opening_stock = RNG.normal(0.4, 0.05) * max(purchases, 1)
        closing_stock = max(0, opening_stock + purchases - sales - (grinding if site.HasGrinding else 0) * 0)
        yield_pct = RNG.normal(0.985, 0.006) if site.HasGrinding else np.nan

        prod_rows.append({
            "Date": date, "SiteID": sid,
            "Purchases_tons": round(purchases * 1000, 0),
            "Grinding_tons": round(grinding * 1000, 0) if site.HasGrinding else 0,
            "Sales_tons": round(sales * 1000, 0),
            "ClosingStock_tons": round(closing_stock * 1000, 0),
            "Yield_pct": round(yield_pct, 4) if site.HasGrinding else None,
        })

        freight = RNG.normal(180, 20) + max(0, (bean_cost - 4500)) * 0.01
        premium = RNG.normal(120, 15) * (1 + 0.2 * np.sin(date.month))
        total_per_ton = bean_cost + freight + premium
        sourcing_rows.append({
            "Date": date, "SiteID": sid,
            "AvgBeanCost_USD_per_ton": round(bean_cost, 1),
            "FreightCost_USD_per_ton": round(freight, 1),
            "OriginPremium_USD_per_ton": round(premium, 1),
            "TotalSourcingCost_USD_per_ton": round(total_per_ton, 1),
            "TotalSourcingCost_USD": round(total_per_ton * purchases * 1000, 0),
        })

        # Sustainability trending upward over time (certification programs ramp-up)
        t = (date.year - 2023) * 12 + (date.month - 1)
        pct_certified = min(0.95, 0.58 + t * 0.0075 + RNG.normal(0, 0.01))
        cumulative_farmers[sid] += RNG.integers(20, 90)
        co2_intensity = max(0.15, 0.32 - t * 0.002 + RNG.normal(0, 0.01))  # tCO2e/ton, improving
        water_intensity = max(2.0, 3.4 - t * 0.015 + RNG.normal(0, 0.05))  # m3/ton, improving

        sustain_rows.append({
            "Date": date, "SiteID": sid,
            "CertifiedVolume_tons": round(pct_certified * purchases * 1000, 0),
            "PctCertified": round(pct_certified, 4),
            "FarmersTrained_Cumulative": cumulative_farmers[sid],
            "CO2_Intensity_tCO2e_per_ton": round(co2_intensity, 3),
            "WaterUsage_m3_per_ton": round(water_intensity, 2),
        })

fact_production = pd.DataFrame(prod_rows)
fact_production.to_csv(DATA_DIR / "03_fact_production_kpis.csv", index=False)

fact_sourcing = pd.DataFrame(sourcing_rows)
fact_sourcing.to_csv(DATA_DIR / "04_fact_sourcing_costs.csv", index=False)

fact_sustainability = pd.DataFrame(sustain_rows)
fact_sustainability.to_csv(DATA_DIR / "05_fact_sustainability_kpis.csv", index=False)

# ---------------------------------------------------------------------------
# 4. Monthly closing financials: Actual / Budget / Forecast by cost category
# ---------------------------------------------------------------------------

COST_CATEGORIES = {
    "SG&A": {"CIV-ABJ": 480_000, "CIV-SPY": 260_000, "GHA-TEM": 410_000, "CMR-DLA": 140_000, "NGA-LAG": 160_000},
    "Factory Costs": {"CIV-ABJ": 1_650_000, "CIV-SPY": 1_120_000, "GHA-TEM": 1_380_000, "CMR-DLA": 0, "NGA-LAG": 0},
    "Supply Chain Costs": {"CIV-ABJ": 520_000, "CIV-SPY": 340_000, "GHA-TEM": 470_000, "CMR-DLA": 210_000, "NGA-LAG": 230_000},
    "Sustainability Costs": {"CIV-ABJ": 190_000, "CIV-SPY": 130_000, "GHA-TEM": 170_000, "CMR-DLA": 95_000, "NGA-LAG": 60_000},
}

fin_rows = []
for _, site in SITES.iterrows():
    sid = site.SiteID
    for category, base_by_site in COST_CATEGORIES.items():
        base = base_by_site[sid]
        if base == 0:
            continue
        for date in months:
            year = date.year
            seasonality = 1 + 0.05 * np.sin(2 * np.pi * (date.month / 12) + 1)
            inflation = 1 + 0.035 * (year - 2023)  # ~3.5%/yr cost inflation baked into budget

            budget = base * inflation * seasonality

            actual, forecast = None, None
            if date <= ACTUAL_END:
                # variance driven partly by cocoa cost cycle (Factory/Supply chain feel it more)
                sensitivity = 1.3 if category in ("Factory Costs", "Supply Chain Costs") else 1.0
                cocoa_pressure = max(0, (bean_cost_curve(date) - 4500) / 4500) * 0.06 * sensitivity
                actual = budget * RNG.normal(1 + cocoa_pressure, 0.05)
            elif date.year == 2026:
                cocoa_pressure = max(0, (bean_cost_curve(date) - 4500) / 4500) * 0.05
                forecast = budget * RNG.normal(1 + cocoa_pressure, 0.03)

            fin_rows.append({
                "Date": date, "SiteID": sid, "CostCategory": category,
                "Budget_USD": round(budget, 0),
                "Actual_USD": round(actual, 0) if actual is not None else None,
                "Forecast_USD": round(forecast, 0) if forecast is not None else None,
            })

fact_financials = pd.DataFrame(fin_rows)
fact_financials.to_csv(DATA_DIR / "06_fact_financials_actual_budget_forecast.csv", index=False)

# ---------------------------------------------------------------------------
# 5. CAPEX pipeline
# ---------------------------------------------------------------------------

CAPEX_PROJECTS = [
    ("CIV-ABJ", 2023, "Grinding Line 3 Upgrade", "Expansion", 8_500_000),
    ("CIV-ABJ", 2024, "Solar Power Installation", "Sustainability", 3_200_000),
    ("CIV-ABJ", 2025, "SAP S/4HANA Rollout", "Digitalization", 1_400_000),
    ("CIV-ABJ", 2026, "Warehouse Expansion", "Expansion", 4_100_000),
    ("CIV-SPY", 2023, "Wastewater Treatment Plant", "Sustainability", 2_100_000),
    ("CIV-SPY", 2024, "Press Line Modernization", "Maintenance", 3_600_000),
    ("CIV-SPY", 2025, "Port Logistics Upgrade", "Expansion", 2_800_000),
    ("GHA-TEM", 2023, "Grinding Capacity Debottlenecking", "Expansion", 6_700_000),
    ("GHA-TEM", 2024, "Energy Efficiency Retrofit", "Sustainability", 1_900_000),
    ("GHA-TEM", 2025, "Automated Weighbridge & Silos", "Digitalization", 1_100_000),
    ("GHA-TEM", 2026, "Cocoa Butter Press Expansion", "Expansion", 5_400_000),
    ("CMR-DLA", 2024, "Sourcing Hub Digitalization", "Digitalization", 650_000),
    ("CMR-DLA", 2025, "Farmer Training Center", "Sustainability", 480_000),
    ("NGA-LAG", 2023, "Export Terminal Upgrade", "Expansion", 1_800_000),
    ("NGA-LAG", 2025, "Traceability Platform Rollout", "Digitalization", 900_000),
    ("NGA-LAG", 2026, "Quality Control Lab", "Maintenance", 650_000),
]

capex_rows = []
for i, (sid, year, name, cat, requested) in enumerate(CAPEX_PROJECTS, start=1):
    if year < 2026:
        status = RNG.choice(["Completed", "Approved - In Progress"], p=[0.7, 0.3])
        approved_ratio = RNG.normal(0.9, 0.08)
    else:
        status = RNG.choice(["Approved - Not Started", "Pending Approval"], p=[0.6, 0.4])
        approved_ratio = RNG.normal(0.85, 0.1) if status.startswith("Approved") else 0
    approved = max(0, requested * min(approved_ratio, 1))
    capex_rows.append({
        "CapexID": f"CX-{i:03d}", "Year": year, "SiteID": sid, "ProjectName": name,
        "Category": cat,
        "CapexRequested_USD": requested,
        "CapexApproved_USD": round(approved, 0),
        "Status": status,
        "ExpectedCompletion": f"{year + (1 if cat == 'Expansion' else 0)}-12-31",
    })

fact_capex = pd.DataFrame(capex_rows)
fact_capex.to_csv(DATA_DIR / "07_fact_capex.csv", index=False)

# ---------------------------------------------------------------------------
# 6. Quarterly profitability / balance-sheet KPIs (EBIT, ROIC, Working Capital...)
# ---------------------------------------------------------------------------

quarters = pd.date_range("2023-01-01", "2026-07-01", freq="QS")
quarters = [q for q in quarters if q <= ACTUAL_END]

kpi_rows = []
for _, site in SITES.iterrows():
    sid = site.SiteID
    revenue_base = {"CIV-ABJ": 210, "CIV-SPY": 140, "GHA-TEM": 175, "CMR-DLA": 60, "NGA-LAG": 70}[sid]  # $M/quarter base
    for q in quarters:
        bean_cost = bean_cost_curve(q)
        margin_pressure = max(0, (bean_cost - 4500) / 4500) * 0.4
        revenue = revenue_base * RNG.normal(1.05, 0.05) * (1 + (bean_cost - 2600) / 2600 * 0.15)
        ebit_margin = max(0.03, RNG.normal(0.11, 0.015) - margin_pressure * 0.05)
        ebit = revenue * ebit_margin
        working_capital = revenue * RNG.normal(0.35, 0.04) * (1 + margin_pressure * 0.3)
        direct_profit_per_ton = RNG.normal(260, 30) - margin_pressure * 150
        invested_capital = revenue * RNG.normal(1.6, 0.1)
        roic = (ebit * 4) / invested_capital  # annualized EBIT / invested capital
        cash_conversion_days = RNG.normal(75, 8) + margin_pressure * 20

        kpi_rows.append({
            "Date": q, "FiscalYear": f"FY{q.year}", "Quarter": f"Q{q.quarter}", "SiteID": sid,
            "Revenue_USD_M": round(revenue, 2),
            "EBIT_USD_M": round(ebit, 2),
            "EBIT_Margin_pct": round(ebit_margin, 4),
            "WorkingCapital_USD_M": round(working_capital, 2),
            "DirectProfit_USD_per_ton": round(direct_profit_per_ton, 1),
            "ROIC_pct": round(roic, 4),
            "CashConversionCycle_days": round(cash_conversion_days, 1),
        })

fact_kpi_summary = pd.DataFrame(kpi_rows)
fact_kpi_summary.to_csv(DATA_DIR / "08_fact_kpi_summary.csv", index=False)

# ---------------------------------------------------------------------------
# 7. Cost benchmark across sites (annual, USD per ton by cost category)
# ---------------------------------------------------------------------------

bench_rows = []
for year in [2023, 2024, 2025]:
    year_fin = fact_financials[fact_financials.Date.dt.year == year]
    year_prod = fact_production[fact_production.Date.dt.year == year]
    for category in COST_CATEGORIES:
        for _, site in SITES.iterrows():
            sid = site.SiteID
            cost = year_fin[(year_fin.SiteID == sid) & (year_fin.CostCategory == category)]["Actual_USD"].sum()
            volume = year_prod[year_prod.SiteID == sid]["Purchases_tons"].sum()
            if cost == 0 or volume == 0:
                continue
            bench_rows.append({
                "Year": year, "SiteID": sid, "CostCategory": category,
                "CostPerTon_USD": round(cost / volume, 2),
            })

benchmark = pd.DataFrame(bench_rows)
africa_avg = benchmark.groupby(["Year", "CostCategory"])["CostPerTon_USD"].transform("mean")
benchmark["AfricaAvg_CostPerTon_USD"] = africa_avg.round(2)
benchmark["VsAfricaAvg_pct"] = ((benchmark["CostPerTon_USD"] / africa_avg) - 1).round(4)
benchmark.to_csv(DATA_DIR / "09_fact_cost_benchmark.csv", index=False)

# ---------------------------------------------------------------------------
# 8. Combined Excel workbook (for Power Query / Power BI / Excel practice)
# ---------------------------------------------------------------------------

xlsx_path = DATA_DIR / "BarryCallebaut_Africa_FinanceDataset.xlsx"
with pd.ExcelWriter(xlsx_path, engine="openpyxl") as writer:
    SITES.to_excel(writer, sheet_name="dim_sites", index=False)
    calendar.to_excel(writer, sheet_name="dim_calendar", index=False)
    fact_production.to_excel(writer, sheet_name="fact_production_kpis", index=False)
    fact_sourcing.to_excel(writer, sheet_name="fact_sourcing_costs", index=False)
    fact_sustainability.to_excel(writer, sheet_name="fact_sustainability_kpis", index=False)
    fact_financials.to_excel(writer, sheet_name="fact_financials", index=False)
    fact_capex.to_excel(writer, sheet_name="fact_capex", index=False)
    fact_kpi_summary.to_excel(writer, sheet_name="fact_kpi_summary", index=False)
    benchmark.to_excel(writer, sheet_name="fact_cost_benchmark", index=False)

print("Dataset generated successfully in:", DATA_DIR)
for f in sorted(DATA_DIR.glob("*")):
    print(" -", f.name)
