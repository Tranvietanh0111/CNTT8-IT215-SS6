from fastapi import FastAPI, HTTPException, status, Query
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI()

courses = [
    {"id": 1, "code": "PY101", "name": "Python Basic", "duration": 30, "fee": 3000000},
    {"id": 2, "code": "API101", "name": "FastAPI Basic", "duration": 24, "fee": 2500000},
    {"id": 3, "code": "JV101", "name": "Java Basic", "duration": 40, "fee": 4000000}
]

class CourseBase(BaseModel):
    code: str
    name: str = Field(..., min_length=1)
    duration: int = Field(..., gt=0)
    fee: float = Field(..., ge=0)

class CourseCreate(CourseBase):
    pass

class CourseUpdate(CourseBase):
    pass

@app.post("/courses", status_code=status.HTTP_201_CREATED)
def create_course(course: CourseCreate):
    for c in courses:
        if c["code"].lower() == course.code.lower():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Course code already exists"
            )
    
    new_id = max([c["id"] for c in courses], default=0) + 1
    
    new_course = {
        "id": new_id,
        "code": course.code,
        "name": course.name,
        "duration": course.duration,
        "fee": course.fee
    }
    courses.append(new_course)
    
    return {"message": "Course created successfully", "data": new_course}

@app.get("/courses")
def get_courses(
    keyword: Optional[str] = Query(None),
    min_fee: Optional[float] = Query(None),
    max_fee: Optional[float] = Query(None)
):
    filtered_courses = courses
    
    if keyword:
        kw_lower = keyword.lower()
        filtered_courses = [
            c for c in filtered_courses 
            if kw_lower in c["name"].lower() or kw_lower in c["code"].lower()
        ]
        
    if min_fee is not None:
        filtered_courses = [c for c in filtered_courses if c["fee"] >= min_fee]
        
    if max_fee is not None:
        filtered_courses = [c for c in filtered_courses if c["fee"] <= max_fee]
        
    return {"data": filtered_courses, "total": len(filtered_courses)}

@app.get("/courses/{course_id}")
def get_course_detail(course_id: int):
    for c in courses:
        if c["id"] == course_id:
            return {"data": c}
            
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, 
        detail="Course not found"
    )

@app.put("/courses/{course_id}")
def update_course(course_id: int, course_update: CourseUpdate):
    target_course = None
    target_index = -1
    
    for i, c in enumerate(courses):
        if c["id"] == course_id:
            target_course = c
            target_index = i
            break
            
    if target_course is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Course not found"
        )
        
    for c in courses:
        if c["code"].lower() == course_update.code.lower() and c["id"] != course_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Course code already exists in another course"
            )
            
    updated_data = course_update.model_dump()
    updated_data["id"] = course_id 
    
    courses[target_index] = updated_data
    
    return {"message": "Course updated successfully", "data": updated_data}

@app.delete("/courses/{course_id}")
def delete_course(course_id: int):
    for i, c in enumerate(courses):
        if c["id"] == course_id:
            deleted_course = courses.pop(i)
            return {"message": "Course deleted successfully", "data": deleted_course}
            
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, 
        detail="Course not found"
    )