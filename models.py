from database import Base
from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, TIMESTAMP, Time, Date, Float
from sqlalchemy.sql import func

class Devices(Base):
    __tablename__ = 'devices'

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String, unique=True)
    type = Column(String)
    host = Column(String, unique=True)
    username = Column(String)
    password = Column(String)
    port = Column(Integer, default=22)
    refresh_time = Column(Time)
    next_measurement = Column(Time)
    active = Column(Boolean)
    added_on = Column(TIMESTAMP, server_default=func.now(), onupdate=func.current_timestamp())


class MeasurementTime(Base):
    __tablename__ = 'measure_time'

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    device_id = Column(Integer, ForeignKey('devices.id', ondelete='CASCADE'))
    measurement_date = Column(Date)
    measurement_time = Column(Time)

class MeasurementValues(Base):
    __tablename__ = 'measure_values'

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    measurement_time_id = Column(Integer, ForeignKey('measure_time.id', ondelete='CASCADE'))
    label = Column(String)
    value = Column(Float)
    unit = Column(String)


# DATABASE
# cpu_load(core1, core2 πώς μπορώ να το χωρίσω;)

# 1o table (device): id, name, type (router,server), host , username, password, port, refresh_time, next_measurement, active
# 2ο table (measurement_time): id, device_id, measurement_date, measurement_time
# 3o table (measurement_values): id, measurement_time_id, label (cpu/disk), value (number), , unit(%, C/F , Voltage)