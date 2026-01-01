import logging
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import declarative_base
from datetime import datetime

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

Base = declarative_base()

class User(Base):
    """Stores demographic and account metadata"""
    __tablename__ = 'users'
    user_id = Column(String, primary_key=True) # customerID
    gender = Column(String)
    senior_citizen = Column(Integer) # 0 or 1
    partner = Column(String) # Yes/No
    dependents = Column(String) # Yes/No
    tenure = Column(Integer) # Months with company
    created_at = Column(DateTime, default=datetime.utcnow)

class Subscription(Base):
    """Stores contract and payment details (The Target Variable lives here)"""
    __tablename__ = 'subscriptions'
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String, ForeignKey('users.user_id'))
    contract = Column(String) # Month-to-month, One year, etc.
    paperless_billing = Column(String)
    payment_method = Column(String)
    monthly_charges = Column(Float)
    total_charges = Column(Float)
    churn = Column(String) # Target: Yes/No
    
class Event(Base):
    """Stores granular user activity (Simulated for this project)"""
    __tablename__ = 'events'
    event_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String, ForeignKey('users.user_id'))
    event_type = Column(String) # e.g., 'login', 'dashboard_view'
    timestamp = Column(DateTime, default=datetime.utcnow)

def init_db(connection_string: str):
    """Initializes the database schema"""
    try:
        engine = create_engine(connection_string)
        Base.metadata.create_all(engine)
        logger.info("Successfully initialized database tables.")
        return engine
    except Exception as e:
        logger.error(f"Error initializing database: {e}")
        raise