from config import get_groq_client

client = get_groq_client()

for model in client.models.list().data:
    print(model.id)
