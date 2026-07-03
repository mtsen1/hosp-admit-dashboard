import duckdb
import os
import time

# Configuration
OUTPUT_FILE = 'summary_metrics.csv'
ANCHOR_DATE = '2026-07-03'
DATA_DIR = 'data/hosp'

# Clean up previous runs
if os.path.exists(OUTPUT_FILE):
    os.remove(OUTPUT_FILE)

print("Initializing DuckDB Local Engine...")
start_time = time.time()

# Spin up the transient, in-memory database instance
conn = duckdb.connect(database=':memory:')

print("Staging data & applying clinical exclusions in-flight...")

# 1. THE IN-FLIGHT STAGING LAYER & EXCLUSION PROTOCOL
# Streams the raw compressed files, casts timestamps, and aggressively filters non-target encounters
conn.execute(f"""
    CREATE TEMP TABLE clean_admissions AS 
    SELECT 
        subject_id, 
        hadm_id, 
        CAST(admittime AS TIMESTAMP) AS admittime, 
        CAST(dischtime AS TIMESTAMP) AS dischtime,
        admission_type,
        discharge_location
    FROM read_csv_auto('{DATA_DIR}/admissions.csv.gz')
    WHERE admission_type IN ('URGENT', 'EMERGENCY', 'TRAUMA')
      AND discharge_location NOT IN ('DIED', 'HOSPICE');
""")

conn.execute(f"""
    CREATE TEMP TABLE clean_patients AS 
    SELECT subject_id, gender, anchor_age 
    FROM read_csv_auto('{DATA_DIR}/patients.csv.gz');
""")

print("Computing chronological lead/lag windows (30-day readmissions)...")

# 2. SEQUENTIAL LEAD/LAG LOGIC
# Sorts patient history chronologically and evaluates the gap between N-1 discharge and N admission
conn.execute("""
    CREATE TEMP TABLE retention_lag AS
    SELECT 
        subject_id,
        hadm_id,
        admittime,
        dischtime,
        LAG(dischtime) OVER (PARTITION BY subject_id ORDER BY admittime) AS prev_dischtime,
        date_diff('day', prev_dischtime, admittime) AS days_to_readmit,
        CASE 
            WHEN date_diff('day', prev_dischtime, admittime) <= 30 THEN 1 
            ELSE 0 
        END AS readmit_30_flag
    FROM clean_admissions;
""")

print("Grouping RFM clusters and static cohorts...")

# 3. RFM CLUSTERING & COHORT INCEPTION
# Rolls the encounter-level data up to the patient-level for longitudinal segmentation
conn.execute(f"""
    CREATE TEMP TABLE utilization_rfm AS
    SELECT 
        subject_id,
        date_diff('day', MAX(dischtime), CAST('{ANCHOR_DATE}' AS TIMESTAMP)) AS recency,
        COUNT(DISTINCT hadm_id) AS frequency,
        SUM(date_diff('day', admittime, dischtime)) AS intensity,
        DATE_TRUNC('month', MIN(dischtime)) AS cohort_month
    FROM clean_admissions
    GROUP BY subject_id;
""")

print("Compiling final matrix and exporting to CSV...")

# 4. FINAL AGGREGATION & NTILE SCORING
# Joins the tables, calculates the Top 20% Super-Utilizers via NTILE, and dumps to CSV
final_aggregation_query = """
    SELECT 
        r.hadm_id,
        r.subject_id,
        r.admittime,
        r.dischtime,
        r.days_to_readmit,
        r.readmit_30_flag,
        p.gender,
        p.anchor_age,
        u.cohort_month,
        u.recency,
        u.frequency,
        u.intensity,
        NTILE(5) OVER (ORDER BY u.frequency DESC, u.intensity DESC) AS utilizer_quintile
    FROM retention_lag r
    JOIN clean_patients p ON r.subject_id = p.subject_id
    JOIN utilization_rfm u ON r.subject_id = u.subject_id
"""

# Execute the final join and export directly to a flat file for Tableau
conn.execute(f"COPY ({final_aggregation_query}) TO '{OUTPUT_FILE}' (HEADER, DELIMITER ',')")

end_time = time.time()
print(f"Success! Processed MIMIC-IV in {round(end_time - start_time, 2)} seconds.")
print(f"Output ready: '{OUTPUT_FILE}'")