import pandas as pd
import sqlalchemy
import os
import logging

logging.basicConfig(level=logging.INFO)

DB_URL = "postgresql://ml_user:ml_password@localhost:5433/churn_db"  # Port 5433 per docker-compose

def extract_and_process():
    logging.info("Connecting to Database...")
    engine = sqlalchemy.create_engine(DB_URL)
    
    # 1. SQL Query to join tables and aggregate events
    # This is the "E" (Extract) and part of "T" (Transform) in ETL
    query = """
    SELECT 
        u.user_id, 
        u.gender, 
        u.senior_citizen, 
        u.partner, 
        u.dependents, 
        u.tenure,
        s.contract, 
        s.paperless_billing, 
        s.payment_method, 
        s.monthly_charges, 
        s.total_charges, 
        s.churn,
        COUNT(e.event_id) as total_logins
    FROM users u
    JOIN subscriptions s ON u.user_id = s.user_id
    LEFT JOIN events e ON u.user_id = e.user_id
    GROUP BY u.user_id, s.id
    """
    
    logging.info("Executing Query...")
    df = pd.read_sql(query, engine)
    
    # 2. Feature Engineering in Python (The rest of "T")
    # Avoid division by zero
    df['avg_logins_per_month'] = df['total_logins'] / df['tenure']
    df['avg_logins_per_month'] = df['avg_logins_per_month'].fillna(0)
    
    # Convert Target to Binary (1 for Yes, 0 for No)
    df['churn'] = df['churn'].apply(lambda x: 1 if x == 'Yes' else 0)
    
    # 3. Save to Parquet (Load)
    os.makedirs("data/processed", exist_ok=True)
    output_path = "data/processed/telco_churn.parquet"
    df.to_parquet(output_path, index=False)
    
    logging.info(f"ETL Complete. Data saved to {output_path}. Shape: {df.shape}")

if __name__ == "__main__":
    extract_and_process()