from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate

load_dotenv()

model = init_chat_model(
    "gemini-3.5-flash-lite",
    model_provider="google_genai",
    temperature=0.4
)

role = "You are a senior programming mentor."

instructions = (
    "Start with a definition. "
    "Explain the concept for a {level} learner. "
    "Provide a simple example."
)


prompt = ChatPromptTemplate.from_messages([
    ("system", role + "\n" + instructions),
    ("human", "Explain {topic}.")
])

topic = input("Enter the topic: ")
level = input("Enter your knowledge level: ")

messages = prompt.format_messages(
    topic=topic,
    level=level
)

response = model.invoke(messages)

print("\nMentor: ", response.text)