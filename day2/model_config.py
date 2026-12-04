from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

prompt = "Suggest three creative names for an AI startup"

for temperature in [0.1, 1.0]:
    model = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        temperature=temperature,
        max_tokens=1024,
        timeout=30,
        max_retries=2
    )
    
    response = model.invoke(prompt)
    
    print(f"\nTemperature: {temperature}")
    print(response.text)
    print("Token usage:", response.usage_metadata)