import paramiko

def ssh_disconect(connection):
    '''disconnects the ssh connection'''

    connection.close()

def ssh_connection(host, usern, passw, port=22):
    '''accomplishes ssh connection'''

    ssh = paramiko.SSHClient()
    ssh.load_system_host_keys()

    try:
        ssh.connect(
                hostname=host,
                username=usern,
                password=passw,
                port=port,
                look_for_keys=False,
                allow_agent=False # default True. Suggested for connections with username and password only.
            )

        return ssh
        
    except Exception as e:
        return f'Error {e}'

    
def fetch_data(connection, command):
    '''fetches data from the connected device'''

    _, stdout, stderr = connection.exec_command(command)

    output = stdout.read().decode()
    error = stderr.read().decode()

    return output, error