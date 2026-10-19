"""
Módulo central de conexões com PostgreSQL e MongoDB.
Todos os outros scripts importam daqui para evitar repetir configuração.
"""
import os

import psycopg2
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()


def get_postgres_connection():
    """Retorna uma conexão psycopg2 com o PostgreSQL local."""
    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=os.getenv("POSTGRES_PORT", "5432"),
        dbname=os.getenv("POSTGRES_DB", "onboarding_db"),
        user=os.getenv("POSTGRES_USER", "admin"),
        password=os.getenv("POSTGRES_PASSWORD", "admin123"),
    )


def get_mongo_database():
    """Retorna o objeto de database do MongoDB local."""
    host = os.getenv("MONGO_HOST", "localhost")
    port = os.getenv("MONGO_PORT", "27017")
    db_name = os.getenv("MONGO_DB", "onboarding_nosql")
    client = MongoClient(f"mongodb://{host}:{port}/")
    return client[db_name]


if __name__ == "__main__":
    try:
        pg_conn = get_postgres_connection()
        print("✅ Conectado ao PostgreSQL com sucesso.")
        pg_conn.close()
    except Exception as e:
        print(f"❌ Falha ao conectar no PostgreSQL: {e}")

    try:
        mongo_db = get_mongo_database()
        print("✅ Conectado ao MongoDB com sucesso. Coleções:", mongo_db.list_collection_names())
    except Exception as e:
        print(f"❌ Falha ao conectar no MongoDB: {e}")
