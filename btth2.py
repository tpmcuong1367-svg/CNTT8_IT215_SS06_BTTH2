from fastapi import FastAPI, HTTPException, status, Query
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI()

students = [
    {"id": 1, "code": "SV001", "name": "Nguyen Van A", "email": "a@gmail.com", "age": 20},
    {"id": 2, "code": "SV002", "name": "Tran Thi B", "email": "b@gmail.com", "age": 22},
    {"id": 3, "code": "SV003", "name": "Le Van C", "email": "c@gmail.com", "age": 18}
]

class StudentCreateUpdate(BaseModel):
    code: str = Field(..., min_length=1)
    name: str = Field(..., min_length=1)
    email: str = Field(..., min_length=1)
    age: int = Field(..., gt=0)

@app.post("/students", status_code=status.HTTP_201_CREATED)
def create_student(student_data: StudentCreateUpdate):
    for s in students:
        if s["code"].upper() == student_data.code.upper():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Student code already exists"
            )
            
    new_id = max([s["id"] for s in students]) + 1 if students else 1
    new_student = {
        "id": new_id,
        "code": student_data.code,
        "name": student_data.name,
        "email": student_data.email,
        "age": student_data.age
    }
    students.append(new_student)
    return {
        "message": "Student created successfully",
        "data": new_student
    }

@app.get("/students")
def get_students(
    keyword: Optional[str] = Query(None),
    min_age: Optional[int] = Query(None),
    max_age: Optional[int] = Query(None)
):
    filtered_students = students
    
    if keyword:
        keyword_lower = keyword.lower()
        filtered_students = [
            s for s in filtered_students
            if keyword_lower in s["name"].lower() or 
               keyword_lower in s["code"].lower() or 
               keyword_lower in s["email"].lower()
        ]
        
    if min_age is not None:
        filtered_students = [s for s in filtered_students if s["age"] >= min_age]
        
    if max_age is not None:
        filtered_students = [s for s in filtered_students if s["age"] <= max_age]
        
    return filtered_students

@app.get("/students/{student_id}")
def get_student_detail(student_id: int):
    for s in students:
        if s["id"] == student_id:
            return s
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Student not found"
    )

@app.put("/students/{student_id}")
def update_student(student_id: int, student_data: StudentCreateUpdate):
    target_student = None
    for s in students:
        if s["id"] == student_id:
            target_student = s
            break
            
    if not target_student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )
        
    for s in students:
        if s["id"] != student_id and s["code"].upper() == student_data.code.upper():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Student code already exists"
            )
            
    target_student["code"] = student_data.code
    target_student["name"] = student_data.name
    target_student["email"] = student_data.email
    target_student["age"] = student_data.age
    
    return {
        "message": "Student updated successfully",
        "data": target_student
    }

@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    for index, s in enumerate(students):
        if s["id"] == student_id:
            deleted_student = students.pop(index)
            return {
                "message": "Student deleted successfully",
                "data": deleted_student
            }
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Student not found"
    )