from fastapi import FastAPI, status, HTTPException, Request
from pydantic import BaseModel, Field
from typing import Optional, Any
from datetime import datetime

app = FastAPI()


class CreateCourse(BaseModel):
    course_name: str = Field(..., min_length=5)
    duration_hours: int = Field(..., gt=0)
    price: int = Field(..., ge=0)


class BaseResponse(BaseModel):
    status_code: int
    message: str
    data: Optional[Any]
    errors: Optional[Any]
    timestamp: str
    path: str


courses_db = [
    {"id": 1, "course_name": "FastAPI Masterclass", "duration_hours": 32, "price": 1500000, "status": "active", "created_at": "2026-07-01T02:00:00Z"},
    {"id": 2, "course_name": "NextJS Next-Level", "duration_hours": 45, "price": 1800000, "status": "active", "created_at": "2026-07-01T03:15:00Z"}
]



def create_response(req: Request, status_code: int, message: str, data=None, errors=None):
    return BaseResponse(
        status_code=status_code,
        message=message,
        data=data,
        errors=errors,
        timestamp=datetime.now().isoformat(),
        path=req.url.path
    )


@app.get("/courses")
def get_all_course(request: Request):
    return create_response(request,status.HTTP_200_OK,"Lấy danh sách khóa học thành công!",courses_db)

@app.post("/courses", status_code=status.HTTP_201_CREATED)
def create_course(request: Request, new_course: CreateCourse):

    for course in courses_db:
        if course["course_name"].lower() == new_course.course_name.lower():
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Tên khóa học đã tồn tại!")
    course = {
        "id": len(courses_db) + 1,
        "course_name": new_course.course_name,
        "duration_hours": new_course.duration_hours,
        "price": new_course.price,
        "status": "active",
        "created_at": datetime.now().isoformat()
    }

    courses_db.append(course)

    return create_response(request,status.HTTP_201_CREATED,"Tạo mới khóa học thành công!",course)


@app.delete("/courses/{course_id}")
def delete_course(course_id: int, request: Request):
    for course in courses_db:
        if course["id"] == course_id:
            courses_db.remove(course)
            return create_response(request,status.HTTP_200_OK,"Xóa khóa học thành công!")

    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Không tìm thấy khóa học!")