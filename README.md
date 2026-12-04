
# Northstar Retail – AWS Data Engineering Pipeline

An end-to-end batch data engineering project that processes retail sales data using Python and AWS services. The pipeline validates incoming CSV files, detects duplicate records/files, quarantines invalid files, generates branch-level sales summaries, and makes the processed data available for SQL analytics and visualization.

## Project Overview

Northstar Retail processes sales data from three branches:

- North
- South
- East

The project implements a batch ETL workflow using Amazon S3, Amazon EC2, Python, AWS Glue Data Catalog, Amazon Athena, and Streamlit.

## Architecture

```text
Retail CSV Files
       |
       v
Amazon S3 – Incoming
       |
       v
Amazon EC2 – Python Pipeline
       |
       +----------------------+
       |                      |
       v                      v
Validation              Duplicate Detection
       |                      |
       +----------+-----------+
                  |
          Valid / Invalid
                  |
          +-------+-------+
          |               |
          v               v
     S3 Processed     S3 Quarantine
          |
          v
   Glue Data Catalog
          |
          v
       Athena
          |
          v
   Streamlit Dashboard

Supporting Services:
IAM | CloudWatch | SNS | CloudTrail | Cron
```

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Data processing and validation |
| Amazon S3 | Cloud data storage |
| Amazon EC2 | Pipeline execution |
| AWS IAM | Access control |
| AWS Glue Data Catalog | Table metadata management |
| Amazon Athena | SQL analytics |
| Amazon CloudWatch | Monitoring and alarms |
| Amazon SNS | Notifications |
| AWS CloudTrail | Audit logging |
| Streamlit | Interactive dashboard |
| Pandas | Data manipulation |
| Plotly | Data visualization |
| Linux Cron | Scheduled execution |

## Project Structure

```text
northstar-retail-data-pipeline/
│
├── data/
│   ├── north_2026-11-10.csv
│   ├── south_2026-11-10.csv
│   ├── east_2026-11-10.csv
│   └── invalid_test.csv
│
├── scripts/
│   ├── main.py
│   ├── validate.py
│   └── process.py
│
├── output/
│   └── branch_summary.csv
│
├── images/
│   └── dashboard.png
│
├── reports/
│   └── Northstar_Retail_Dashboard.pdf
│
├── dashboard.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Pipeline Workflow

### 1. Data Ingestion – Bronze Layer

- Reads incoming CSV files from Amazon S3.
- Downloads source files to the EC2 processing environment.
- Preserves source data in the incoming storage area.

### 2. Data Validation – Silver Layer

The validation script checks:

- CSV column headers.
- Missing or empty values.
- Date format.
- Positive order quantities.
- Valid unit prices.
- Branch and date consistency.

### 3. Duplicate Detection

- Uses SHA-256 hashing.
- Identifies previously processed files.
- Maintains local processing state.
- Skips already processed files.

### 4. Invalid Data Handling

- Rejects invalid CSV files.
- Moves invalid files to the quarantine area.
- Avoids repeatedly uploading already quarantined files.

### 5. Data Transformation – Gold Layer

- Processes valid retail sales data.
- Calculates order counts.
- Calculates units sold.
- Calculates total revenue.
- Generates a branch-level summary CSV.

### 6. Analytics

The processed data is catalogued in AWS Glue Data Catalog and queried using Amazon Athena.

### 7. Visualization

A Streamlit dashboard displays:

- Total revenue.
- Total orders.
- Units sold.
- Number of branches.
- Branch-wise revenue.
- Revenue contribution.
- Orders versus units sold.

## Sample Business Results

The original sample dataset contains the following results:

| Branch | Orders | Units Sold | Revenue |
|---|---:|---:|---:|
| North | 3 | 10 | 85,500 |
| South | 3 | 7 | 66,000 |
| East | 3 | 9 | 17,000 |
| Total | 9 | 26 | 168,500 |

## Athena Analytics

Example query to calculate overall business performance:

```sql
SELECT
    SUM(OrderCount) AS TotalOrders,
    SUM(UnitsSold) AS TotalUnitsSold,
    SUM(TotalRevenue) AS TotalRevenue
FROM northstar_retail_db.branch_summary
WHERE Branch <> 'TOTAL';
```

Example query to compare branch revenue:

```sql
SELECT
    Branch,
    TotalRevenue
FROM northstar_retail_db.branch_summary
WHERE Branch <> 'TOTAL'
ORDER BY TotalRevenue DESC;
```

## Installation and Execution

### Prerequisites

- Python 3.9 or later
- AWS account
- AWS CLI
- Configured IAM permissions
- Access to the project S3 bucket

### 1. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd northstar-retail
```

### 2. Create a Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure AWS Access

Use an appropriately permissioned IAM role when running on EC2.

For local development, configure AWS credentials using a secure method such as an AWS CLI profile.

Do not commit AWS credentials or private keys.

### 5. Run the Pipeline

```bash
python scripts/main.py
```

### 6. Run the Dashboard

```bash
streamlit run dashboard.py
```

## Automation and Monitoring

- Linux Cron is configured to schedule the pipeline daily at 8:00 AM IST.
- CloudWatch alarm monitors the configured pipeline failure metric.
- SNS is configured as the notification target.
- CloudTrail is configured to record selected management and S3 data events.

## Testing

The project includes checks for:

- Valid CSV files.
- Invalid CSV headers.
- Duplicate file detection.
- Previously quarantined files.
- Processed output generation.
- Athena SQL queries.

## Current Implementation Notes

- The Glue Data Catalog table was created manually because crawler creation was unsuccessful in this environment.
- CloudTrail S3 write-event selectors are configured; end-to-end event verification remains pending.
- The daily cron schedule is configured; a scheduled execution should be verified separately.
- The Streamlit dashboard currently reads the locally generated CSV output rather than querying Athena directly.

## Future Improvements

- Implement incremental data processing.
- Add automated unit and integration tests.
- Connect Streamlit directly to Athena.
- Improve pipeline failure handling and notifications.
- Add automated deployment and CI/CD.
- Verify CloudTrail data-event delivery end to end.

## Author

Developed as an AWS Data Engineering portfolio project.

**Project:** Northstar Retail – AWS Batch Data Pipeline

## Dashboard Preview

![Northstar Retail Dashboard](images/dashboard.png)
## Dashboard Report (PDF)

You can view or download the complete Northstar Retail Dashboard report here:

[View Northstar Retail Dashboard PDF](reports/Northstar_Retail_Dashboard.pdf)
