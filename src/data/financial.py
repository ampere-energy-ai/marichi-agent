import random
from datetime import datetime, timedelta
from typing import Dict, List

def generate_mock_financial_data(business_name: str = "DeLorean Wines") -> Dict:
    """Generate mock financial data for demo purposes"""

    # Generate quarterly electric bills with summer spike
    base_monthly = 450  # Base monthly electric bill
    quarters = []

    # Q1: Winter (lower usage)
    q1_bills = [base_monthly * 0.8, base_monthly * 0.9, base_monthly * 0.85]
    quarters.append({"quarter": "Q1 2024", "months": ["Jan", "Feb", "Mar"], "bills": q1_bills})

    # Q2: Spring (moderate usage)
    q2_bills = [base_monthly * 0.95, base_monthly * 1.1, base_monthly * 1.3]
    quarters.append({"quarter": "Q2 2024", "months": ["Apr", "May", "Jun"], "bills": q2_bills})

    # Q3: Summer (high usage due to fermentation cooling)
    q3_bills = [base_monthly * 1.8, base_monthly * 2.1, base_monthly * 1.9]  # Summer spike
    quarters.append({"quarter": "Q3 2024", "months": ["Jul", "Aug", "Sep"], "bills": q3_bills})

    # Q4: Fall (returning to normal)
    q4_bills = [base_monthly * 1.2, base_monthly * 1.0, base_monthly * 0.9]
    quarters.append({"quarter": "Q4 2024", "months": ["Oct", "Nov", "Dec"], "bills": q4_bills})

    # Equipment info
    equipment = {
        "fermentation_tanks": 4,
        "cooling_systems": 2,
        "age_years": 8,
        "efficiency_rating": "Standard (Non-Energy Star)"
    }

    return {
        "business_name": business_name,
        "quarterly_data": quarters,
        "equipment": equipment,
        "annual_total": sum(sum(q["bills"]) for q in quarters),
        "peak_month": "August",
        "peak_bill": max(q3_bills)
    }

MOCK_FINANCIAL_DATA = generate_mock_financial_data()