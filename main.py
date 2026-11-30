import psutil

temps = psutil.sensors_temperatures()
cpu_usage = psutil.cpu_percent(interval=1)
disks = psutil.disk_usage(path='/')
fans = psutil.sensors_fans()

# print('Temp : ', temps)
print('cpu :', cpu_usage, '%')
print('disks :', disks.percent, '%') # το disks τυπ΄ώνει disks : sdiskusage(total=249792131072, used=195910836224, free=41117978624, percent=82.7)
print('fans :', fans, 'rpm')

for i, v in temps.items():
    print(i, '==')
    for j in v:
        print(j.label, ':', j.current)



'''
To temps τυπώνει:

Temp :  {'pch_skylake': [shwtemp(label='', current=36.5, high=None, critical=None)], 'coretemp': [shwtemp(label='Package id 0', current=35.0, high=84.0, critical=100.0), shwtemp(label='Core 0', current=35.0, high=84.0, critical=100.0), shwtemp(label='Core 1', current=33.0, high=84.0, critical=100.0), shwtemp(label='Core 2', current=33.0, high=84.0, critical=100.0), shwtemp(label='Core 3', current=32.0, high=84.0, critical=100.0)]}'''


# Synology ssh

from pexpect import pxssh
from dotenv import load_dotenv
import os

load_dotenv()

s = pxssh.pxssh()
# login(server, username=None, password='', terminal_type='ansi', original_prompt='[#$]', login_timeout=10, port=None, auto_prompt_reset=True, ssh_key=None, quiet=True, sync_multiplier=1, check_local_ip=True, password_regex='(?i)(?:password:)|(?:passphrase for key)', ssh_tunnels={}, spawn_local_ssh=True, sync_original_prompt=True, ssh_config=None, cmd='ssh')
if not s.login(
    server=os.getenv('host'), 
    username=os.getenv('username'), 
    password=os.getenv('password'),
    port=os.getenv('port')
    ):
    print('connection failed')
else:
    print("SSH session login successful")

    # Run

    s.sendline("python3 -c 'import psutil" \
    " \ntemps = psutil.sensors_temperatures()" \
    " \nprint(temps)'")

    # Wait

    s.prompt()

    # Result

    print(s.before.decode())

    # Disconnect
    s.logout()