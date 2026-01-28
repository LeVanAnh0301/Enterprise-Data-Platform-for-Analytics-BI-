from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert
from datetime import date
from typing import List, Dict, Any
import logging

from app.api.models.marketing_models import Platform, Campaign, Ad, DailyPerformance

logger = logging.getLogger(__name__)

class DataLoader:
    def __init__(self, db: Session):
        self.db = db

    def _get_or_create_platform(self, name: str) -> Platform:
        """
        Get platform ID by name, or create if not exists.
        Using simple check first.
        """
        platform = self.db.query(Platform).filter(Platform.name == name).first()
        if not platform:
            platform = Platform(name=name, description=f"{name.capitalize()} Ads Platform")
            self.db.add(platform)
            self.db.commit()
            self.db.refresh(platform)
        return platform

    def _get_or_create_campaign(self, platform_id: int, data: Dict[str, Any]) -> Campaign:
        """
        Upsert Campaign dimension.
        """
        filters = {
            "platform_id": platform_id,
            "external_campaign_id": data["external_campaign_id"]
        }
        campaign = self.db.query(Campaign).filter_by(**filters).first()
        
        if not campaign:
            campaign = Campaign(
                platform_id=platform_id,
                external_campaign_id=data["external_campaign_id"],
                campaign_name=data["campaign_name"],
                campaign_status=data["campaign_status"]
            )
            self.db.add(campaign)
            self.db.commit()
            self.db.refresh(campaign)
        else:
            # Update mutable fields if changed
            if campaign.campaign_name != data["campaign_name"] or campaign.campaign_status != data["campaign_status"]:
                 campaign.campaign_name = data["campaign_name"]
                 campaign.campaign_status = data["campaign_status"]
                 self.db.commit()
        
        return campaign

    def _get_or_create_ad(self, campaign_id: int, data: Dict[str, Any]) -> Ad:
        """
        Upsert Ad dimension.
        """
        filters = {
            "campaign_id": campaign_id,
            "external_ad_id": data["external_ad_id"]
        }
        ad = self.db.query(Ad).filter_by(**filters).first()

        if not ad:
            ad = Ad(
                campaign_id=campaign_id,
                external_ad_id=data["external_ad_id"],
                ad_name=data["ad_name"]
            )
            self.db.add(ad)
            self.db.commit()
            self.db.refresh(ad)
        
        return ad

    def load_data(self, normalized_data: List[Dict[str, Any]]):
        """
        Main load function. 
        Iterates through data, resolves dimensions, and inserts facts.
        """
        logger.info(f"Loading {len(normalized_data)} records into Data Warehouse...")
        
        for record in normalized_data:
            try:
                # 1. Resolve Dimensions
                platform = self._get_or_create_platform(record["platform_name"])
                campaign = self._get_or_create_campaign(platform.id, record)
                ad = self._get_or_create_ad(campaign.id, record)

                # 2. Upsert Fact (DailyPerformance)
                # We want to overwrite if data for this day/ad already exists
                # In basic SQLAlchemy, we can just query & update or insert.
                
                perf_filters = {
                    "date": record["date"],
                    "ad_id": ad.id,
                    "campaign_id": campaign.id,
                    "platform_id": platform.id
                }
                
                perf = self.db.query(DailyPerformance).filter_by(**perf_filters).first()
                if not perf:
                    perf = DailyPerformance(
                        **perf_filters,
                        impressions=record["impressions"],
                        clicks=record["clicks"],
                        spend=record["spend"],
                        conversions=record["conversions"],
                        conversion_value=record["conversion_value"]
                    )
                    self.db.add(perf)
                else:
                    # Update metrics
                    perf.impressions = record["impressions"]
                    perf.clicks = record["clicks"]
                    perf.spend = record["spend"]
                    perf.conversions = record["conversions"]
                    perf.conversion_value = record["conversion_value"]
                
                self.db.commit()

            except Exception as e:
                logger.error(f"Failed to load record {record}: {e}")
                self.db.rollback()
        
        logger.info("Data Load Cycle Completed.")
