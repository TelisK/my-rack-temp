import paramiko

def ssh_disconnect(connection):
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
        print(f'SSH connection error. {e}')
        return {'error':f'SSH connection error. {e}'}

    
def fetch_data(connection, command, python_command=True):
    '''fetches data from the connected device'''

    if python_command:
        stdin, stdout, stderr = connection.exec_command('python3 -')
        stdin.write(command)

        stdin.close()    #channel.shutdown_write()
    else:
        _, stdout, stderr = connection.exec_command(command)

    output = stdout.read().decode()
    error = stderr.read().decode()

    return output, error


def check_if_connected(connection):
    '''Checks if the ssh connection is still open.'''
    if connection.get_transport() is not None:
        result = connection.get_transport().is_active()
        return result # True
    else:
        return False


# δημιουργία encryption για passwords