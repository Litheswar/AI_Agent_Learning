from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import SystemMessage, HumanMessage

load_dotenv()

model = init_chat_model(
    "gemini-3.5-flash-lite",
    model_provider="google_genai",
    temperature=0.5
)

messages = [
    SystemMessage(
        content="You are a helpful programming mentor.\n"
        "Always answer in 10 lines and not more than that."
    )
]

while True:
    question = input("\nYou: ").strip()
    
    if question.lower()=="exit":
        break

    if not question:
        continue
    
    messages.append(
        HumanMessage(content=question)
    )
    
    response = model.invoke(messages)
    
    messages.append(response)
    
    print("\nMentor: ", response.text)