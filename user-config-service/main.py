from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from database import config_db

app = FastAPI(title="User Config Service")

class UserConfig(BaseModel):
    email: str
    dark_mode: bool = False
    notificaciones_email: bool = True
    notificaciones_push: bool = False

@app.post("/save")
def save_config(data: UserConfig):
    config_db[data.email] = data.dict()
    return {"message": "Configuración guardada"}

@app.get("/get/{email}")
def get_config(email: str):
    if email not in config_db:
        raise HTTPException(status_code=404, detail="Usuario no tiene configuración")
    return config_db[email]
