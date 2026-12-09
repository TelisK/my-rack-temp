from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
import fetch_data
import models
from database import engine, SessionLocal
from pydantic import BaseModel
from models import Devices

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

secret_key = os.environ['encrypt_decrypt_fields_KEY']

'''demo = session.query(Demo).first()
Crypto(secret_key).decrypt_token(demo.password)  
'''

class DeviceCreate(BaseModel):
    name : str
    type : str
    host : str
    username : str
    password : str
    port : str = 22
    refresh_time : int


@app.get('/')
async def home(db: Session = Depends(get_db)):
    data = db.query(Devices).all()
    if not data:
        raise HTTPException(status_code=404, detail='No Devices')
    return data


@app.post('/add_device/')
async def add_device(device_create: DeviceCreate, db: Session = Depends(get_db)):
    new_device = Devices(**device_create.model_dump())

    db.add(new_device)
    db.commit()

@app.get('/device/{device_id}')
async def read_device():
    pass


@app.delete('/delete_device/{device_id}')
async def delete_device():
    pass


@app.post('/ssh_connection/')
async def ssh_connection():
    pass


@app.post('/ssh_disconnect/')
async def ssh_disconnect():
    pass


@app.get('/fetch_data/')
async def fetch_data():
    pass