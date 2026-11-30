import fetch_data
from dotenv import load_dotenv
import os


load_dotenv()

command = "python3 -c '''import psutil" \
     " \ntemps = psutil.sensors_temperatures()" \
     " \ncpu_usage = psutil.cpu_percent(interval=1)" \
     " \nprint(temps, cpu_usage)'''"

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

mikrotik_data, mikrotik_error = fetch_data.fetch_data(command=mikrotik_command, connection=mikrotik_temp)

print(mikrotik_data)
print(mikrotik_error)

fetch_data.ssh_disconect(mikrotik_temp)