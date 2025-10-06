from pydantic import BaseModel
from typing import Optional

class ClientProfile(BaseModel):
    business_name: str
    business_purpose: str
    client_name: str
    business_address: str
    zip_code: str

    class Config:
        json_schema_extra = {
            "example": {
                "business_name": "DeLorean Wines",
                "business_purpose": "we design exotic wines using cutting-edge fermentation systems",
                "client_name": "Tara Smith",
                "business_address": "123 Maple St, Arlington VA 21215",
                "zip_code": "21215"
            }
        }

class FinancialData(BaseModel):
    monthly_electric_bill: float
    quarterly_usage_kwh: Optional[float] = None

class ActionPlan(BaseModel):
    recommendations: list[str]
    estimated_savings: Optional[float] = None
    grant_opportunities: list[str]
    next_steps: list[str]