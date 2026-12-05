from __future__ import annotations

from typing import Literal

DOMAIN_TEMPLATES: dict[Literal["finance", "sales", "health"], dict] = {
    "finance": {
        "titles": [
            "Quarterly Operating Margin & Expense Breakdown",
            "Regional Capital Allocation vs. Return",
            "FY Portfolio Cash Flow by Business Unit",
            "Net Revenue Retention Across Segments",
            "Debt-to-EBITDA & Liquidity Performance",
        ],
        "subtitles": [
            "Consolidated GAAP figures, audited quarterly ledger",
            "Internal treasury dashboard snapshot (USD)",
            "Rolling 8-quarter corporate finance review",
        ],
        "y_labels": [
            ("Operating Revenue", "$M"),
            ("Free Cash Flow", "$M"),
            ("Net Profit", "$M"),
            ("Capital Expenditure", "$M"),
        ],
        "y2_labels": [
            ("Operating Margin", "%"),
            ("Default Rate", "%"),
            ("Cost Ratio", "%"),
        ],
        "x_label_cat": "Business Unit",
        "x_label_time": "Fiscal Period",
        "x_label_scatter": "Risk Exposure Score",
        "categories_cat": [
            "Cloud Infra",
            "Payments",
            "Wealth Mgmt",
            "Lending",
            "Treasury",
            "Advisory",
            "FX Desk",
            "Custody",
        ],
        "series_names": [
            "North America",
            "EMEA",
            "APAC",
            "LATAM",
            "Enterprise",
            "Mid-Market",
            "SMB",
            "Public Sector",
        ],
    },
    "sales": {
        "titles": [
            "Monthly Pipeline Conversion by Channel",
            "Annual Recurring Revenue (ARR) Trajectory",
            "Product Line Units Sold vs. Discount Rate",
            "Territory Quota Attainment Overview",
            "Customer Acquisition by Funnel Stage",
        ],
        "subtitles": [
            "CRM pipeline snapshot, closed-won bookings",
            "Commercial operations weekly executive view",
            "Global revenue operations benchmark",
        ],
        "y_labels": [
            ("Bookings", "$K"),
            ("ARR", "$M"),
            ("Deals Closed", "deals"),
            ("Pipeline Value", "$K"),
        ],
        "y2_labels": [
            ("Win Rate", "%"),
            ("Avg Discount", "%"),
            ("Churn Rate", "%"),
        ],
        "x_label_cat": "Sales Channel",
        "x_label_time": "Quarter",
        "x_label_scatter": "Lead Response Time (hrs)",
        "categories_cat": [
            "Direct",
            "Partner",
            "Self-Serve",
            "Outbound",
            "Inbound",
            "Marketplace",
            "Reseller",
            "OEM",
        ],
        "series_names": [
            "Alpha Suite",
            "Beta Core",
            "Gamma Pro",
            "Delta Cloud",
            "Epsilon Edge",
            "Zeta Analytics",
            "Eta Shield",
            "Theta Sync",
        ],
    },
    "health": {
        "titles": [
            "Hospital Readmission & Bed Utilization",
            "Clinical Trial Enrollment by Cohort",
            "Outpatient Visit Volume by Department",
            "Vaccination Coverage vs. Incidence Rate",
            "Diagnostic Turnaround & Throughput",
        ],
        "subtitles": [
            "De-identified regional health network metrics",
            "Quarterly clinical operations & quality report",
            "Public health surveillance summary",
        ],
        "y_labels": [
            ("Patient Visits", "k"),
            ("Admissions", "cases"),
            ("Procedures", "count"),
            ("Screened Cohort", "patients"),
        ],
        "y2_labels": [
            ("Readmission Rate", "%"),
            ("Occupancy Rate", "%"),
            ("Mortality Index", "%"),
        ],
        "x_label_cat": "Department",
        "x_label_time": "Month",
        "x_label_scatter": "Staffing Ratio (per 10 beds)",
        "categories_cat": [
            "Cardiology",
            "Oncology",
            "Neurology",
            "Pediatrics",
            "Orthopedics",
            "Emergency",
            "Radiology",
            "Primary Care",
        ],
        "series_names": [
            "Metro General",
            "Northside Clinic",
            "Valley Care",
            "Harbor Med",
            "Summit Health",
            "Oakridge",
            "Riverside",
            "Central ICU",
        ],
    },
}

TIME_CATEGORIES_Q = ["Q1 '24", "Q2 '24", "Q3 '24", "Q4 '24", "Q1 '25", "Q2 '25", "Q3 '25", "Q4 '25"]
TIME_CATEGORIES_M = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug"]
