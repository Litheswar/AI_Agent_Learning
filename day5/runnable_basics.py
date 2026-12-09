
from langchain_core.runnables import RunnableLambda


def double_number(number: int) -> int:
    return number * 2


runnable = RunnableLambda(double_number)

result = runnable.invoke(5)
print("Single result:", result)

results = runnable.batch([1, 2, 3, 4])
print("Batch results:", results)
