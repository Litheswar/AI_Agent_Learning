from langchain_core.runnables import RunnableLambda, RunnableParallel

def double(number: int) -> int:
    return number*2

def square(number: int) -> int:
    return number ** 2

def add_ten(number: int)->int:
    return number + 10

parallel = RunnableParallel(
    double=RunnableLambda(double),
    squared=RunnableLambda(square),
    added=RunnableLambda(add_ten)
)

res = parallel.invoke(5)

print(res)