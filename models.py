from database import Base



# DATABASE
# cpu_load(core1, core2 πώς μπορώ να το χωρίσω;)

# 1o table (device): id, name, type (router,server), host , username, password, port, refresh_time, next_measurement, active
# 2ο table (measurement_time): id, device_id, measurement_date, measurement_time
# 3o table (measurement_values): id, measurement_time_id, label (cpu/disk), value (number), , unit(%, C/F , Voltage)