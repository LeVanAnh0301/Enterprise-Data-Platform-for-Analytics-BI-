from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from datetime import date, timedelta

from app.core.database import get_db
from app.api.models.marketing_models import DailyPerformance, Platform, Campaign, Ad
from app.api import schemas

router = APIRouter()

@router.get("/summary", response_model=schemas.DashboardSummary)
def get_dashboard_summary(
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    db: Session = Depends(get_db)
):
    """
    Get aggregated performance metrics for a specific date range.
    """
    if not start_date:
        start_date = date.today() - timedelta(days=30)
    if not end_date:
        end_date = date.today()

    query = db.query(
        func.sum(DailyPerformance.spend).label("total_spend"),
        func.sum(DailyPerformance.impressions).label("total_impressions"),
        func.sum(DailyPerformance.clicks).label("total_clicks"),
        func.sum(DailyPerformance.conversions).label("total_conversions"),
        func.sum(DailyPerformance.conversion_value).label("total_conversion_value")
    ).filter(
        DailyPerformance.date >= start_date,
        DailyPerformance.date <= end_date
    )

    result = query.first()

    # Handle NULLs if no data found
    spend = result.total_spend or 0.0
    clicks = result.total_clicks or 0
    conv_value = result.total_conversion_value or 0.0

    # Calculate KPIs
    # Cost Per Click (CPC)
    cpc = spend / clicks if clicks > 0 else 0.0
    # Return on Ad Spend (ROAS)
    roas = conv_value / spend if spend > 0 else 0.0

    return {
        "total_spend": spend,
        "total_impressions": result.total_impressions or 0,
        "total_clicks": clicks,
        "total_conversions": result.total_conversions or 0.0,
        "total_conversion_value": conv_value,
        "average_cpc": round(cpc, 2),
        "average_roas": round(roas, 2)
    }

@router.get("/by-platform", response_model=List[schemas.PlatformPerformance])
def get_performance_by_platform(
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    db: Session = Depends(get_db)
):
    """
    Get performance breakdown by Marketing Platform (Google vs Facebook).
    """
    if not start_date:
        start_date = date.today() - timedelta(days=30)
    if not end_date:
        end_date = date.today()

    query = db.query(
        Platform.name.label("platform_name"),
        func.sum(DailyPerformance.spend).label("spend"),
        func.sum(DailyPerformance.impressions).label("impressions"),
        func.sum(DailyPerformance.clicks).label("clicks"),
        func.sum(DailyPerformance.conversions).label("conversions"),
        func.sum(DailyPerformance.conversion_value).label("conversion_value")
    ).join(
        Platform, DailyPerformance.platform_id == Platform.id
    ).filter(
        DailyPerformance.date >= start_date,
        DailyPerformance.date <= end_date
    ).group_by(
        Platform.name
    ).all()

    # Serialize and calculate derived metrics
    response = []
    for row in query:
        spend = row.spend or 0.0
        clicks = row.clicks or 0
        val = row.conversion_value or 0.0
        
        response.append({
            "platform_name": row.platform_name,
            "spend": spend,
            "impressions": row.impressions or 0,
            "clicks": clicks,
            "conversions": row.conversions or 0,
            "conversion_value": val,
            "cpc": round(spend / clicks, 2) if clicks > 0 else 0,
            "roas": round(val / spend, 2) if spend > 0 else 0,
            "date": None # Aggregated
        })
    
    return response

@router.get("/campaigns", response_model=List[schemas.CampaignPerformance])
def get_campaign_performance(
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    platform: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """
    Get performance breakdown by Campaign.
    """
    if not start_date:
        start_date = date.today() - timedelta(days=7)
    if not end_date:
        end_date = date.today()

    # Base Query
    q = db.query(
        Campaign.campaign_name,
        Campaign.campaign_status,
        Platform.name.label("platform_name"),
        func.sum(DailyPerformance.spend).label("spend"),
        func.sum(DailyPerformance.impressions).label("impressions"),
        func.sum(DailyPerformance.clicks).label("clicks"),
        func.sum(DailyPerformance.conversions).label("conversions"),
        func.sum(DailyPerformance.conversion_value).label("conversion_value")
    ).join(
        Campaign, DailyPerformance.campaign_id == Campaign.id
    ).join(
        Platform, DailyPerformance.platform_id == Platform.id
    ).filter(
        DailyPerformance.date >= start_date,
        DailyPerformance.date <= end_date
    )

    if platform:
        q = q.filter(Platform.name == platform)

    results = q.group_by(Campaign.id, Platform.id).all()

    response = []
    for row in results:
        spend = row.spend or 0.0
        clicks = row.clicks or 0
        val = row.conversion_value or 0.0
        
        response.append({
            "campaign_name": row.campaign_name,
            "campaign_status": row.campaign_status,
            "platform_name": row.platform_name,
            "spend": spend,
            "impressions": row.impressions or 0,
            "clicks": clicks,
            "conversions": row.conversions or 0,
            "conversion_value": val,
            "cpc": round(spend / clicks, 2) if clicks > 0 else 0,
            "roas": round(val / spend, 2) if spend > 0 else 0,
            "date": None 
        })

    return response
