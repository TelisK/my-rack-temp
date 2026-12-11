import fetch_data
from dotenv import load_dotenv
import os


load_dotenv()

command1 = '''
import psutil

temps = psutil.sensors_temperatures()
cpu_usage = psutil.cpu_percent(interval=1)
disk1 = psutil.disk_usage(path='/volume1/')
disk2 = psutil.disk_usage(path='/volumeUSB1/usbshare/')
fans = psutil.sensors_fans()

print('cpu :', cpu_usage, '%')
print('disk1 :', disk1.percent, '%')
print('disk2 :', disk2.percent, '%')
print('disk3 :', disk3.percent, '%')
print('fans :', fans, 'rpm')
'''

command = '''
import psutil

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
print(result)
'''



hostname=os.getenv('host')
username=os.getenv('username')
password=os.getenv('password')
port=os.getenv('port')

my_temp = fetch_data.ssh_connection(host=hostname, usern=username, passw=password, port=port)

data, error = fetch_data.fetch_data(command=command, connection=my_temp)

print(data)
print(error)

fetch_data.ssh_disconnect(my_temp)



mikrotik_command = "/system health print \n" \
"/system resource print"

mikrotik_host=os.getenv('mikrotik_host')
mikrotik_username=os.getenv('mikrotik_username')
mikrotik_password=os.getenv('mikrotik_password')

mikrotik_temp = fetch_data.ssh_connection(host=mikrotik_host, usern=mikrotik_username, passw=mikrotik_password)

mikrotik_data, mikrotik_error = fetch_data.fetch_data(
    command=mikrotik_command, connection=mikrotik_temp, python_command=False
)

mikrotik_dict = {}
if mikrotik_error:
    mikrotik_dict['error'] = mikrotik_error
else:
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


print('-'*40)
print(type(mikrotik_data))
print(mikrotik_data)
print('-'*40)
print(type(mikrotik_error))
print(mikrotik_error)
print('-'*40)
print(mikrotik_dict)

fetch_data.ssh_disconnect(mikrotik_temp)