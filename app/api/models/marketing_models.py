from sqlalchemy import Column, Integer, String, Float, Date, DateTime, ForeignKey, Text, UniqueConstraint
from sqlalchemy.sql import func
from app.core.database import Base

class Platform(Base):
    """
    Lookup table for platforms (Facebook, Google, TikTok, etc.)
    """
    __tablename__ = "dim_platforms"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False) # e.g., 'facebook', 'google'
    description = Column(String, nullable=True)

class Campaign(Base):
    """
    Dimension table for Campaigns.
    Stores attributes like campaign name, type, status.
    """
    __tablename__ = "dim_campaigns"

    id = Column(Integer, primary_key=True, index=True)
    platform_id = Column(Integer, ForeignKey("dim_platforms.id"), nullable=False)
    external_campaign_id = Column(String, nullable=False) # ID from the source platform
    campaign_name = Column(String, nullable=False)
    campaign_status = Column(String, nullable=True) # e.g., ACTIVE, PAUSED
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)
    
    # Ensure unique combination of platform and external ID
    __table_args__ = (UniqueConstraint('platform_id', 'external_campaign_id', name='uq_platform_campaign'),)

class Ad(Base):
    """
    Dimension table for Ads/Creatives.
    """
    __tablename__ = "dim_ads"

    id = Column(Integer, primary_key=True, index=True)
    campaign_id = Column(Integer, ForeignKey("dim_campaigns.id"), nullable=False)
    external_ad_id = Column(String, nullable=False)
    ad_name = Column(String, nullable=True)
    ad_creative_url = Column(Text, nullable=True)
    
    __table_args__ = (UniqueConstraint('campaign_id', 'external_ad_id', name='uq_campaign_ad'),)

class DailyPerformance(Base):
    """
    Fact table for daily aggregated performance metrics.
    Unified schema for all platforms.
    """
    __tablename__ = "fact_daily_performance"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, nullable=False, index=True)
    
    # Dimensions
    platform_id = Column(Integer, ForeignKey("dim_platforms.id"), nullable=False)
    campaign_id = Column(Integer, ForeignKey("dim_campaigns.id"), nullable=False)
    ad_id = Column(Integer, ForeignKey("dim_ads.id"), nullable=True)
    
    # Metrics (Standardized)
    impressions = Column(Integer, default=0)
    clicks = Column(Integer, default=0)
    spend = Column(Float, default=0.0) # Standardized to base currency (e.g., USD)
    conversions = Column(Float, default=0.0)
    conversion_value = Column(Float, default=0.0)
    
    # Calculated Metrics (Optional to store, or calculate on fly)
    # cpc = Column(Float, nullable=True) 
    # ctr = Column(Float, nullable=True)
    # roas = Column(Float, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Constraints to prevent duplicate data for the same day/ad
    __table_args__ = (UniqueConstraint('date', 'ad_id', 'campaign_id', 'platform_id', name='uq_daily_perf'),)
