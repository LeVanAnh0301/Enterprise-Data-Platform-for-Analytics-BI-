import logging
import datetime
from app.core.database import SessionLocal
from app.etl.extract.facebook_connector import FacebookAdsConnector
from app.etl.extract.google_connector import GoogleAdsConnector
from app.etl.transform.transformer import DataTransformer
from app.etl.load.loader import DataLoader

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def run_etl_pipeline():
    logger.info("Starting ETL Pipeline...")
    
    # Date Range (e.g., yesterday)
    today = datetime.date.today()
    # For testing, let's just use today or a fixed range
    # start_date = today - datetime.timedelta(days=1)
    # end_date = today
    
    # Using specific dates matching our mock data
    start_date = datetime.date(2024, 6, 1)
    end_date = datetime.date(2024, 6, 1)

    db = SessionLocal()
    try:
        transformer = DataTransformer()
        loader = DataLoader(db)
        
        # --- FACEBOOK ---
        logger.info("1. Processing Facebook Ads...")
        fb_connector = FacebookAdsConnector()
        fb_raw = fb_connector.get_campaigns(start_date, end_date)
        fb_clean = transformer.normalize_facebook_data(fb_raw)
        loader.load_data(fb_clean)

        # --- GOOGLE ---
        logger.info("2. Processing Google Ads...")
        google_connector = GoogleAdsConnector()
        google_raw = google_connector.get_campaign_performance(start_date, end_date)
        google_clean = transformer.normalize_google_data(google_raw)
        loader.load_data(google_clean)

    except Exception as e:
        logger.error(f"ETL Pipeline Failed: {e}")
    finally:
        db.close()
    
    logger.info("ETL Pipeline completed successfully.")

if __name__ == "__main__":
    run_etl_pipeline()
