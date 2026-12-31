import os
import pandas as pd
import numpy as np

RAW_PATH = "data/sales.csv"
CLEAN_PATH = "data/sales_clean.csv"

def create_sample_data():
    os.makedirs("data", exist_ok=True)
    np.random.seed(42)
    n = 150
    df = pd.DataFrame({
        "order_id": range(1001, 1001 + n),
        "order_date": pd.date_range("2025-01-01", periods=n, freq="2D").strftime("%Y-%m-%d"),
        "customer_id": np.random.randint(1, 60, size=n),
        "category": np.random.choice(["Eletrônicos", "Roupas", "Casa", "Esportes"], size=n),
        "city": np.random.choice(["São Paulo", "Rio de Janeiro", "Porto Alegre", "Curitiba", "Belo Horizonte", "Salvador"], size=n),
        "status": np.random.choice(["concluido", "Concluído ", "cancelado", "pendente"], p=[0.4, 0.4, 0.15, 0.05], size=n),
        "quantity": np.random.randint(1, 5, size=n),
        "unit_price": np.round(np.random.uniform(50.0, 800.0, size=n), 2)
    })
    df.to_csv(RAW_PATH, index=False)

def run_etl():
    if not os.path.exists(RAW_PATH):
        create_sample_data()

    # Tenta ler com vírgula ou ponto e vírgula
    try:
        df = pd.read_csv(RAW_PATH)
        if len(df.columns) == 1:
            df = pd.read_csv(RAW_PATH, sep=";")
    except Exception as e:
        raise RuntimeError(f"Erro ao ler {RAW_PATH}: {e}")

    # Padronização de colunas e limpeza
    df.drop_duplicates(inplace=True)
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    df.dropna(subset=["order_date"], inplace=True)

    # Padronizar status (ex: 'Concluído ' -> 'concluido')
    df["status"] = (
        df["status"]
        .astype(str)
        .str.strip()
        .str.lower()
        .str.replace("í", "i")
    )

    # Garantir numérico e criar coluna de receita
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce").fillna(0)
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce").fillna(0.0)
    df["revenue"] = df["quantity"] * df["unit_price"]

    # Salvar com ; como separador e , como decimal
    df.to_csv(CLEAN_PATH, sep=";", decimal=",", index=False)
    print(f"ETL concluído! Arquivo salvo em {CLEAN_PATH}")

if __name__ == "__main__":
    run_etl()