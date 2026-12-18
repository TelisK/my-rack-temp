def code_to_oneline(code: str) -> str:
    return "\\n".join(code.strip().splitlines())

# our text
raw_code = """import psutil

temps = psutil.sensors_temperatures()
cpu_usage = psutil.cpu_percent(interval=1)
disk1 = psutil.disk_usage(path='/volume1/')
disk2 = psutil.disk_usage(path='/volumeUSB1/usbshare/')
fans = psutil.sensors_fans()

cpu_temp = temps['cpu-thermal'][0].current
result = {
    'cpu_usage': {'value': cpu_usage, 'unit': '%'},
    'disk1_usage': {'value': disk1.percent, 'unit': '%'},
    'disk2_usage': {'value': disk2.percent, 'unit': '%'},
    'fans': {'value': fans, 'unit': 'rpm'},
    'cpu_temp': {'value': f'{cpu_temp:.2f}', 'unit': '°C'}
}
print(result)"""

print(code_to_oneline(raw_code))

