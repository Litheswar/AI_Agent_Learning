from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate

load_dotenv()

model = init_chat_model(
    "gemini-3.5-flash-lite",
    model_provider="google_genai",
    temperature=0.4
)

role = "You are a HR manager who interviews for recruitment."

instruction = (
    "Ask questions suited for a {level} candidate.\n"
    "provide 3 questions that can be asked based on the selected domain"
)

prompt = ChatPromptTemplate.from_messages([
    ("system", role + "\n" + instruction),
    ("human", "{domain}")
])

domain = input("Enter your domain")
level = input("Enter your level")

message = prompt.format_messages(
    level=level,
    domain=domain
)

response = model.invoke(message)
print("\nMentor:", response.text)