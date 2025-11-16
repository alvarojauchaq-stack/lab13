from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from database import users_db

app = FastAPI(title="Auth Service")

class UserRegister(BaseModel):
    email: str
    password: str
    nombre: str
    matricula: str
    ciclo: str
    carrera: str

class UserLogin(BaseModel):
    email: str
    password: str

@app.post("/signup")
def signup(data: UserRegister):
    if data.email in users_db:
        raise HTTPException(status_code=400, detail="Usuario ya existe")
    
    users_db[data.email] = data.dict()
    return {"message": "Registro exitoso"}

@app.post("/login")
def login(data: UserLogin):
    user = users_db.get(data.email)
    if not user or user["password"] != data.password:
        raise HTTPException(status_code=401, detail="Credenciales inválidas")
    
    return {"message": "Login correcto", "user": user}
