
from langchain_core.runnables import RunnableLambda


def double(number: int) -> int:
    return number * 2


def add_ten(number: int) -> int:
    return number + 10


def square(number: int) -> int:
    return number ** 2


step1 = RunnableLambda(double)
step2 = RunnableLambda(add_ten)
step3 = RunnableLambda(square)

chain = step1 | step2 | step3

result = chain.invoke(5)

print("Chain type:", type(chain).__name__)
print("Result:", result)
