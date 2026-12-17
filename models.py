from database import Base
from sqlalchemy import (
    Column, Integer, String, Boolean, ForeignKey, DateTime, Float, UniqueConstraint, Text)
from sqlalchemy.sql import func



# Encryption
#https://github.com/alpden550/encrypt-decrypt-fields
from encrypt_decrypt_fields import EncryptedAlchemyBinaryField
import os
from dotenv import load_dotenv

load_dotenv()

secret_key = os.environ['encrypt_decrypt_fields_KEY']



# Default command for temperature measurement
# SOS - CHECK 
# default_command = '''
# import psutil

# temps = psutil.sensors_temperatures()
# cpu_usage = psutil.cpu_percent(interval=1)
# disk1 = psutil.disk_usage(path='/volume1/')
# disk2 = psutil.disk_usage(path='/volumeUSB1/usbshare/')
# fans = psutil.sensors_fans()

# print('cpu :', cpu_usage, '%')
# print('disk1 :', disk1.percent, '%')
# print('disk2 :', disk2.percent, '%')
# print('fans :', fans, 'rpm')
# '''

# Databases

class Devices(Base):
    __tablename__ = 'devices'

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String, unique=True, nullable=False)
    type = Column(String)
    connection_type = Column(String, nullable=False)
    #ssh
    host = Column(EncryptedAlchemyBinaryField(key=secret_key), nullable=True)
    username = Column(EncryptedAlchemyBinaryField(key=secret_key), nullable=True)
    password = Column(EncryptedAlchemyBinaryField(key=secret_key), nullable=True)
    port = Column(Integer, default=22, nullable=True)
    command = Column(String, nullable=False)
    #ble
    mac_address = Column(EncryptedAlchemyBinaryField(key=secret_key), nullable=True)
    #common
    refresh_time = Column(Integer, nullable=False)
    active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    UniqueConstraint('host', 'port')

# filter somehow ssh commands to be required, when connection_type is ssh
# and mac_address to be required when connection_type is ble

class MeasurementTime(Base):
    __tablename__ = 'measure_time'

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    device_id = Column(Integer, ForeignKey('devices.id', ondelete='CASCADE'), nullable=False)
    measurement_at = Column(DateTime(timezone=True), nullable=False)
    connection_error = Column(String, nullable=True)
    measurement_error = Column(Text, nullable=True)

class MeasurementValues(Base):
    __tablename__ = 'measure_values'

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    measurement_time_id = Column(Integer, ForeignKey('measure_time.id', ondelete='CASCADE'), nullable=False)
    label = Column(String, nullable=False)
    value = Column(Float, nullable=False)
    unit = Column(String, nullable=False)
    

