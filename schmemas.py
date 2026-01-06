from pydantic import BaseModel, validator
from datetime import datetime
from typing import Optional

class UserCreate(BaseModel):
    name: str
    email: str
    password: str

class Tocken(BaseModel):
    access_tocken: str


class TaskCreate(BaseModel):
    title: str
    user_id: int
    description: str
    status: str
    task_type: str
    due_date: Optional[datetime]
    
    @validator("due_date",pre=True)
    def parse_due_date(cls,value):
        if value is None:
            return value
        if isinstance(value, datetime):
            return value
        if isinstance(value,str):
            formats = ['%d-%m-%Y', '%Y-%m-%d', '%Y/%m/%d', '%d/%m/%Y']
            for fmt in formats:
                try:
                    return datetime.strptime(value, fmt)
                except ValueError:
                    continue
            return datetime.fromisoformat(value)
        raise ValueError("Invalid date, use following formats: 'DD-MM-YYYY', 'YYYY-MM-DD', 'YYYY/MM/DD', 'DD/MM/YYYY' or ISO format")
        return value

class TaskResponse(BaseModel):
    id: int
    user_id: int
    title: str
    description: str
    status: str
    task_type: str
    due_date: Optional[datetime]
    created_at: Optional[datetime]
    completed_at: Optional[datetime]

    class Config:
        orm_mode = True