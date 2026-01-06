from fastapi import APIRouter, HTTPException, Depends, UploadFile, File
import models, schmemas, auth
from db import SessionLocal, engine
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from sqlalchemy.orm import Session
from datetime import datetime
import os

router = APIRouter(prefix="/tasks", tags=["tasks"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()



@router.post('/create_task', response_model=schmemas.TaskResponse)
def create_task(task: schmemas.TaskCreate, db : Session= Depends(get_db)):
    try:
        new_task = models.Task(
            user_id=task.user_id,
            title=task.title,
            description=task.description,
            status=task.status,
            task_type=task.task_type,
            due_date=task.due_date,
            created_at=datetime.utcnow()
        )
        db.add(new_task)
        db.commit()
        db.refresh(new_task)

        return new_task
    except Exception as e:
        raise HTTPException(status_code=500, detail="An error occurred while creating the task")

@router.get('/get_tasks', response_model=list[schmemas.TaskResponse])
def get_tasks(db : Session= Depends(get_db)):
    tasks = db.query(models.Task).all()
    return tasks


@router.get('/get_task/{task_id}', response_model=schmemas.TaskResponse)
def get_task(task_id: int, db : Session= Depends(get_db)):  
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@router.delete('/delete_task/{task_id}')
def delete_task(task_id: int, db : Session= Depends(get_db)):   
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    db.delete(task)
    db.commit()
    return {"message": "Task deleted successfully"}


@router.post("/{task_id}/complete_task")
def complete_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    task.status = "COMPLETED"
    task.completed_at = datetime.utcnow()
    db.commit()
    db.refresh(task)
    return {"message": "Task marked as completed", "task": task}

@router.get("/get_tasks_analysis")
def get_tasks_analysis(db: Session = Depends(get_db)):
    total_tasks = db.query(models.Task).count()
    completed_tasks = db.query(models.Task).filter(models.Task.status == "completed").count()
    pending_tasks = db.query(models.Task).filter(models.Task.status != "completed").count()
    overdue_tasks = db.query(models.Task).filter(
        models.Task.due_date < datetime.utcnow(),
    ).count()
    return {
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "pending_tasks": pending_tasks,
        "overdue_tasks": overdue_tasks
    }


@router.post("/{task_id}/attach_file")
def attach_file(task_id: int, file: UploadFile = File(...), db: Session = Depends(get_db)):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    extension = file.filename.split(".")[-1] in ("jpg", "jpeg", "png", "gif", "pdf", "docx", "txt")
    if not extension:
        raise HTTPException(status_code=400, detail="Invalid file type")
    
    content = file.file.read()
    if len(content) > 5 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File size exceeds limit of 5MB")
    
    os.makedirs("attachments", exist_ok=True)
    file_path = f"attachments/task_{task_id}_{file.filename}"
    with open(file_path, "wb") as f:
        f.write(content)

    
    return {"filename": file.filename, "content_size": len(content)}