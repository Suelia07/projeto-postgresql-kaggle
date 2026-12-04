
from banco import conectar


def transformar_dados():
    conexao = conectar()

    try:
        with conexao.cursor() as cursor:

            # 1. Transformar categorias
            cursor.execute("""
                INSERT INTO silver_categories (
                    item_category_id,
                    item_category_name
                )
                SELECT DISTINCT ON (CAST(item_category_id AS INTEGER))
                    CAST(item_category_id AS INTEGER),
                    TRIM(item_category_name)
                FROM raw_categories
                WHERE item_category_id ~ '^[0-9]+$'
                  AND item_category_name IS NOT NULL
                  AND TRIM(item_category_name) <> ''
                ORDER BY CAST(item_category_id AS INTEGER),
                         TRIM(item_category_name)
                ON CONFLICT DO NOTHING;
            """)

            # 2. Transformar lojas
            cursor.execute("""
                INSERT INTO silver_shops (
                    shop_id,
                    shop_name
                )
                SELECT DISTINCT ON (CAST(shop_id AS INTEGER))
                    CAST(shop_id AS INTEGER),
                    TRIM(shop_name)
                FROM raw_shops
                WHERE shop_id ~ '^[0-9]+$'
                  AND shop_name IS NOT NULL
                  AND TRIM(shop_name) <> ''
                ORDER BY CAST(shop_id AS INTEGER),
                         TRIM(shop_name)
                ON CONFLICT DO NOTHING;
            """)

            # 3. Transformar itens
            cursor.execute("""
                INSERT INTO silver_items (
                    item_id,
                    item_name,
                    item_category_id
                )
                SELECT DISTINCT ON (CAST(r.item_id AS INTEGER))
                    CAST(r.item_id AS INTEGER),
                    TRIM(r.item_name),
                    CAST(r.item_category_id AS INTEGER)
                FROM raw_items r
                INNER JOIN silver_categories c
                    ON c.item_category_id =
                       CAST(r.item_category_id AS INTEGER)
                WHERE r.item_id ~ '^[0-9]+$'
                  AND r.item_category_id ~ '^[0-9]+$'
                  AND r.item_name IS NOT NULL
                  AND TRIM(r.item_name) <> ''
                ORDER BY CAST(r.item_id AS INTEGER),
                         TRIM(r.item_name)
                ON CONFLICT DO NOTHING;
            """)

            # 4. Transformar vendas
            # Agrupa registros com a mesma data, loja e item,
            # somando as quantidades e calculando o preço médio.
            cursor.execute("""
                WITH vendas_validas AS (
                    SELECT
                        TO_DATE(TRIM(date), 'DD.MM.YYYY')
                            AS data_venda,
                        CAST(date_block_num AS INTEGER)
                            AS date_block_num,
                        CAST(shop_id AS INTEGER) AS shop_id,
                        CAST(item_id AS INTEGER) AS item_id,
                        CAST(item_price AS NUMERIC)
                            AS item_price,
                        CAST(item_cnt_day AS NUMERIC)
                            AS item_cnt_day
                    FROM raw_sales
                    WHERE date IS NOT NULL
                      AND date_block_num ~ '^[0-9]+$'
                      AND shop_id ~ '^[0-9]+$'
                      AND item_id ~ '^[0-9]+$'
                      AND item_price ~ '^[0-9]+(\\.[0-9]+)?$'
                      AND item_cnt_day ~ '^-?[0-9]+(\\.[0-9]+)?$'
                      AND CAST(date_block_num AS INTEGER)
                          BETWEEN 0 AND 11
                      AND CAST(item_price AS NUMERIC) >= 0
                ),

                vendas_agrupadas AS (
                    SELECT
                        data_venda,
                        date_block_num,
                        shop_id,
                        item_id,
                        ROUND(AVG(item_price), 2) AS item_price,
                        SUM(item_cnt_day) AS item_cnt_day
                    FROM vendas_validas
                    GROUP BY
                        data_venda,
                        date_block_num,
                        shop_id,
                        item_id
                )

                INSERT INTO silver_sales (
                    data_venda,
                    date_block_num,
                    shop_id,
                    item_id,
                    item_price,
                    item_cnt_day
                )
                SELECT
                    v.data_venda,
                    v.date_block_num,
                    v.shop_id,
                    v.item_id,
                    v.item_price,
                    v.item_cnt_day
                FROM vendas_agrupadas v
                INNER JOIN silver_shops s
                    ON s.shop_id = v.shop_id
                INNER JOIN silver_items i
                    ON i.item_id = v.item_id
                ON CONFLICT (data_venda, shop_id, item_id)
                DO NOTHING;
            """)

            # 5. Popular a tabela Gold com o resumo mensal por loja
            cursor.execute("""
                INSERT INTO gold_sales_monthly_shop (
                    date_block_num,
                    shop_id,
                    receita_liquida,
                    unidades_liquidas,
                    itens_distintos
                )
                SELECT
                    date_block_num,
                    shop_id,
                    SUM(receita_linha) AS receita_liquida,
                    SUM(item_cnt_day) AS unidades_liquidas,
                    COUNT(DISTINCT item_id) AS itens_distintos
                FROM silver_sales
                GROUP BY
                    date_block_num,
                    shop_id
                ON CONFLICT (date_block_num, shop_id)
                DO UPDATE SET
                    receita_liquida = EXCLUDED.receita_liquida,
                    unidades_liquidas = EXCLUDED.unidades_liquidas,
                    itens_distintos = EXCLUDED.itens_distintos;
            """)

        conexao.commit()
        print("Transformação concluída com sucesso!")

    except Exception as erro:
        conexao.rollback()
        print(f"Erro na transformação: {erro}")
        raise

    finally:
        conexao.close()


if __name__ == "__main__":
    transformar_dados()
