import pandas as pd

CLEAN_PATH = "data/sales_clean.csv"

def load_data() -> pd.DataFrame:
    df = pd.read_csv(CLEAN_PATH, sep=";", decimal=",")
    df["order_date"] = pd.to_datetime(df["order_date"])
    return df

def get_completed_sales(df: pd.DataFrame) -> pd.DataFrame:
    return df[df["status"] == "concluido"]

# --- Funções para o Painel e Ferramentas do Agente ---

def calc_total_revenue(category: str = None) -> dict:
    df = get_completed_sales(load_data())
    if category and category != "Todas":
        df = df[df["category"].str.lower() == category.lower()]
    total = float(df["revenue"].sum())
    return {"receita_total": round(total, 2), "categoria": category or "Todas"}

def calc_total_orders(category: str = None) -> dict:
    df = get_completed_sales(load_data())
    if category and category != "Todas":
        df = df[df["category"].str.lower() == category.lower()]
    count = int(df["order_id"].nunique())
    return {"total_pedidos": count, "categoria": category or "Todas"}

def calc_average_ticket(category: str = None) -> dict:
    df = get_completed_sales(load_data())
    if category and category != "Todas":
        df = df[df["category"].str.lower() == category.lower()]
    orders = df["order_id"].nunique()
    ticket = float(df["revenue"].sum() / orders) if orders > 0 else 0.0
    return {"ticket_medio": round(ticket, 2), "categoria": category or "Todas"}

def calc_unique_customers() -> dict:
    df = get_completed_sales(load_data())
    customers = int(df["customer_id"].nunique())
    return {"clientes_unicos": customers}

def calc_cancellation_rate() -> dict:
    df = load_data()
    total = len(df)
    canceled = len(df[df["status"] == "cancelado"])
    rate = (canceled / total * 100) if total > 0 else 0.0
    return {"taxa_cancelamento_percentual": round(rate, 2)}

# --- MELHORIA: Ferramenta com parâmetros (Período de datas) ---
def calc_revenue_by_period(start_date: str, end_date: str) -> dict:
    df = get_completed_sales(load_data())
    mask = (df["order_date"] >= pd.to_datetime(start_date)) & (df["order_date"] <= pd.to_datetime(end_date))
    filtered = df.loc[mask]
    total = float(filtered["revenue"].sum())
    orders = int(filtered["order_id"].nunique())
    return {
        "periodo": f"{start_date} a {end_date}",
        "receita_no_periodo": round(total, 2),
        "pedidos_no_periodo": orders
    }