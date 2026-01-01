import mlflow
import sqlalchemy
from database import init_db  # Use relative import when running from same directory

def verify_setup():
    print("--- System Verification ---")
    
    # 1. Check DB
    try:
        db_url = "postgresql://ml_user:ml_password@localhost:5433/churn_db"  # Port 5433 per docker-compose
        engine = init_db(db_url)
        print("✅ PostgreSQL: Connected and Schema Created.")
    except Exception as e:
        print(f"❌ PostgreSQL: Connection Failed. {e}")

    # 2. Check MLflow
    try:
        mlflow.set_tracking_uri("http://localhost:5002")  # Port 5002 per docker-compose
        # Create a test experiment
        mlflow.set_experiment("System_Check")
        with mlflow.start_run():
            mlflow.log_param("status", "working")
        print("✅ MLflow: Tracking Server Reachable & Logged Test Run.")
    except Exception as e:
        print(f"❌ MLflow: Tracking Server Unreachable. {e}")

if __name__ == "__main__":
    verify_setup()