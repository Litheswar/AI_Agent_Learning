
from pydantic import BaseModel

class Student(BaseModel):
    name: str
    age: int
    skills: list[str]

student = Student(
    name="Arun",
    age=22,
    skills=["Python", "Java"]
)

print(student)
print(student.name)
print(student.age)
print(student.skills)
