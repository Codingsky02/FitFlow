from pathlib import Path
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker
import os
from config.settings import DB_URL, BASE_DIR


# ============================================================
# DATABASE CONFIGURATION
# ============================================================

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


# ============================================================
# SSL CERTIFICATE
# ============================================================



SSL_CERT = Path(
    os.getenv(
        "DB_SSL_CA",
        str(BASE_DIR / "isrgrootx1.pem")
    )
)

if not SSL_CERT.exists():
    raise FileNotFoundError(
        f"SSL certificate not found: {SSL_CERT}"
    )


# ============================================================
# DATABASE ENGINE
# ============================================================

engine = create_engine(
    url,
    pool_pre_ping=True,
    connect_args={
        "connect_timeout": 10,
        "ssl_ca": str(SSL_CERT),
        "ssl_verify_cert": True,
        "ssl_verify_identity": True,
    },
)


# ============================================================
# SESSION FACTORY
# ============================================================

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False,
)


# ============================================================
# CONNECTION TEST
# ============================================================

def test_connection():
    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1"))

        print("TiDB connection successful!")
        print("Test result:", result.scalar())


if __name__ == "__main__":
    test_connection()
