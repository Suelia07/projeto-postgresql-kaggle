
import os
import shutil
import pandas as pd
import kagglehub

from psycopg2.extras import execute_values
from banco import conectar


def extrair_dados():

    # 1. Baixar os arquivos da competição Kaggle
    caminho_download = kagglehub.competition_download(
        "competitive-data-science-predict-future-sales"
    )

    os.makedirs("data/raw", exist_ok=True)

    arquivos = {
        "raw_items": "items.csv",
        "raw_categories": "item_categories.csv",
        "raw_shops": "shops.csv",
        "raw_sales": "sales_train.csv"
    }

    # 2. Copiar os arquivos para a pasta data/raw
    for arquivo in arquivos.values():
        origem = os.path.join(caminho_download, arquivo)
        destino = os.path.join("data/raw", arquivo)

        shutil.copy2(origem, destino)

    print("Arquivos do Kaggle salvos em data/raw.")

    # 3. Conectar ao PostgreSQL
    conexao = conectar()

    try:
        with conexao.cursor() as cursor:

            # 4. Limpar as tabelas Raw para evitar duplicações
            cursor.execute("""
                TRUNCATE TABLE
                    raw_sales,
                    raw_items,
                    raw_categories,
                    raw_shops;
            """)

        conexao.commit()

        # 5. Carregar lojas, categorias e itens
        for tabela in ["raw_categories", "raw_shops", "raw_items"]:

            arquivo = arquivos[tabela]
            caminho_arquivo = os.path.join("data/raw", arquivo)

            dados = pd.read_csv(
                caminho_arquivo,
                dtype=str,
                keep_default_na=False
            )

            colunas = list(dados.columns)
            nomes = ", ".join(colunas)

            comando = f"""
                INSERT INTO {tabela} ({nomes})
                VALUES %s
            """

            registros = list(
                dados.itertuples(index=False, name=None)
            )

            with conexao.cursor() as cursor:
                execute_values(
                    cursor,
                    comando,
                    registros,
                    page_size=5000
                )

            conexao.commit()

            print(f"{arquivo} carregado em {tabela}.")

        # 6. Carregar vendas em blocos de 100 mil registros
        caminho_vendas = os.path.join(
            "data/raw",
            "sales_train.csv"
        )

        total_vendas = 0

        for bloco in pd.read_csv(
            caminho_vendas,
            dtype=str,
            keep_default_na=False,
            chunksize=100000
        ):

            # Manter somente os primeiros 12 meses
            meses = pd.to_numeric(
                bloco["date_block_num"],
                errors="coerce"
            )

            bloco = bloco[meses.between(0, 11)]

            if bloco.empty:
                continue

            registros = list(
                bloco.itertuples(index=False, name=None)
            )

            with conexao.cursor() as cursor:
                execute_values(
                    cursor,
                    """
                    INSERT INTO raw_sales (
                        date,
                        date_block_num,
                        shop_id,
                        item_id,
                        item_price,
                        item_cnt_day
                    )
                    VALUES %s
                    """,
                    registros,
                    page_size=5000
                )

            conexao.commit()

            total_vendas += len(registros)

            print(
                f"Vendas carregadas até agora: {total_vendas}"
            )

        print("Extração concluída com sucesso!")

    except Exception as erro:
        conexao.rollback()
        print(f"Erro durante a extração: {erro}")
        raise

    finally:
        conexao.close()


if __name__ == "__main__":
    extrair_dados()
