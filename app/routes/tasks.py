from fastapi import HTTPException, APIRouter, Depends
from app.schemas import Tasks
from app.routes.auth import get_current_user
from sqlalchemy.orm import Session
from app.models import User

from app.models import Task as Task_model
from app.database import Sessionlocal



router = APIRouter()


#função para criar conexão com o banco de dados
def db_conect():

    db = Sessionlocal()

    try:
        yield db
    finally:
        db.close()




@router.post("/tasks")
def create_tasks(task: Tasks, db: Session = Depends(db_conect), user: User = Depends(get_current_user)):

    db_task = Task_model(name= task.name,
                         description= task.description,
                         done= task.done,
                         owner_id = user.id
                         )
    
    db.add(db_task)
    db.commit()
    db.refresh(db_task)

    return db_task




@router.get("/tasks")
def get_tasks(db: Session = Depends(db_conect), user: User = Depends(get_current_user), limit: int = 10, offset: int = 0):
    
    return db.query(Task_model).filter(Task_model.owner_id == user.id).offset(offset).limit(limit).all()




@router.get("/tasks/{id_task}")
def task_by_id(id_task: int, user: User = Depends(get_current_user), db: Session = Depends(db_conect)):

    task = db.query(Task_model).filter(Task_model.id == id_task and Task_model.owner_id == user.id).first()

    if not task:
        raise HTTPException(status_code= 404, detail= "Task not found")
    
    return task




@router.delete("/tasks/{id_task}")
def delete_task(id_task: int, db: Session = Depends(db_conect), user: User = Depends(get_current_user)):

    task = db.query(Task_model).filter(Task_model.id == id_task and Task_model.owner_id == user.id).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task no found")
    
    db.delete(task)
    db.commit()

    return{"message":"Task deleted!"}




@router.put("/tasks/{id_task}")
def update_task (id_task: int, new_task: Tasks, db: Session = Depends(db_conect), user: User = Depends(get_current_user)):

    task = db.query(Task_model).filter(Task_model.id == id_task and Task_model.owner_id == user.id).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    task.name = new_task.name
    task.description = new_task.description
    task.done = new_task.done

    db.commit()
    db.refresh(task)
    
    
    return task




