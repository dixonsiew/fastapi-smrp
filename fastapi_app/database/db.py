import psycopg2
import psycopg2.extras
from pymongo import MongoClient

from fastapi_app.config import config

_pg_conn = None
_mongo_client: MongoClient | None = None


def connect_db():
    global _pg_conn
    name = config("postgres.db")
    conn_str = f"postgresql://postgres:postgres@localhost:5432/{name}"
    _pg_conn = psycopg2.connect(conn_str)
    _pg_conn.autocommit = True


def get_db():
    global _pg_conn
    if _pg_conn is None or _pg_conn.closed:
        connect_db()
    return _pg_conn


def close_db():
    global _pg_conn
    if _pg_conn and not _pg_conn.closed:
        _pg_conn.close()


def connect_mongo():
    global _mongo_client
    _mongo_client = MongoClient("mongodb://localhost:27017")


def get_mongo_client() -> MongoClient:
    global _mongo_client
    if _mongo_client is None:
        connect_mongo()
    return _mongo_client


def close_mongo():
    global _mongo_client
    if _mongo_client:
        _mongo_client.close()
