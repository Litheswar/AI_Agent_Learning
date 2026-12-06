
from pydantic import BaseModel, Field

class Student(BaseModel):
    name: str = Field(min_length=1)

    age: int = Field(
        ge=0,
        le=120,
        description="Age of the student"
    )

    skills: list[str] = Field(min_length=1)

student = Student(
    name="Arun",
    age=22,
    skills=["Python"]
)

print(student)
