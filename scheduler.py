from apscheduler.schedulers.background import BackgroundScheduler
from models import Devices, MeasurementTime, MeasurementValues
from database import SessionLocal
from fetch_data import ssh_connection, fetch_data
from decrypt import decrypt_host, decrypt_pass, decrypt_user
from datetime import datetime

def str_to_dict(string: str) -> dict:
    import ast
    return ast.literal_eval(string)

scheduler = BackgroundScheduler()


def collect_devices():

    db = SessionLocal()
    try:
        devices = db.query(Devices).filter(Devices.active == True).all()
    finally:
        db.close()

    devices_schedule={}

    for device in devices:
        devices_schedule[device.id] = device.refresh_time

    
    return devices_schedule


def collect_measurements(device_id: int):

    db = SessionLocal()
    try:
        device = db.query(Devices).filter(Devices.id == device_id).first()
    finally:
        db.close()

    ssh = ssh_connection(decrypt_host(device), decrypt_user(device), decrypt_pass(device), device.port)


    if ssh is None:
        measurement_time = MeasurementTime(
            device_id = device.id,
            measurement_at = datetime.now(),
            connection_error = 'SSH connection failed'
        )
        db.add(measurement_time)
        db.commit()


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


def schedule_measurements():

    devices_schedule = collect_devices()

    jobs = scheduler.get_jobs()


    if not devices_schedule == {} and jobs == []:
        for key, value in devices_schedule.items():
            scheduler.add_job(
                            id=str(key),
                            func=collect_measurements,
                            trigger='interval',
                            seconds=value,
                            args=[key], # sends the key to collect_measurements
                            max_instances=1,
                        )


    elif devices_schedule == {} and not jobs == []:
        for job in jobs:
            if job.id.isnumeric():
                scheduler.remove_job(
                    job_id=job.id
                )


    elif not devices_schedule == {} and not jobs == []:
        # remove one or more jobs
        for job in jobs:
            if job.id.isnumeric():
                if int(job.id) not in devices_schedule:
                    scheduler.remove_job(
                        id=job.id
                    )

        for key, value in devices_schedule.items():
            # add new job that's not exists
            if scheduler.get_job(str(key)) is None:
                scheduler.add_job(
                    id=str(key),
                    func=collect_measurements,
                    trigger='interval',
                    seconds=value,
                    args=[key], # sends the key to collect_measurements
                    max_instances=1
                )
            else:
                # update job's seconds
                job = scheduler.get_job(str(key))  # my_task (trigger: interval[0:00:05], pending)
                job_seconds = job.trigger.interval.total_seconds()

                if job_seconds != float(value):
                    scheduler.reschedule_job(
                        job_id=str(key),
                        trigger='interval',
                        seconds=value
                    )

    # elif devices_schedule == {} and jobs == []:


scheduler.add_job(
    id='collect',
    func=collect_devices,
    trigger='interval',
    seconds=60
)

