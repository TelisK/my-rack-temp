from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
import fetch_data
import models
from typing import Annotated, Optional
from database import engine, SessionLocal
from pydantic import BaseModel
from models import Devices
from datetime import datetime

app = FastAPI()

models.Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Decryption
from encrypt_decrypt_fields import Crypto
import os
from dotenv import load_dotenv

load_dotenv()

def decrypt(encrypted_data):
    secret_key = os.environ['encrypt_decrypt_fields_KEY']
    return Crypto(secret_key).decrypt_token(encrypted_data.password)


db_dependency = Annotated[Session, Depends(get_db)]

class DeviceCreate(BaseModel):
    name : str
    type : str
    host : str
    username : str
    password : str
    port : int = 22
    refresh_time : int
    command : str

class DeviceUpdate(BaseModel):
    name : Optional[str] = None
    type : Optional[str] = None
    host : Optional[str] = None
    username : Optional[str] = None
    password : Optional[str] = None
    port : Optional[int] = None
    refresh_time : Optional[int] = None
    command : Optional[str] = None

# create of DeviceResponse to hide the password from the response.
class DeviceResponse(BaseModel):
    id : int
    name : str
    type : str
    host : str
    username : str
    port : int = 22
    refresh_time : int
    command : str
    # next_measurement : datetime
    active : bool
    created_at : datetime

@app.get('/')
async def home(db: db_dependency):
    device_data = db.query(Devices).all()
    if not device_data:
        raise HTTPException(status_code=404, detail='No Devices')
    return device_data


@app.post('/add_device/')
async def add_device(device_create: DeviceCreate, db: db_dependency):
    new_device = Devices(**device_create.model_dump())

    db.add(new_device)
    db.commit()

@app.put('/device/{device_id}',response_model=DeviceResponse)
async def update_device(device_id: int, device_update: DeviceUpdate, db: db_dependency):
    device = db.query(Devices).filter(Devices.id == device_id).first()
    if not device:
        raise HTTPException(status_code=404, detail='Device not found')

    # exclude_unset=True can keep the unchanged cells
    for key, value in device_update.model_dump(exclude_unset=True).items():
        setattr(device, key, value)

    db.commit()
    db.refresh(device)

    return device

@app.delete('/delete_device/{device_id}')
async def delete_device(device_id: int, db: db_dependency):
    device_model = db.query(Devices).filter(Devices.id == device_id)
    if not device_model:
        raise HTTPException(status_code=404, detail='Device not found')

    device_model.delete()
    db.commit()

@app.post('/measurement/{device_id}')
async def measurement(device_id: int, db: db_dependency):
    device = db.query(Devices).filter(Devices.id == device_id).first()
    if not device:
        raise HTTPException(status_code=404, detail='Device not found')

    # πρ΄΄επει να δώ πώς θα περνάω το command. στην database στο Devices.

@app.post('/ssh_connection/')
async def ssh_connection():
    pass


@app.post('/ssh_disconnect/')
async def ssh_disconnect():
    pass


@app.get('/fetch_data/')
async def fetch_data():
    pass