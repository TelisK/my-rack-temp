from fastapi import FastAPI
import fetch_data

app = FastAPI()


@app.get('/')
async def home():
    return {"message": "Το API τρέχει κανονικά!"}


@app.get('/add_device/')
async def add_device():
    pass


@app.get('/devices/')
async def devices():
    pass


@app.get('/ssh_connection/')
async def ssh_connection():
    pass


@app.get('/ssh_disconnect/')
async def ssh_disconnect():
    pass


@app.get('/fetch_data/')
async def fetch_data():
    pass