# Feature Specification: centralized Digital Marketing Data Platform

## 1. Executive Summary
The goal is to build a centralized Data Platform for the Digital Marketing domain. This platform will serve as the single source of truth for marketing performance, enabling cross-channel analytics, automated reporting, and data-driven decision-making.

The system will ingest data from various marketing platforms (Facebook Ads, Google Ads, TikTok Ads, etc.), process and transform this data into a unified schema, store it in a Data Warehouse, expose it via RESTful APIs for internal applications, and visualize key metrics via Power BI dashboards.

## 2. High-Level Architecture
**Flow**: `Data Sources` -> `Ingestion Layer` -> `Data Warehouse (Raw)` -> `Transformation (ETL)` -> `Data Warehouse (Gold)` -> `API Layer` & `BI Layer`

## 3. Detailed Functional Requirements

### 3.1. Data Collection (Ingestion Layer)
**Objective**: Automate the extraction of data from external marketing platforms.

*   **Supported Data Sources**:
    *   **Google Ads**: Campaigns, AdGroups, Ads, Keywords, Search Terms (Metrics: Impressions, Clicks, Cost, Conversions).
    *   **Meta Ads (Facebook/Instagram)**: Campaigns, AdSets, Ads (Metrics: Impressions, Clicks, Spend, Reach, Frequency, Actions).
    *   **TikTok Ads**: Campaign basic performance.
    *   **Google Analytics 4 (GA4)**: Traffic acquisition, user behavior, conversions.
    *   **CRM (Optional)**: Hubspot/Salesforce for lead quality matching.
*   **Ingestion Frequency**:
    *   **Batch**: Daily dump (e.g., at 01:00 AM) for historical accuracy.
    *   **Near Real-time**: Hourly updates for intraday budget monitoring (optional, high priority).
*   **Mechanism**:
    *   Use Python scripts accessing official APIs.
    *   Handle API rate limits and pagination.
    *   Support incremental loading (fetch only new/modified data) vs. full refresh.

### 3.2. Data Processing & Transformation (ETL)
**Objective**: Clean, harmonize, and model data for analysis.

*   **Data Cleaning**:
    *   Standardize currency (convert all to USD or VND).
    *   Standardize date formats (UTC).
    *   Handle missing or null values.
*   **Transformation Logic**:
    *   **Unified Schema**: Map specific platform metrics to a common schema (e.g., `fb_spend`, `google_cost` -> `total_spend`).
    *   **Attribution Modeling**: Join ad spend data with GA4/CRM conversion data using UTM parameters or Click IDs (GCLID, FBCLID).
    *   **Calculated Metrics**: Pre-calculate ROAS (Return on Ad Spend), CPC (Cost Per Click), CTR (Click-Through Rate), CPA (Cost Per Acquisition).
*   **Orchestration**:
    *   Use a workflow orchestrator (e.g., Airflow, Prefect, or simple Cron) to schedule tasks.

### 3.3. Data Storage (Data Warehouse)
**Objective**: Secure and scalable storage for raw and processed data.

*   **Architecture Layers**:
    *   **Staging/Raw Layer**: Data exactly as received from APIs (JSON/CSV blobs).
    *   **Core/Silver Layer**: Cleaned, deduped tables structured by source.
    *   **Mart/Gold Layer**: Aggregated business-ready tables (e.g., `fact_daily_marketing_performance`).
*   **Technology**: PostgreSQL (recommended for start) or BigQuery/Snowflake.

### 3.4. API Integration (FastAPI)
**Objective**: Programmatic access to processed data for other internal apps or custom frontends.

*   **Framework**: FastAPI (Python).
*   **Core Endpoints**:
    *   `GET /api/v1/performance/summary`: Aggregate metrics by date range.
    *   `GET /api/v1/performance/by-channel`: Breakdown by channel (FB, Google, etc.).
    *   `GET /api/v1/campaigns/{campaign_id}`: Detailed drill-down.
*   **Features**:
    *   **Swagger UI**: Auto-generated documentation.
    *   **Filtering/Pagination**: filter by `date`, `campaign_name`, `channel`.
    *   **Authentication**: API Key or OAuth2 Middleware.

### 3.5. Visualization (Power BI)
**Objective**: Interactive dashboards for stakeholders (CMO, Marketing Managers).

*   **Dashboard 1: Executive Overview**:
    *   Total Spend vs. Revenue (ROAS).
    *   MoM (Month-over-Month) Growth.
    *   Top Performing Channels.
*   **Dashboard 2: Channel Deep-Dive**:
    *   Ad Creative performance ranking.
    *   Keyword performance (for Google Ads).
    *   Audience insights.
*   **Data Connectivity**: Direct Query or Import mode from the Data Warehouse.

## 4. Technical Stack Recommendations
*   **Language**: Python 3.10+
*   **API**: FastAPI, Uvicorn, Pydantic
*   **Database**: PostgreSQL
*   **ETL Tools**: Pandas (for transformation), SQLAlchemy (ORM)
*   **Scheduling**: Linux Cron or Prefect
*   **BI Tool**: Microsoft Power BI Desktop/Service

## 5. Implementation Roadmap (Phased)
1.  **Phase 1 (Setup)**: Initial repo setup, Database design, API wrapper for Google Ads & Facebook Ads.
2.  **Phase 2 (ETL)**: Build ingestion pipelines, store raw data, normalize into a Fact Table.
3.  **Phase 3 (API)**: Build FastAPI endpoints to serve the unified data.
4.  **Phase 4 (BI)**: Connect Power BI to DB and build the Executive Dashboard.
