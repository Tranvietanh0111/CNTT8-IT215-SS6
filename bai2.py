from fastapi import FastAPI, HTTPException, status, Query
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI()

students = [
    {"id": 1, "code": "SV001", "name": "Nguyen Van A", "email": "a@gmail.com", "age": 20},
    {"id": 2, "code": "SV002", "name": "Tran Thi B", "email": "b@gmail.com", "age": 22},
    {"id": 3, "code": "SV003", "name": "Le Van C", "email": "c@gmail.com", "age": 18}
]

class StudentBase(BaseModel):
    code: str
    name: str = Field(..., min_length=1)
    email: str = Field(..., min_length=1)
    age: int = Field(..., gt=0)

class StudentCreate(StudentBase):
    pass

class StudentUpdate(StudentBase):
    pass

@app.post("/students", status_code=status.HTTP_201_CREATED)
def create_student(student: StudentCreate):
    for s in students:
        if s["code"].lower() == student.code.lower():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Student code already exists"
            )
    
    new_id = max([s["id"] for s in students], default=0) + 1
    
    new_student = {
        "id": new_id,
        "code": student.code,
        "name": student.name,
        "email": student.email,
        "age": student.age
    }
    students.append(new_student)
    
    return {"message": "Student created successfully", "data": new_student}

@app.get("/students")
def get_students(
    keyword: Optional[str] = Query(None),
    min_age: Optional[int] = Query(None),
    max_age: Optional[int] = Query(None)
):
    filtered_students = students
    
    if keyword:
        kw_lower = keyword.lower()
        filtered_students = [
            s for s in filtered_students 
            if kw_lower in s["name"].lower() or kw_lower in s["code"].lower() or kw_lower in s["email"].lower()
        ]
        
    if min_age is not None:
        filtered_students = [s for s in filtered_students if s["age"] >= min_age]
        
    if max_age is not None:
        filtered_students = [s for s in filtered_students if s["age"] <= max_age]
        
    return {"data": filtered_students, "total": len(filtered_students)}

@app.get("/students/{student_id}")
def get_student_detail(student_id: int):
    for s in students:
        if s["id"] == student_id:
            return {"data": s}
            
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, 
        detail="Student not found"
    )

@app.put("/students/{student_id}")
def update_student(student_id: int, student_update: StudentUpdate):
    target_student = None
    target_index = -1
    
    for i, s in enumerate(students):
        if s["id"] == student_id:
            target_student = s
            target_index = i
            break
            
    if target_student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Student not found"
        )
        
    for s in students:
        if s["code"].lower() == student_update.code.lower() and s["id"] != student_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Student code already exists in another student"
            )
            
    updated_data = student_update.model_dump()
    updated_data["id"] = student_id 
    
    students[target_index] = updated_data
    
    return {"message": "Student updated successfully", "data": updated_data}

@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    for i, s in enumerate(students):
        if s["id"] == student_id:
            deleted_student = students.pop(i)
            return {"message": "Student deleted successfully", "data": deleted_student}
            
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, 
        detail="Student not found"
    )