from typing import List, Dict, Any
from datetime import datetime

class DataTransformer:
    def normalize_facebook_data(self, raw_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Transform raw Facebook data into a unified format.
        """
        normalized = []
        for item in raw_data:
            # Extract common fields
            # Note: In a real app, 'date' might be nested or need parsing
            metrics = item.get("metrics", {})
            
            clean_record = {
                "platform_name": "facebook",
                "external_campaign_id": item.get("external_campaign_id"),
                "campaign_name": item.get("campaign_name"),
                "campaign_status": item.get("status"),
                
                # For ads, we might need a separate call or list, 
                # but let's assume granular data for now or fill defaults
                "external_ad_id": "N/A", # Simplified for campaign-level data
                "ad_name": "Aggregated Campaign Data",
                
                "date": datetime.strptime(metrics.get("date"), "%Y-%m-%d").date(),
                "impressions": metrics.get("impressions", 0),
                "clicks": metrics.get("clicks", 0),
                "spend": float(metrics.get("spend", 0.0)),
                "conversions": float(metrics.get("conversions", 0.0)),
                # "conversion_value" might be missing in some raw feeds
                "conversion_value": 0.0 
            }
            normalized.append(clean_record)
        return normalized

    def normalize_google_data(self, raw_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Transform raw Google Ads data into a unified format.
        Note: Google Ads normally provides costs in 'micros' (millionths).
        """
        normalized = []
        for item in raw_data:
            metrics = item.get("metrics", {})
            
            # KPI conversions
            cost_micros = metrics.get("cost_micros", 0)
            spend = cost_micros / 1_000_000.0
            
            clean_record = {
                "platform_name": "google",
                "external_campaign_id": item.get("external_campaign_id"),
                "campaign_name": item.get("campaign_name"),
                "campaign_status": item.get("status"),
                
                "external_ad_id": "N/A",
                "ad_name": "Aggregated Campaign Data",
                
                "date": datetime.strptime(metrics.get("date"), "%Y-%m-%d").date(),
                "impressions": metrics.get("impressions", 0),
                "clicks": metrics.get("clicks", 0),
                "spend": spend, # Converted to standard currency
                "conversions": float(metrics.get("conversions", 0.0)),
                "conversion_value": 0.0
            }
            normalized.append(clean_record)
        return normalized
