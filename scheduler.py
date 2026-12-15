from apscheduler.schedulers.background import BackgroundScheduler
from models import Devices
from database import SessionLocal

scheduler = BackgroundScheduler()


def collect_devices():

    db = SessionLocal()
    try:
        devices = db.query(Devices).all()
    finally:
        db.close()

    devices_schedule={}

    for device in devices:
        if device.active:
            devices_schedule[device.id] = device.refresh_time

    
    return devices_schedule


def collect_measurements():
    
    # Διαβάζεις τις συσκευές από τη βάση
    # Ελέγχεις ποιες είναι ενεργές
    # Εκτελείς SSH measurement
    # Αποθηκεύεις τα αποτελέσματα
    pass

scheduler.add_job(
    collect_devices,
    'interval',
    seconds=60
)

scheduler.start()