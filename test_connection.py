from sqlalchemy import create_engine
from urllib.parse import quote_plus
from config.db_config import *

encoded_password = quote_plus(DB_PASSWORD)

engine = create_engine(
    f"mysql+pymysql://{DB_USER}:{encoded_password}@{DB_HOST}:{DB_PORT}/{DB_DATABASE}"
)

try:
    with engine.connect() as conn:
        print("=" * 40)
        print("Connected to MySQL Successfully!")
        print("Database :", DB_DATABASE)
        print("=" * 40)

except Exception as e:
    print("Connection Failed!")
    print(e)