from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.exceptions import OutputParserException
from pydantic import BaseModel, Field, ValidationError
from typing import Literal

load_dotenv()


class SentimentAnalyser(BaseModel):
    sentiment: Literal["positive", "negative", "neutral", "mixed"]

    confidence: float = Field(ge=0, le=1)

    reason: str = Field(min_length=1)

    keywords: list[str] = Field(min_length=1)


model = init_chat_model(
    "gemini-3.5-flash-lite",
    model_provider="google_genai"
)

structured_model = model.with_structured_output(SentimentAnalyser)

prompt = ChatPromptTemplate.from_messages([
    ("system", "Act as an expert sentiment analyser."),
    ("human", "Review: {review}")
])

review = input("Enter your review: ").strip()

messages = prompt.format_messages(
    review=review
)

try:
    response = structured_model.invoke(messages)

    print("\nSentiment:", response.sentiment)
    print("Confidence:", response.confidence)
    print("Reason:", response.reason)

    print("\nKeywords:")

    for index, word in enumerate(response.keywords, start=1):
        print(f"{index}. {word}")

    print("\nJSON Output:")
    print(response.model_dump_json(indent=4))

except (ValidationError, OutputParserException) as err:
    print("Invalid structured response:", err)