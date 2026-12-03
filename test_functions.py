import fetch_data
from dotenv import load_dotenv
import os


load_dotenv()

command = '''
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
# θα μπορούσα να φτιάξω dict data = {'cpu':psutil.cpu_percent(interval=1), klp klp}

hostname=os.getenv('host')
username=os.getenv('username')
password=os.getenv('password')
port=os.getenv('port')

my_temp = fetch_data.ssh_connection(host=hostname, usern=username, passw=password, port=port)

data, error = fetch_data.fetch_data(command=command, connection=my_temp)

print(data)
print(error)

fetch_data.ssh_disconect(my_temp)



mikrotik_command = "/system health print \n" \
"/system resource print"

mikrotik_host=os.getenv('mikrotik_host')
mikrotik_username=os.getenv('mikrotik_username')
mikrotik_password=os.getenv('mikrotik_password')

mikrotik_temp = fetch_data.ssh_connection(host=mikrotik_host, usern=mikrotik_username, passw=mikrotik_password)

mikrotik_data, mikrotik_error = fetch_data.fetch_data(
    command=mikrotik_command, connection=mikrotik_temp, python_command=False
)

print(mikrotik_data)
print(mikrotik_error)

fetch_data.ssh_disconect(mikrotik_temp)