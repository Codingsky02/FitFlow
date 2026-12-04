
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from config.settings import DB_URL

if not DB_URL:
    raise ValueError("DB_URL is missing. Check your .env file.")

url = make_url(DB_URL)

# Ensure PyMySQL is used
if url.drivername == "mysql":
    url = url.set(drivername="mysql+pymysql")

# Remove unsupported ssl_mode query parameter
if "ssl_mode" in url.query:
    query = dict(url.query)
    query.pop("ssl_mode")
    url = url.set(query=query)

engine = create_engine(
    url,
    pool_pre_ping=True,
    connect_args={
        "connect_timeout": 10,
        "ssl": {},
    },
)


def test_connection():
    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1"))
        print("TiDB connection successful!")
        print("Test result:", result.scalar())
