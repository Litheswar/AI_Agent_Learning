from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

load_dotenv()

model = init_chat_model(
    "gemini-3.5-flash-lite",
    model_provider="google_genai",
    temperature=0.3,
    max_tokens=1024
)

question = input("Enter your question: ")

response = model.invoke(question)

print("\nResponse:", response.text)

