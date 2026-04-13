from pydantic import BaseModel




class Tasks(BaseModel):
    name: str
    description: str
    done: bool = False




class create_user(BaseModel):
    email: str
    password: str




class login_user(BaseModel):
    email: str
    password: str