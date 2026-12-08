# Banking Customer RFM Segmentation & Revenue Analysis
An end-to-end data analytics pipeline that ingests banking transactions into **Oracle 11g XE**, computes quartile-based **RFM (Recency, Frequency, Monetary)** customer segments in **Python**, exposes a unified SQL reporting view, and visualizes segment revenue performance in **Power BI**.

## Project Architecture
~~~text
rfm-customer-segmentation/
├── 01_Data/
│   ├── Raw Data/                  # Original banking transaction dataset (2,512 txns, 495 accounts)
│   └── processed/            # Clean CSV snapshot exported from Oracle view (segment_revenue.csv)
├── 02_SQL/
│   ├── create_bank_transactions.sql
│   ├── segment_revenue.sql
│   └── create_view.sql       # Unified Oracle view (V_SEGMENT_REVENUE)
├── 03_Power BI/
│   └── rfm_customer_segmentation.pbix
├── 04_Python/
│   ├── check_data.py
│   ├── explore_txns.py
│   ├── load_data.py
│   ├── rfm_preview.py
│   ├── segment_preview.py
│   ├── save_segments.py
│   ├── segment_revenue.py
│   └── export_view_csv.py
├── Screenshots/
└── README.md
~~~

## Tech Stack
* **Database:** Oracle Database 11g Express Edition (`BANK_TRANSACTIONS`, `CUSTOMER_SEGMENTS`, `V_SEGMENT_REVENUE`)
* **Data Processing & RFM Modeling:** Python 3.14 (`pandas`, `oracledb`)
* **Visualization & DAX:** Power BI Desktop

## RFM Segmentation Logic
495 unique customer accounts (across 2,512 transactions) were scored on a **1–4 quartile scale** for Recency, Frequency, and Monetary value, then grouped into five actionable banking segments:

| Segment | Score Criteria | Description | Total Volume |
| :--- | :--- | :--- | ---: |
| **Champions** | High R, F, M (444 / top quartiles) | Recent, frequent, and high-value accounts | 295,804.28 |
| **Loyal High-Value** | High F & M | Consistent, high-spend customers | 148,808.63 |
| **Recent / Growing** | High R (recent activity) | Newer or recently active accounts with growth potential | 131,429.77 |
| **Low Engagement** | Low R, F, M | Infrequent, lower-volume accounts | 107,749.94 |
| **At Risk High-Value** | Low R, High F/M | Historically high-value accounts showing declining recency | 63,762.95 |

## Key Business Insights
* **Top-Segment Concentration:** **Champions** generate **~39.6%** (`295.80K`) of total transaction volume (`747.56K`), making retention programs critical for protecting core revenue.
* **Retention Opportunity:** **At Risk High-Value** accounts represent **`63.76K`** in historical volume across 138 transactions—an immediate target for proactive re-engagement campaigns.
* **Debit Dominance:** Across every customer segment, **Debit** transactions account for the majority of volume compared to **Credit** transactions.

## How to Run
1. **Oracle Schema:** Execute the DDL scripts in `02_SQL/` to create `BANK_TRANSACTIONS` and `CUSTOMER_SEGMENTS`.
2. **Data Ingestion & RFM Scoring:** Run `py -3.14 04_Python/load_data.py` followed by `py -3.14 04_Python/save_segments.py` to compute RFM scores and populate `CUSTOMER_SEGMENTS`.
3. **Reporting View & Export:** Run `02_SQL/create_view.sql` to build `V_SEGMENT_REVENUE`, then run `py -3.14 04_Python/export_view_csv.py` to generate `01_Data/processed/segment_revenue.csv`.
4. **Dashboard:** Open `03_PowerBI/rfm_customer_segmentation.pbix` in Power BI Desktop to explore interactive segment and channel filters.