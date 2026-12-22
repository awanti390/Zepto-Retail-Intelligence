import os
from sqlalchemy import create_engine, URL
from dotenv import load_dotenv

load_dotenv()

url = URL.create(
    drivername="mysql+pymysql",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", 3306)),
    database=os.getenv("DB_NAME")
)

engine = create_engine(url, pool_pre_ping=True)

if __name__ == "__main__":
    try:
        with engine.connect() as connection:
            print("MySQL connected successfully!")

    except Exception as e:
        print("Connection failed:", e)

ai_url = URL.create(
    drivername="mysql+pymysql",
    username=os.getenv("AI_DB_USER"),
    password=os.getenv("AI_DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", 3306)),
    database=os.getenv("DB_NAME")
)

ai_engine = create_engine(
    ai_url,
    pool_pre_ping=True
)