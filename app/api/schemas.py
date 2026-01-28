from datetime import date
from typing import List, Optional
from pydantic import BaseModel

class PerformanceMetric(BaseModel):
    date: Optional[date]
    impressions: int
    clicks: int
    spend: float
    conversions: float
    conversion_value: float
    
    # Calculated fields can be added here or computed in the service
    cpc: Optional[float] = 0.0
    roas: Optional[float] = 0.0

    class Config:
        from_attributes = True

class PlatformPerformance(PerformanceMetric):
    platform_name: str

class CampaignPerformance(PerformanceMetric):
    campaign_name: str
    campaign_status: str
    platform_name: str

class DashboardSummary(BaseModel):
    total_spend: float
    total_impressions: int
    total_clicks: int
    total_conversions: float
    total_conversion_value: float
    average_cpc: float
    average_roas: float
