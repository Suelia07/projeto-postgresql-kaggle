
import psycopg2
from config import DB_CONFIG


def conectar():
    try:
        conexao = psycopg2.connect(**DB_CONFIG)
        return conexao

    except psycopg2.Error as erro:
        print(f"Erro ao conectar ao PostgreSQL: {erro}")
        raise
