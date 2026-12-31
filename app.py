import os
import streamlit as st
import plotly.express as px
from src.etl import run_etl, CLEAN_PATH
from src import metrics
from src.agent import ask_data_pilot

st.set_page_config(page_title="Data Pilot", page_icon="📊", layout="wide")

# Garante que os dados limpos existam antes de abrir
if not os.path.exists(CLEAN_PATH):
    run_etl()

st.title("📊 Data Pilot — Inteligência em Vendas")

# Navegação em dois menus na barra lateral
menu = st.sidebar.radio("Navegação", ["📈 Painel de Vendas", "💬 Conversa com os Dados"])

if menu == "📈 Painel de Vendas":
    df = metrics.load_data()
    df_completed = metrics.get_completed_sales(df)

    # Filtro por categoria
    categories = ["Todas"] + sorted(df_completed["category"].dropna().unique().tolist())
    selected_cat = st.sidebar.selectbox("Filtrar por Categoria", categories)

    if selected_cat != "Todas":
        df_filtered = df_completed[df_completed["category"] == selected_cat]
    else:
        df_filtered = df_completed

    # Cards de Métricas
    rev = metrics.calc_total_revenue(selected_cat)["receita_total"]
    orders = metrics.calc_total_orders(selected_cat)["total_pedidos"]
    ticket = metrics.calc_average_ticket(selected_cat)["ticket_medio"]
    cancel_rate = metrics.calc_cancellation_rate()["taxa_cancelamento_percentual"]

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Receita Total", f"R$ {rev:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
    col2.metric("Pedidos Concluídos", orders)
    col3.metric("Ticket Médio", f"R$ {ticket:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
    col4.metric("Taxa Cancelamento (Geral)", f"{cancel_rate}%")

    st.divider()

    # Gráficos lado a lado
    c1, c2 = st.columns(2)

    with c1:
        st.subheader("Receita por Mês")
        df_filtered["month"] = df_filtered["order_date"].dt.to_period("M").astype(str)
        monthly = df_filtered.groupby("month", as_index=False)["revenue"].sum()
        fig_month = px.bar(monthly, x="month", y="revenue", labels={"month": "Mês", "revenue": "Receita (R$)"})
        st.plotly_chart(fig_month, use_container_width=True)

    with c2:
        st.subheader("Top 5 Cidades por Receita")
        top_cities = (
            df_filtered.groupby("city", as_index=False)["revenue"]
            .sum()
            .sort_values(by="revenue", ascending=False)
            .head(5)
        )
        fig_city = px.bar(top_cities, x="revenue", y="city", orientation="h", labels={"city": "Cidade", "revenue": "Receita (R$)"})
        fig_city.update_layout(yaxis=dict(autorange="reversed"))
        st.plotly_chart(fig_city, use_container_width=True)

elif menu == "💬 Conversa com os Dados":
    st.subheader("Pergunte sobre suas vendas em linguagem natural")
    st.caption("Exemplos: 'Qual a receita total?', 'Qual o ticket médio de Eletrônicos?', 'Quanto vendemos entre 2025-01-01 e 2025-02-15?'")

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if prompt := st.chat_input("Digite sua pergunta..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Calculando nos dados..."):
                answer = ask_data_pilot(prompt)
                st.markdown(answer)
        st.session_state.messages.append({"role": "assistant", "content": answer})