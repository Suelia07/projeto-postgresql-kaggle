# Análise de Dados com Python — Projeto T8

## 1. Sobre o projeto

Este projeto tem como objetivo desenvolver um pipeline de análise de dados de vendas utilizando Python e PostgreSQL, aplicando a arquitetura Medallion (Raw, Silver e Gold).

A análise busca identificar padrões de vendas, desempenho de lojas, produtos e categorias, além de observar o comportamento das devoluções.

## 2. Fonte dos dados

Os dados foram obtidos no Kaggle, por meio da competição:

[Predict Future Sales](https://www.kaggle.com/competitions/competitive-data-science-predict-future-sales)

Arquivos utilizados:
- `sales_train.csv`
- `items.csv`
- `item_categories.csv`
- `shops.csv`

O escopo da análise considera os primeiros 12 blocos mensais, correspondentes aos valores de `date_block_num` de 0 a 11.

## 3. Tecnologias utilizadas

- Python
- PostgreSQL
- Pandas
- Matplotlib
- Seaborn
- Psycopg2
- KaggleHub
- Jupyter Notebook
- Git e GitHub

## 4. Arquitetura Medallion

O projeto utiliza três camadas:

- **Raw:** armazenamento dos dados originais, preservando os valores recebidos dos arquivos CSV.
- **Silver:** dados tratados, tipados e organizados em tabelas relacionais, com chaves primárias, chaves estrangeiras e restrições.
- **Gold:** dados consolidados para análise, com indicadores de desempenho de vendas.

### Fluxo do projeto

```text
Kaggle
  |
  v
Extração com Python
  |
  v
RAW
  |
  v
Transformação e limpeza
  |
  v
SILVER
  |
  v
Agregações e consultas SQL
  |
  v
GOLD
  |
  v
Análise e visualização
```

## 5. Estrutura do projeto

```text
projeto-postgresql-kaggle/
│
├── data/
│   └── raw/
│
├── notebooks/
│   └── 3_analise.ipynb
│
├── src/
│   ├── config.py
│   ├── banco.py
│   ├── 1_extrair.py
│   └── 2_transformar.py
│
├── sql/
│   └── 0_criar_banco.sql
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## 6. Extração dos dados — Raw

A extração é realizada pelo script `src/1_extrair.py`, utilizando a biblioteca KaggleHub.

Os dados são carregados nas quatro tabelas Raw:
- `raw_sales`
- `raw_items`
- `raw_categories`
- `raw_shops`

O arquivo de vendas é processado em blocos (*chunks*), considerando somente os primeiros 12 meses.

## 7. Transformação dos dados — Silver

O script `src/2_transformar.py` realiza o tratamento dos dados e a carga das tabelas Silver.

Principais operações:
- Conversão dos campos para os tipos adequados.
- Tratamento de valores nulos e inválidos.
- Remoção de espaços desnecessários nos nomes.
- Conversão das datas para o formato DATE.
- Preservação das quantidades negativas, representando devoluções.
- Organização das tabelas com chaves primárias e estrangeiras.
- Agrupamento dos registros que possuem a mesma data, loja e item, somando as quantidades e calculando a média simples dos preços.

As tabelas Silver são:
- `silver_shops`
- `silver_categories`
- `silver_items`
- `silver_sales`

## 8. Camada Gold

A camada Gold contém dados consolidados para facilitar as análises.

### Tabela gold_sales_monthly_shop

Armazena indicadores mensais por loja:
- Receita líquida.
- Unidades líquidas.
- Quantidade de itens distintos.

O preenchimento e a atualização dessa tabela são realizados automaticamente pelo script `src/2_transformar.py`, após a carga da camada Silver.

### View vw_gold_category_performance

Apresenta indicadores de desempenho por categoria, utilizando JOIN entre as tabelas Silver e agrupamento com GROUP BY.

A View permite analisar:
- Receita líquida por categoria.
- Unidades líquidas.
- Quantidade de unidades devolvidas.
- Preço médio.

## 9. Perguntas de negócio

O projeto responde às seguintes perguntas:

1. Quais são as cinco lojas com maior receita líquida?
2. Quais são os dez produtos com maior quantidade líquida vendida?
3. Qual foi o mês com maior receita líquida?
4. Quais são as cinco categorias com maior receita líquida?
5. Qual loja vendeu a maior variedade de produtos?
6. Quais categorias apresentaram maior quantidade de devoluções?

As consultas SQL e os gráficos correspondentes estão disponíveis no notebook `notebooks/3_analise.ipynb`.

## 10. Resultados e principais descobertas

Com base nos dados analisados:

- A loja de ID 31 apresentou a maior receita líquida.
- O produto de ID 20949 apresentou a maior quantidade líquida vendida.
- O bloco mensal 11 apresentou a maior receita líquida, de aproximadamente R$ 207,57 milhões.
- A categoria Jogos — PS3 apresentou a maior receita líquida.
- A loja de ID 54 apresentou a maior variedade, com 10.428 itens distintos.
- A categoria ID 30 (Игры PC - Стандартные издания) apresentou a maior quantidade de devoluções, com 442 unidades.
- Entre as cinco categorias com mais devoluções, a categoria ID 23 (Игры - XBOX 360) ficou em quinto lugar, com 211 unidades.

Os resultados detalhados estão apresentados no notebook, juntamente com as visualizações.

## 11. Como executar o projeto

### 1. Criar e ativar o ambiente virtual

```powershell
python -m venv .venv
```

```powershell
.\.venv\Scripts\Activate.ps1
```

### 2. Instalar as dependências

```powershell
pip install -r requirements.txt
```

### 3. Configurar as variáveis de ambiente

Criar um arquivo `.env` na raiz do projeto, utilizando `.env.example` como referência.

Preencher as configurações de conexão com o PostgreSQL e o token de autenticação do Kaggle.

Não compartilhar nem publicar esse arquivo.

### 4. Criar as tabelas

Executar o arquivo:

```text
sql/0_criar_banco.sql
```

O script cria as estruturas das camadas Raw, Silver e Gold, incluindo a View.

### 5. Extrair os dados

Executar:

```powershell
python src/1_extrair.py
```

### 6. Transformar os dados e popular a Gold

Executar:

```powershell
python src/2_transformar.py
```

Esse script realiza a transformação da camada Silver e atualiza automaticamente a tabela `gold_sales_monthly_shop`.

### 7. Executar as análises

Abrir o notebook:

```text
notebooks/3_analise.ipynb
```

Executar as células para consultar os dados, responder às perguntas de negócio e visualizar os gráficos.

## 12. Segurança e boas práticas

- Credenciais armazenadas em variáveis de ambiente.
- Arquivo `.env` excluído do versionamento.
- Ambiente virtual excluído do Git.
- Dados brutos excluídos do repositório.
- Uso de Git e GitHub para controle de versão.

## 13. Limitações e melhorias futuras

Durante a validação dos dados, foram identificados alguns casos em que a agregação de registros com a mesma data, loja e item pode gerar diferenças entre a receita calculada na camada Silver e a soma das receitas dos registros originais.

A regra atual agrupa esses registros utilizando a média simples dos preços e a soma das quantidades. Essa abordagem pode gerar diferenças quando existem preços distintos para o mesmo item ou quando vendas e devoluções se compensam na quantidade líquida.

Um exemplo ocorre quando uma venda e uma devolução possuem a mesma quantidade absoluta, mas preços diferentes. Nesse caso, a quantidade líquida é zero, embora a receita líquida não seja necessariamente zero.

Como melhorias futuras, recomenda-se:
- Preservar a receita original de cada registro durante a agregação.
- Revisar a modelagem da tabela Silver para representar corretamente vendas e devoluções compensadas.
- Utilizar o cálculo da soma de `item_price * item_cnt_day` para preservar a receita original.
- Ampliar a análise para os demais períodos disponíveis.
- Desenvolver novas métricas de desempenho.
- Criar visualizações adicionais.
- Automatizar a execução periódica do pipeline.

## 14. Conclusão

O projeto permitiu desenvolver um pipeline de dados utilizando Python e PostgreSQL, aplicando a arquitetura Medallion para organizar, transformar e analisar dados de vendas.

A solução integra extração, tratamento, modelagem relacional e consolidação de indicadores, permitindo responder a perguntas de negócio por meio de consultas SQL e visualizações.

O desenvolvimento também possibilitou compreender a importância da qualidade dos dados, da integridade referencial e da interpretação correta de registros de devolução em análises de vendas.