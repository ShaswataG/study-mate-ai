# app/db.py
import psycopg2
from psycopg2.extras import RealDictCursor
from app.config import settings

def get_connection():
    conn = psycopg2.connect(settings.POSTGRES_URL)
    return conn
