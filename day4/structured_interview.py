from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.exceptions import OutputParserException
from pydantic import BaseModel, Field, ValidationError

load_dotenv()

class InterviewQuestions(BaseModel):
    domain: str = Field(
        description="Technical interview domain"
    )
    
    difficulty: str = Field(
        description="Difficulty level of the interview"
    )
    
    questions: list[str] = Field(
        min_length=3,
        max_length=3,
        description="Exactly three interview questions"
    )
    


model = init_chat_model(
    "gemini-3.5-flash-lite",
    model_provider="google_genai"
)

structured_model = model.with_structured_output(InterviewQuestions)

prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a senior techincal interviewer."),
    ("human", "Generate exactly 3 {difficulty} interview questions for {domain}.")
])

domain = input("Enter domain: ").strip()
difficulty = input("Enter difficulty: ").strip()

messages = prompt.format_messages(
    domain=domain,
    difficulty=difficulty
)

try: 
    response = structured_model.invoke(messages)
    
    print("\nDomain:", response.domain)
    print("Difficulty:", response.difficulty)
    
    for index, question in enumerate(response.questions, start=1):
        print(f"{index}. {question}")
        
    print("\nJSON Output:")
    print(response.model_dump_json(indent=4))
    
except (ValidationError, OutputParserException) as error:
    print("Invalid structured response:", error)