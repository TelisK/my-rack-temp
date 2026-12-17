from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from fetch_data import ssh_connection, fetch_data
from decrypt import decrypt_host, decrypt_user, decrypt_pass
import models
from typing import Annotated, Optional
from database import engine, SessionLocal
from pydantic import BaseModel
from models import Devices, MeasurementTime, MeasurementValues
from datetime import datetime
# Scheduler
from apscheduler.schedulers.background import BackgroundScheduler
from contextlib import asynccontextmanager
from scheduler import scheduler, schedule_measurements
# Known hosts
import paramiko
import os


@asynccontextmanager
async def background_schedule(app: FastAPI):
    scheduler.add_job(
        id='schedule_measurements',
        func=schedule_measurements,
        trigger='interval',
        seconds=60,
    )

    scheduler.start()

    schedule_measurements()  # first check

    yield

    scheduler.shutdown()



app = FastAPI(lifespan=background_schedule)


models.Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]


def str_to_dict(string: str) -> dict:
    import ast
    return ast.literal_eval(string)


class DeviceCreate(BaseModel):
    name : str
    type : str
    connection_type : str
    host : str
    username : str
    password : str
    port : int = 22
    command : str
    mac_address : str
    refresh_time : int
    active : bool

class DeviceUpdate(BaseModel):
    name : Optional[str] = None
    type : Optional[str] = None
    connection_type : Optional[str] = None
    host : Optional[str] = None
    username : Optional[str] = None
    password : Optional[str] = None
    port : Optional[int] = None
    command : Optional[str] = None
    mac_address : Optional[str] = None
    refresh_time : Optional[int] = None
    active: Optional[bool] = None

# create of DeviceResponse to hide the password from the response.
class DeviceResponse(BaseModel):
    id : int
    name : str
    type : str
    connection_type : str
    host : str
    username : str
    port : int = 22
    command : str
    mac_address : str
    refresh_time : int
    active : bool
    created_at : datetime

@app.get('/')
async def home(db: db_dependency):
    '''Returns all the devices.'''

    device_data = db.query(Devices).all()
    if not device_data:
        raise HTTPException(status_code=404, detail='No Devices')
    return device_data


@app.post('/add_device/')
async def add_device(device_create: DeviceCreate, db: db_dependency):
    '''Adds new device to the database.'''

    new_device = Devices(**device_create.model_dump())

    db.add(new_device)
    db.commit()

@app.post('/initialize_device/ssh_known_devices/{device_id}')
async def ssh_known_hosts(device_id:int, db: db_dependency):
    device = db.query(Devices).filter(Devices.id == device_id).first()

    try:
        client = paramiko.SSHClient()
        client.load_host_keys(os.path.expanduser('~/.ssh/known_hosts'))
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(hostname=decrypt_host(device),username =decrypt_user(device),password=decrypt_pass(device))

        return {'result':'success'}

    except Exception as e:
        return {'error':f'There was an error: {e}'}


# Doesn't work properly in all cases.
@app.post('/initialize_device/install_psutil/{device_id}')
async def install_psutil(device_id:int, db: db_dependency):
    device = db.query(Devices).filter(Devices.id == device_id).first()

    ssh = ssh_connection(decrypt_host(device), decrypt_user(device), decrypt_pass(device), device.port)
    
    stdin, stdout, stderr = ssh.exec_command('sudo -S apt install -y python3-psutil')
    stdin.write(decrypt_pass(device) + '\n')
    stdin.close()

    result = stdout.channel.recv_exit_status()
    error = stderr.read().decode()
    if result == 0:
        result = 'success'
        error = 'no errors'
    return {'error':error,'result':result}


# Make another endpoint for reading all sensors? give the user the command, 
# or the names to help write the correct command.

@app.put('/devices/{device_id}',response_model=DeviceResponse)
async def update_device(device_id: int, device_update: DeviceUpdate, db: db_dependency):
    '''Updates a device located on the database.'''

    device = db.query(Devices).filter(Devices.id == device_id).first()
    if not device:
        raise HTTPException(status_code=404, detail='Device not found')

    # exclude_unset=True can keep the unchanged cells
    for key, value in device_update.model_dump(exclude_unset=True).items():
        setattr(device, key, value)

    db.commit()
    db.refresh(device)

    return device

@app.delete('/devices/{device_id}')
async def delete_device(device_id: int, db: db_dependency):
    '''Deletes a device from the database.'''
    device_model = db.query(Devices).filter(Devices.id == device_id)
    if not device_model:
        raise HTTPException(status_code=404, detail='Device not found')

    device_model.delete()
    db.commit()

@app.post('/devices/{device_id}/measurement')
async def measurement(device_id: int, db: db_dependency):
    '''Returns the measurement of a device.'''

    device = db.query(Devices).filter(Devices.id == device_id).first()
    if not device:
        raise HTTPException(status_code=404, detail='Device not found')
    
    try:
        ssh = ssh_connection(decrypt_host(device), decrypt_user(device), decrypt_pass(device), device.port)

    except Exception as e:

        measurement_time = MeasurementTime(
            device_id = device.id,
            measurement_at = datetime.now(),
            connection_error = {'error':f'SSH connection error. {e}'}
        )
        db.add(measurement_time)
        db.commit()

        raise HTTPException(status_code=502, detail={'error':f'SSH connection error. {e}'})
    
    is_python = True
    if 'mikrotik' in device.name.lower() or 'mikrotik' in device.type.lower():
        is_python = False

        mikrotik_data, mikrotik_error = fetch_data(ssh, device.command, python_command=is_python)

        # On mikrotik, errors shows on mikrotik_data as string and not on mikrotik error
        if mikrotik_error or not mikrotik_data.lstrip().startswith('voltage'):

            error_detail = mikrotik_error if mikrotik_error else (mikrotik_data if mikrotik_data else 'no data')

            measurement_time = MeasurementTime(
                            device_id = device.id,
                            measurement_at = datetime.now(),
                            measurement_error = f'Measurement Error: {error_detail}'
                        )
            
            db.add(measurement_time)
            db.commit()

            raise HTTPException(status_code=502, detail=f'Measurement Error: {error_detail}')
        else:

            mikrotik_dict = {}

            mikrotik_data_split = mikrotik_data.split()
            for i, data in enumerate(mikrotik_data_split):
                if data == 'voltage:':
                    mikrotik_dict[data] = {
                        'value': mikrotik_data_split[i+1][:-1],
                        'unit': mikrotik_data_split[i+1][-1]
                    }
                elif data == 'temperature:':
                    mikrotik_dict[data] = {
                        'value': mikrotik_data_split[i+1][:-1],
                        'unit': mikrotik_data_split[i+1][-1]
                    }
                elif data == 'cpu-load:':
                    mikrotik_dict[data] = {
                        'value': mikrotik_data_split[i+1][:-1],
                        'unit': mikrotik_data_split[i+1][-1]
                    }
    
            measurement_time = MeasurementTime(
                device_id = device.id,
                measurement_at = datetime.now()
            )
            db.add(measurement_time)
            db.commit()
            db.refresh(measurement_time) # gain access to measurement_time.id

            for label, info in mikrotik_dict.items():
                measurement = MeasurementValues(
                    measurement_time_id = measurement_time.id,
                    label = label,
                    value = info['value'],
                    unit = info['unit']
                )
                db.add(measurement)

            db.commit()

            return mikrotik_dict

        
    elif ('xiaomi' in device.name.lower() and 'monitor' in device.name.lower() or
        'xiaomi' in device.type.lower() and 'monitor' in device.type.lower()):
        pass


    else:

        data, error = fetch_data(ssh, device.command, python_command=is_python)

        if error:
            measurement_time = MeasurementTime(
                device_id = device.id,
                measurement_at = datetime.now(),
                measurement_error = f'Measurement Error : {error or 'no data'}'
            )
            db.add(measurement_time)
            db.commit()

            raise HTTPException(status_code=502, detail=f'Measurement Error : {error or 'no data'}')

        else:

            measurement_time = MeasurementTime(
                device_id = device.id,
                measurement_at = datetime.now()
            )
            db.add(measurement_time)
            db.commit()
            db.refresh(measurement_time) # gain access to measurement_time.id

            data = str_to_dict(data) # convert the result

            for label, info in data.items():
                measurement = MeasurementValues(
                    measurement_time_id = measurement_time.id,
                    label = label,
                    value = float(info[:-1]),
                    unit = info[-1]
                )
                db.add(measurement)
                
            db.commit()


            return data


@app.get('/devices/{device_id}/measurements')
def get_measurements_by_id(device_id: int, db: db_dependency):
    '''Returns all the measurements by device, filtered by device id.'''

    # device_data = db.query(MeasurementValues).join(MeasurementTime).filter(MeasurementTime.device_id==device_id).all()
    device_data = db.query(MeasurementTime).filter(
        MeasurementTime.device_id==device_id
    ).order_by(MeasurementTime.measurement_at.desc()).all()

    if not device_data:
        raise HTTPException(status_code=402, detail='Device not found')

    result = []
    
    for measurement in device_data:
        device_measurement = db.query(MeasurementValues).filter(MeasurementValues.measurement_time_id == measurement.id).all()

        result.append({
            'measurement_at': measurement.measurement_at,
            'connection_error': measurement.connection_error,
            'measurement_error': measurement.measurement_error,
            'measurements': [
                {
                    'label': value.label,
                    'value': value.value,
                    'unit': value.unit
                }
                for value in device_measurement
            ]
        })
    return result





@app.get('/devices/latest_measurements')
def latest_measurements(db: db_dependency):
    '''Returns the latest 50 measurements for all devices.'''

    devices = db.query(Devices).all()

    result = []
    for device in devices:
        measure_time = db.query(MeasurementTime).filter(
            MeasurementTime.device_id == device.id
        ).order_by(MeasurementTime.measurement_at.desc()).limit(50).all()

        for measure_t in measure_time:
            measure_value = db.query(MeasurementValues).filter(MeasurementValues.measurement_time_id == measure_t.id).all()
        
            for measure in measure_value:

                result.append({
                    'device_name':device.name,
                    'device_type':device.type,
                    'measurements': [{
                        'measurement_at': measure_t.measurement_at,
                        'connection_error': measure_t.connection_error,
                        'measurement_error': measure_t.measurement_error,
                        'values':[{
                            'label': measure.label,
                            'value': measure.value,
                            'unit': measure.unit
                        }]
                    }]
                })

    return result



@app.get('/devices/monitoring')
async def monitoring():
    jobs = scheduler.get_jobs()

    result = {}
    for job in jobs:
        result[job.id] = {
            'job_next_run': job.next_run_time,
               'job_seconds': job.trigger.interval.total_seconds()
        }
               
    return result