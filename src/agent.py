import os
import json
from openai import OpenAI
from dotenv import load_dotenv
from src import metrics

load_dotenv()

url_api = "https://openrouter.ai" + "/api/v1"

client = OpenAI(
    base_url=url_api,
    api_key=os.getenv("OPENROUTER_API_KEY"),
)

MODEL = os.getenv("OPENROUTER_MODEL", "google/gemma-4-26b-a4b-it:free")

# 1. Definição das ferramentas para o LLM
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "calc_total_revenue",
            "description": "Calcula a receita total (faturamento) de pedidos concluídos. Pode filtrar por categoria opcionalmente.",
            "parameters": {
                "type": "object",
                "properties": {
                    "category": {"type": "string", "description": "Nome da categoria (ex: Eletrônicos, Roupas, Casa, Esportes)"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calc_total_orders",
            "description": "Retorna a quantidade total de pedidos concluídos.",
            "parameters": {
                "type": "object",
                "properties": {
                    "category": {"type": "string", "description": "Nome da categoria opcional"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calc_average_ticket",
            "description": "Calcula o ticket médio (valor médio por pedido) dos pedidos concluídos.",
            "parameters": {
                "type": "object",
                "properties": {
                    "category": {"type": "string", "description": "Nome da categoria opcional"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calc_unique_customers",
            "description": "Retorna o número de clientes únicos que fizeram pedidos concluídos.",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calc_cancellation_rate",
            "description": "Calcula a taxa percentual de pedidos cancelados sobre o total de pedidos.",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calc_revenue_by_period",
            "description": "Calcula a receita e pedidos concluídos dentro de um intervalo específico de datas.",
            "parameters": {
                "type": "object",
                "properties": {
                    "start_date": {"type": "string", "description": "Data inicial no formato YYYY-MM-DD"},
                    "end_date": {"type": "string", "description": "Data final no formato YYYY-MM-DD"}
                },
                "required": ["start_date", "end_date"]
            }
        }
    }
]

# Mapeamento do nome da ferramenta para a função Python real
AVAILABLE_FUNCTIONS = {
    "calc_total_revenue": metrics.calc_total_revenue,
    "calc_total_orders": metrics.calc_total_orders,
    "calc_average_ticket": metrics.calc_average_ticket,
    "calc_unique_customers": metrics.calc_unique_customers,
    "calc_cancellation_rate": metrics.calc_cancellation_rate,
    "calc_revenue_by_period": metrics.calc_revenue_by_period,
}

def ask_data_pilot(user_question: str) -> str:
    messages = [
        {
            "role": "system",
            "content": (
                "Você é o Data Pilot, um analista de dados assistente. "
                "Responda sempre em português, de forma clara e objetiva. "
                "NUNCA invente números. Use exclusivamente as ferramentas fornecidas para buscar os dados reais."
            )
        },
        {"role": "user", "content": user_question}
    ]

    models_to_try = [
        MODEL,
        "google/gemma-4-26b-a4b-it:free",
        "google/gemma-4-31b-it:free",
        "openrouter/free",
    ]

    last_error = ""
    for current_model in dict.fromkeys(models_to_try):
        try:
            response = client.chat.completions.create(
                model=current_model,
                messages=messages,
                tools=TOOLS,
                tool_choice="auto"
            )
            response_message = response.choices[0].message

            if response_message.tool_calls:
                messages.append(response_message)

                for tool_call in response_message.tool_calls:
                    func_name = tool_call.function.name
                    func_args = json.loads(tool_call.function.arguments or "{}")
                    
                    func_to_call = AVAILABLE_FUNCTIONS.get(func_name)
                    result = func_to_call(**func_args) if func_to_call else {"erro": "Função não encontrada"}

                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "name": func_name,
                        "content": json.dumps(result, ensure_ascii=False)
                    })

                final_response = client.chat.completions.create(
                    model=current_model,
                    messages=messages
                )
                return final_response.choices[0].message.content

            return response_message.content

        except Exception as e:
            last_error = str(e)
            continue

    return f"⚠️ Todos os modelos gratuitos estão ocupados no momento. Tente novamente em instantes. ({last_error})"