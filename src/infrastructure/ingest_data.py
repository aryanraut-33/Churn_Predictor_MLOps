import pandas as pd
import sqlalchemy
from sqlalchemy.orm import sessionmaker
from database import User, Subscription, Event, init_db # Import from our local file
import uuid
import random
from datetime import datetime, timedelta
import logging

# Setup Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# IBM Telco Dataset URL (Public Mirror)
DATASET_URL = "https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv"
DB_URL = "postgresql://ml_user:ml_password@localhost:5433/churn_db"  # Port 5433 per docker-compose

def download_and_load_data():
    logging.info("Downloading dataset...")
    df = pd.read_csv(DATASET_URL)
    
    # Data Cleaning: Convert TotalCharges to numeric, coerce errors to NaN
    df['TotalCharges'] = pd.to_numeric(df['TotalCharges'], errors='coerce')
    df['TotalCharges'] = df['TotalCharges'].fillna(0)
    
    logging.info(f"Dataset downloaded. Shape: {df.shape}")
    return df

def seed_database(df, engine):
    Session = sessionmaker(bind=engine)
    session = Session()
    
    try:
        logging.info("Starting database seeding...")
        
        # Phase 1: Insert all Users FIRST
        logging.info("Inserting users...")
        for _, row in df.iterrows():
            user = User(
                user_id=row['customerID'],
                gender=row['gender'],
                senior_citizen=int(row['SeniorCitizen']),
                partner=row['Partner'],
                dependents=row['Dependents'],
                tenure=int(row['tenure'])
            )
            session.add(user)
        
        # Flush users to DB so FK constraint is satisfied
        session.flush()
        logging.info("Users inserted.")
        
        # Phase 2: Insert Subscriptions (requires users to exist)
        logging.info("Inserting subscriptions...")
        for _, row in df.iterrows():
            sub = Subscription(
                user_id=row['customerID'],
                contract=row['Contract'],
                paperless_billing=row['PaperlessBilling'],
                payment_method=row['PaymentMethod'],
                monthly_charges=float(row['MonthlyCharges']),
                total_charges=float(row['TotalCharges']),
                churn=row['Churn']
            )
            session.add(sub)
        
        session.commit()
        logging.info("Users and subscriptions committed.")
        
        # Phase 2: Insert Events (requires users to exist for FK constraint)
        logging.info("Inserting events...")
        for _, row in df.iterrows():
            num_events = int(row['tenure']) * random.randint(1, 2) 
            num_events = min(num_events, 50)
            
            for _ in range(num_events):
                event = Event(
                    user_id=row['customerID'],
                    event_type='login',
                    timestamp=datetime.now(tz=None) - timedelta(days=random.randint(0, 365))
                )
                session.add(event)
                
        session.commit()
        logging.info("Database seeding completed successfully.")
        
    except Exception as e:
        session.rollback()
        logging.error(f"Error seeding database: {e}")
    finally:
        session.close()

if __name__ == "__main__":
    # Initialize DB (Create tables if not exist)
    engine = init_db(DB_URL)
    
    # Download and Parse
    df_raw = download_and_load_data()
    
    # Populate DB
    seed_database(df_raw, engine)