# Análise de Dados com Python [T8]

## 1. Sobre o projeto

Este projeto tem como objetivo desenvolver um pipeline de dados utilizando Python e PostgreSQL, aplicando a arquitetura Medallion (Raw, Silver e Gold) para organizar, transformar e analisar dados de vendas.

O trabalho utiliza dados da competição **Predict Future Sales**, disponibilizada na plataforma Kaggle.

## 2. Fonte de dados

- Plataforma: Kaggle
- Competição: Predict Future Sales
- Arquivos utilizados:
  - `sales_train.csv`
  - `items.csv`
  - `item_categories.csv`
  - `shops.csv`

Foram considerados os primeiros 12 blocos mensais de vendas (`date_block_num` de 0 a 11).

## 3. Tecnologias utilizadas

- Python
- PostgreSQL
- Pandas
- Matplotlib
- Seaborn
- Psycopg2
- KaggleHub
- Jupyter Notebook

## 4. Arquitetura Medallion

O projeto utiliza três camadas:

- **Raw:** armazenamento dos dados originais, preservando os valores recebidos dos arquivos CSV.
- **Silver:** limpeza, padronização, conversão de tipos e aplicação de relacionamentos e restrições.
- **Gold:** organização dos dados para consultas analíticas e indicadores de negócio.

### Fluxo de dados

```text
Kaggle (CSV)
     |
     v
   RAW
     |
     v
  SILVER
     |
     v
   GOLD
     |
     v
Análises e gráficos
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

## 6. Processo de desenvolvimento

### Extração

Os arquivos foram obtidos por meio da biblioteca KaggleHub. Os dados de vendas foram processados em blocos (*chunks*), considerando apenas os primeiros 12 meses.

### Transformação

Na camada Silver foram realizadas conversões de tipos, padronização de nomes, validação de dados e aplicação de chaves primárias, estrangeiras e restrições.

As quantidades negativas de vendas foram preservadas para representar devoluções.

### Camada Gold

Foram desenvolvidos:

- Tabela `gold_sales_monthly_shop`, com indicadores mensais por loja.
- View `vw_gold_category_performance`, com indicadores de desempenho por categoria.

As consultas utilizam relacionamentos entre tabelas e agregações para responder às perguntas de negócio.

## 7. Perguntas de negócio

Foram desenvolvidas seis análises:

1. Quais são as cinco lojas com maior faturamento líquido?
2. Quais são os dez produtos com maior quantidade líquida vendida?
3. Qual foi o mês com maior faturamento líquido?
4. Quais são as cinco categorias com maior faturamento líquido?
5. Qual loja vendeu a maior variedade de produtos distintos?
6. Quais categorias apresentaram mais devoluções?

Os resultados e gráficos estão disponíveis no notebook `notebooks/3_analise.ipynb`.

## 8. Principais resultados

- O bloco mensal 11 apresentou o maior faturamento líquido, de aproximadamente 207,57 milhões.
- A loja de código 54 apresentou a maior variedade, com 10.428 itens distintos.
- A categoria de código 19 (Jogos PS3) apresentou o maior faturamento líquido entre as categorias.
- O produto de código 20949 apresentou a maior quantidade líquida vendida.

## 9. Configuração e execução

### Pré-requisitos

- Python instalado.
- PostgreSQL instalado e em execução.
- Acesso à competição Predict Future Sales no Kaggle.

### Instalação

Criar e ativar um ambiente virtual:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Instalar as dependências:

```powershell
pip install -r requirements.txt
```

### Configuração das credenciais

Criar um arquivo `.env` na raiz do projeto, utilizando `.env.example` como modelo.

Configurar as variáveis de conexão com PostgreSQL e o token de acesso ao Kaggle.

Não compartilhar nem enviar o arquivo `.env` ao GitHub.

### Execução

1. Executar o script SQL `sql/0_criar_banco.sql` para criar as tabelas.
2. Executar o script `src/1_extrair.py` para extrair e carregar os dados na camada Raw.
3. Executar o script `src/2_transformar.py` para realizar as transformações e carregar os dados na camada Silver.
4. Executar as consultas de construção da camada Gold, conforme definidas no projeto.
5. Abrir e executar o notebook `notebooks/3_analise.ipynb` para visualizar as análises e os gráficos.

## 10. Limitações e melhorias futuras

- O projeto considera somente os primeiros 12 blocos mensais.
- Os dados analisados estão limitados ao período selecionado.
- Futuramente, o pipeline poderá ser ampliado para incluir todos os períodos disponíveis, automação de execução e novos indicadores de negócio.

## 11. Segurança

As credenciais de acesso ao banco e ao Kaggle são armazenadas localmente no arquivo `.env`, que não deve ser enviado ao GitHub.

O diretório do ambiente virtual e os dados brutos também são excluídos do versionamento por meio do `.gitignore`.

## 12. Conclusão

O projeto permitiu aplicar conceitos de engenharia e análise de dados utilizando Python e PostgreSQL, desde a extração e transformação até a construção de indicadores e visualizações para apoiar a tomada de decisão.