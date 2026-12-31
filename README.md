# 📊 Data Pilot — Painel de Vendas & Agente Analítico

O **Data Pilot** é uma aplicação de análise de dados em Python que une um painel visual interativo a um agente de Inteligência Artificial conversacional. Você faz perguntas sobre as vendas em português e o agente aciona funções Python para calcular os indicadores reais — garantindo precisão matemática sem alucinações (**o Python calcula, a IA só explica**).

---

## 🚀 Funcionalidades

* **Pipeline de Dados (`src/etl.py`):** Leitura da base de vendas (`data/sales.csv`), tratamento de datas, padronização de status, remoção de duplicados, cálculo de receita por item e exportação no padrão brasileiro (`;` como separador e `,` como decimal).
* **Painel Interativo (`app.py`):** KPIs principais (Receita Total, Pedidos Concluídos, Ticket Médio e Taxa de Cancelamento), filtro dinâmico por categoria e gráficos interativos com **Plotly** (Receita Mensal e Top 5 Cidades).
* **Agente com Tool Calling (`src/agent.py`):** Integração direta via API com o **OpenRouter** sem frameworks pesados. O modelo escolhe automaticamente qual ferramenta Python executar para responder à pergunta do usuário.

---

## 🛠️ Ferramentas Disponíveis para o Agente

O modelo de linguagem tem acesso às seguintes funções analíticas sobre pedidos concluídos:

| Ferramenta | Descrição | Parâmetros |
| :--- | :--- | :--- |
| `calc_total_revenue` | Calcula o faturamento total | `category` (opcional) |
| `calc_total_orders` | Retorna a quantidade de pedidos concluídos | `category` (opcional) |
| `calc_average_ticket` | Calcula o valor médio por pedido | `category` (opcional) |
| `calc_unique_customers` | Conta o total de clientes únicos | Nenhum |
| `calc_cancellation_rate` | Calcula o percentual de pedidos cancelados | Nenhum |
| `calc_revenue_by_period` | **Melhoria:** Calcula receita e pedidos em um intervalo de datas | `start_date`, `end_date` |

---

## ✨ Melhorias Implementadas

Além da estrutura base do desafio, foram adicionadas três evoluções ao projeto:
1. **Nova Ferramenta com Parâmetros (`calc_revenue_by_period`):** Permite consultar o faturamento e volume de pedidos filtrando por data inicial e final em linguagem natural.
2. **Novo Gráfico Estratégico:** Ranking horizontal das **Top 5 Cidades por Receita** no painel principal.
3. **Resiliência de Modelos (Fallback):** Lista de contingência automática entre modelos gratuitos do OpenRouter para contornar limites de requisição (`429`).

---

## 📸 Evidências de Funcionamento

### Painel de Vendas
![Painel de Vendas](assets/painel.png)

### Conversa com os Dados
![Chat com Agente](assets/chat.png)

---

## ⚙️ Como Instalar e Executar

### 1. Clonar o repositório e ativar o ambiente virtual
```bash
git clone https://github.com
cd data-pilot
python -m venv .venv
```

* **Windows (PowerShell):** `.venv\Scripts\Activate.ps1`
* **Linux/Mac:** `source .venv/bin/activate`

### 2. Instalar as dependências
```bash
pip install -r requirements.txt
```

### 3. Configurar as variáveis de ambiente
Copie o arquivo `.env.example` para `.env` e adicione sua chave gratuita do [OpenRouter](https://openrouter.ai):
```env
OPENROUTER_API_KEY=sua_chave_aqui
OPENROUTER_MODEL=google/gemma-4-31b-it:free
```

### 4. Preparar os dados e iniciar o painel
```bash
python src/etl.py
streamlit run app.py
```

---

## 📂 Estrutura do Projeto

```text
data-pilot/
├── assets/                # Prints da aplicação
├── data/                  # Base bruta e base limpa (; e ,)
├── src/
│   ├── etl.py             # Limpeza e padronização dos dados
│   ├── metrics.py         # Cálculos das métricas e regras de negócio
│   └── agent.py           # Integração OpenRouter e Tool Calling
├── app.py                 # Interface web com Streamlit e Plotly
├── .env.example           # Exemplo de configuração de ambiente
├── .gitignore             # Arquivos ignorados pelo Git (inclui .env)
└── requirements.txt       # Dependências do projeto
```
