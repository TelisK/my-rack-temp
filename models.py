from database import Base
from sqlalchemy import (
    Column, Integer, String, Boolean, ForeignKey, DateTime, Float, UniqueConstraint)
from sqlalchemy.sql import func



# Encryption
#https://github.com/alpden550/encrypt-decrypt-fields
from encrypt_decrypt_fields import EncryptedAlchemyBinaryField
import os
from dotenv import load_dotenv

load_dotenv()

secret_key = os.environ['encrypt_decrypt_fields_KEY']



# Default command for temperature measurement
default_command = '''
import psutil

temps = psutil.sensors_temperatures()
cpu_usage = psutil.cpu_percent(interval=1)
disk1 = psutil.disk_usage(path='/volume1/')
disk2 = psutil.disk_usage(path='/volumeUSB1/usbshare/')
fans = psutil.sensors_fans()

print('cpu :', cpu_usage, '%')
print('disk1 :', disk1.percent, '%')
print('disk2 :', disk2.percent, '%')
print('fans :', fans, 'rpm')
'''

# Databases

class Devices(Base):
    __tablename__ = 'devices'

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String, unique=True, nullable=False)
    type = Column(String)
    host = Column(EncryptedAlchemyBinaryField(key=secret_key), nullable=False)
    username = Column(EncryptedAlchemyBinaryField(key=secret_key), nullable=False)
    password = Column(EncryptedAlchemyBinaryField(key=secret_key), nullable=False)
    port = Column(Integer, default=22, nullable=False)
    refresh_time = Column(Integer, nullable=False)
    command = Column(String, default=default_command, nullable=False)
    next_measurement = Column(DateTime(timezone=True), nullable=True)
    active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    UniqueConstraint('host', 'port')

# Συνάρτηση που να δημιουργεί αυτόματα το next measurement, και να γυρίσει σε nullable=False.
# UPDATE: ΙΣΩΣ ΝΑ ΜΗΝ ΧΡΕΙΑΣΤΕΙ ΤΟ next measurement. ΕΑΝ ΧΡΕΙΑΖΕΤΑΙ ΙΣΩΣ ΠΡΕΠΕΙ ΝΑ ΠΑΕΙ ΣΤΟ MODEL MeasurementTime.

class MeasurementTime(Base):
    __tablename__ = 'measure_time'

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    device_id = Column(Integer, ForeignKey('devices.id', ondelete='CASCADE'), nullable=False)
    measurement_at = Column(DateTime(timezone=True), nullable=False)

class MeasurementValues(Base):
    __tablename__ = 'measure_values'

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    measurement_time_id = Column(Integer, ForeignKey('measure_time.id', ondelete='CASCADE'), nullable=False)
    label = Column(String, nullable=False)
    value = Column(Float, nullable=False)
    unit = Column(String, nullable=False)


# DATABASE
# cpu_load(core1, core2 πώς μπορώ να το χωρίσω;)

# 1o table (device): id, name, type (router,server), host , username, password, port, refresh_time, next_measurement, active
# 2ο table (measurement_time): id, device_id, measurement_date, measurement_time
# 3o table (measurement_values): id, measurement_time_id, label (cpu/disk), value (number), , unit(%, C/F , Voltage)