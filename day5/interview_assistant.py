from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableParallel
from langchain_core.exceptions import OutputParserException
from pydantic import BaseModel, Field, ValidationError

load_dotenv()

class InterviewQuestions(BaseModel):
    domain: str
    difficulty: str
    
    questions: list[str] = Field(
        min_length=3,
        max_length=3
    )
    

model = init_chat_model(
    "gemini-3.5-flash-lite",
    model_provider="google_genai",
    temperature=0.4
)

structured_model = model.with_structured_output(InterviewQuestions)

# Question generation prompt
question_prompt = ChatPromptTemplate.from_messages([
    ("system", "you are a senior technical interviewer"),
    ("human", "Generate 3 {difficulty} interview questions for {domain}")
])

# Preparation tips prompt
preparation_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a technical interview mentor."),
    ("human", "Provide 3 preparation tips for a {difficulty} {domain} interview")
])

# Sequential chains
question_chain = question_prompt | structured_model

preparation_chain = (
    preparation_prompt | model | StrOutputParser()
)

# Parallel composition
interview_chain = RunnableParallel(
    interview=question_chain,
    preparation=preparation_chain
)

# Input
domain = input("Enter domain: ").strip()
difficulty = input("Enter difficulty: ").strip()

input_data = {
    "domain": domain,
    "difficulty": difficulty
}


try:
    result = interview_chain.invoke(input_data)

    print("\n--- Interview Questions ---")

    for index, question in enumerate(
        result["interview"].questions, start=1
    ):
        print(f"{index}. {question}")

    print("\n--- Preparation Tips ---")
    print(result["preparation"])

except (ValidationError, OutputParserException) as error:
    print("Invalid model response:", error)
