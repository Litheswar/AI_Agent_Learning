
from pydantic import BaseModel

class Student(BaseModel):
    name: str
    age: int

data = {
    "name": "Arun",
    "age": 22
}

student = Student.model_validate(data)

print(student)
print(type(student))

dictionary = student.model_dump()
print(dictionary)

json_data = student.model_dump_json()
print(json_data)
