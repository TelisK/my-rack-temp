# My Rack Temp

This project was created to be able to fetch and store temperatures from my 
homelab. It also can fetch and store the CPU load, disk usage, and fans.

The project can connect to Linux servers, Synology NAS devices, and MikroTik routers.


There is also an extra feature that allows you to use a Bluetooth device to collect temperature and humidity measurements:

**Xiaomi Mi Temperature and Humidity Monitor 2 (LYWSD03MMC)** (work in progress).

Notes:
- If your device doesn't support Bluetooth, remove lywsd03mmc from the requirements file.
- The device running the application can be a Raspberry Pi and should be located **near** the rack.


# Tech Stack

- Python 3.12.3
- FastAPI
- SQLAlchemy, SQLite3
- paramiko
- encrypt-decrypt-fields
- lywsd03mmc
- APscheduler


# Instructions

### SSH:

If we can have ssh connection through command line:

1. We have to connect to the server for the first time using SSH from our computer and accept its host key when prompted. This will add the server to our known hosts.

(Available endpoint. In my case worked with mikrotik, synology and one of my servers.)

2. We have to install psutil. 'sudo python3 -m pip install psutil'
or
 'sudo apt install python3-psutil'

 (Available endpoint. Working some of the times, depanding the user permittions.)

3. To write the correct command for each device, first check which sensors are available by running:
    - psutil.sensors_temperatures()
    - psutil.cpu_percent(interval=1)
    - psutil.disk_usage(path='/') (or more volumes)
    - psutil.sensors_fans()

    You can also check additional disk volumes by changing the path.

If you are connected by SSH you can run:
python3 -c 'import psutil; temps = psutil.sensors_temperatures(); print(temps)'
to find the structure and names of the sensors.



An example of the command:

command = '''
import psutil

temps = psutil.sensors_temperatures()
cpu_usage = psutil.cpu_percent(interval=1)
disk = psutil.disk_usage(path='/')
fans = psutil.sensors_fans()

cpu_temp = temps['cpu-thermal'][0].current
result = {
    'cpu_usage': {'value': cpu_usage, 'unit': '%'},
    'disk_usage': {'value': disk.percent, 'unit': '%'},
    'fans': {'value': fans, 'unit': 'rpm'},
    'cpu_temp': {'value': f'{cpu_temp:.2f}', 'unit': '°C'}
}
print(result)
'''

The command is sent to the server using: 
python3 -c 'python-code'

You don't need to include 'python3 -c '  in your command, because is already added by the application.

**There is also a helper script, code_to_oneline.py, which converts your Python code into a single line, ready to be used in the command.** 


# Synology

Synology requires an extra step after the SSH connections is established:

- Installation of pip in Synology through SSH
python3 -m ensurepip --default-pip

- Command that works for me:

"command": "import psutil\n\ntemps = psutil.sensors_temperatures()\ncpu_usage = psutil.cpu_percent(interval=1)\ndisk1 = psutil.disk_usage(path='/volume1/')\ndisk2 = psutil.disk_usage(path='/volumeUSB1/usbshare/')\n\ncpu_temp = temps['cpu-thermal'][0].current\nresult = {\n    'cpu_usage': f'{cpu_usage} %',\n    'disk1_usage': f'{disk1.percent} %',\n    'disk2_usage': f'{disk2.percent} %',\n    'cpu_temp': f'{cpu_temp:.2f} C'\n}\nprint(result)"


# Mikrotik


- Command that works for me:

"command": "/system health print\n/system resource print",


# Linux Servers

- Commands that works for me:

    - Intel CPU
    "command": "import psutil\n\ntemps = psutil.sensors_temperatures()\ncpu_usage = psutil.cpu_percent(interval=1)\ndisk = psutil.disk_usage(path='/')\n\nresult = {\n    'cpu_usage': f'{cpu_usage} %',\n    'disk_usage': f'{disk.percent} %',\n}\nfor i in temps['coretemp']:\n    result[i.label] = f'{i.current} C'\nprint(result)"

    -AMD CPU
    "command": "import psutil\n\ntemps = psutil.sensors_temperatures()\ncpu_usage = psutil.cpu_percent(interval=1)\ndisk = psutil.disk_usage(path='/')\ngpu_temp = temps['amdgpu'][0].current\ncpu_temp = temps['k10temp'][0].current\nnvme_temp = temps['nvme'][0].current\n\nresult = {\n    'cpu_usage': f'{cpu_usage} %',\n    'disk_usage': f'{disk.percent} %',\n    'gpu_temp': f'{gpu_temp} C',\n    'cpu_temp': f'{cpu_temp} C',\n    'nvme_temp': f'{nvme_temp} C'\n}\nprint(result)"


# Xiaomi Mi Temperature and Humidity Monitor 2

- Open the Xiaomi Home application on your phone.
- Connect the device
- Select the device
- Scroll to the end of the page and select Traditional Style
- Press the three dots on the top right corner of the app
- Select About
- Copy the MAC address of the device for the connection.

# Author

Tilemachos Koutsogiannakis
GitHub: @TelisK

# License

This project is licensed under the MIT License.