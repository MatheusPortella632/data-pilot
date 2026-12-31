from openai import OpenAI

url_api = "https://openrouter.ai" + "/api/v1"
client = OpenAI(base_url=url_api, api_key="no-key")

for m in client.models.list().data:
    if ":free" in m.id:
        print(m.id)