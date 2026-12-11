import psutil

temps = psutil.sensors_temperatures()
cpu_usage = psutil.cpu_percent(interval=1)
disks = psutil.disk_usage(path='/')
fans = psutil.sensors_fans()

# print('Temp : ', temps)
print('cpu :', cpu_usage, '%')
print('disks :', disks.percent, '%') # το disks τυπ΄ώνει disks : sdiskusage(total=249792131072, used=195910836224, free=41117978624, percent=82.7)
print('fans :', fans, 'rpm')

# for i, v in temps.items():
#     print(i, '==')
#     for j in v:
#         print(j.label, ':', j.current)
print(type(temps))
print(temps)


'''
To temps τυπώνει:

Temp :  {'pch_skylake': [shwtemp(label='', current=36.5, high=None, critical=None)], 'coretemp': [shwtemp(label='Package id 0', current=35.0, high=84.0, critical=100.0), shwtemp(label='Core 0', current=35.0, high=84.0, critical=100.0), shwtemp(label='Core 1', current=33.0, high=84.0, critical=100.0), shwtemp(label='Core 2', current=33.0, high=84.0, critical=100.0), shwtemp(label='Core 3', current=32.0, high=84.0, critical=100.0)]}'''


# Synology ssh

from pexpect import pxssh
from dotenv import load_dotenv
import os

load_dotenv()

# s = pxssh.pxssh()
# # login(server, username=None, password='', terminal_type='ansi', original_prompt='[#$]', login_timeout=10, port=None, auto_prompt_reset=True, ssh_key=None, quiet=True, sync_multiplier=1, check_local_ip=True, password_regex='(?i)(?:password:)|(?:passphrase for key)', ssh_tunnels={}, spawn_local_ssh=True, sync_original_prompt=True, ssh_config=None, cmd='ssh')
# if not s.login(
#     server=os.getenv('host'), 
#     username=os.getenv('username'), 
#     password=os.getenv('password'),
#     port=os.getenv('port')
#     ):
#     print('connection failed')
# else:
#     print("SSH session login successful")

#     # Run

#     s.sendline("python3 -c 'import psutil" \
#     " \ntemps = psutil.sensors_temperatures()" \
#     " \nprint(temps)'")

#     # Wait

#     s.prompt()

#     # Result

#     print(s.before.decode())

#     # Disconnect
#     s.logout()

import paramiko

print('--SYNOLOGY--')
# command = "python3 -c 'import psutil" \
#      " \ntemps = psutil.sensors_temperatures()" \
#      " \ncpu_usage = psutil.cpu_percent(interval=1)" \
#      " \nprint(temps,\n cpu_usage)'"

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
print('temps :', temps)
'''

ssh = paramiko.SSHClient()
ssh.load_system_host_keys()
try:
    ssh.connect(
        hostname=os.getenv('host'),
        username=os.getenv('username'),
        password=os.getenv('password'),
        port=os.getenv('port')
    )
    print("SSH session login successful")

    stdin, stdout, stderr = ssh.exec_command('python3 -')
    stdin.write(command)
    stdin.channel.shutdown_write()
    # Ανάγνωση αποτελεσμάτων
    output = stdout.read().decode()
    error = stderr.read().decode()

    print("EXIT STATUS:", stdout.channel.recv_exit_status())
    print("RESULT:", output, type(output))
    print("ERROR:", repr(error))

    if ssh.get_transport() is not None:
            result = ssh.get_transport().is_active()
    print('Is the Connection Active? : ', result)

except Exception as e:
    print("ERROR:", repr(e))

finally:
    ssh.close()
    if ssh.get_transport() is not None:
        result = ssh.get_transport().is_active()
    else:
        result = False
    print('Is the Connection Active? : ', result)



# Mikrotik

# mikrotik = pxssh.pxssh()

# if not mikrotik.login(
#     server=os.getenv('mikrotik_host'),
#     username=os.getenv('mikrotik_username'),
#     password=os.getenv('mikrotik_password'),
#     ):
#     print('Mikrotik SSH Connection FAILED')

# else:
#     print('Mikrotik SSH Connection Successful!')

mikrotik = paramiko.SSHClient()

mikrotik_command = "/system health print \n" \
"/system resource print"

mikrotik.load_system_host_keys()
print('--MIKROTIK--')
try:
    mikrotik.connect(
        hostname=os.getenv('mikrotik_host'),
        username=os.getenv('mikrotik_username'),
        password=os.getenv('mikrotik_password'),
        look_for_keys=False,
        allow_agent=False,
    )
    print("SSH session login successful")

    stdin, stdout, stderr = mikrotik.exec_command(mikrotik_command)

    # Ανάγνωση αποτελεσμάτων
    output = stdout.read().decode()
    error = stderr.read().decode()

    print("EXIT STATUS:", stdout.channel.recv_exit_status())
    print("RESULT:", repr(output))
    print("ERROR:", repr(error))

except Exception as e:
    print("Exception ERROR:", repr(e))

finally:
    mikrotik.close()