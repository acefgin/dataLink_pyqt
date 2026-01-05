import paramiko, os, stat, socket
from io import StringIO

HOST = '169.254.21.151'
USERNAME = 'torizon'
PASSWORD = 'torizon1'
# A wrapper of paramiko.SSHClient to execute command with sudo
class SshClient:
    TIMEOUT = 4

    def __init__(self, host, port, username, password, key=None, passphrase=None):
        self.username = username
        self.password = password
        self.client = paramiko.SSHClient()
        self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        if key is not None:
            key = paramiko.RSAKey.from_private_key(StringIO(key), password=passphrase)
        self.client.connect(host, port, username=username, password=password, pkey=key, timeout=self.TIMEOUT)

    def close(self):
        if self.client is not None:
            self.client.close()
            self.client = None

    def execute(self, command, sudo=False):
        feed_password = False
        if sudo and self.username != "root":
            command = "sudo -S -p '' %s" % command
            feed_password = self.password is not None and len(self.password) > 0
        stdin, stdout, stderr = self.client.exec_command(command)
        if feed_password:
            stdin.write(self.password + "\n")
            stdin.flush()
        return {'out': stdout.readlines(), 
                'err': stderr.readlines(),
                'retval': stdout.channel.recv_exit_status()}

# custom sftp client to allow directory upload
class MySFTPClient(paramiko.SFTPClient):
    def put_dir(self, source, target):
        ''' Uploads the contents of the source directory to the target path. The
            target directory needs to exists. All subdirectories in source are 
            created under target.
        '''
        for item in os.listdir(source):
            if os.path.isfile(os.path.join(source, item)):
                self.put(os.path.join(source, item), '%s/%s' % (target, item))
            else:
                self.mkdir('%s/%s' % (target, item), ignore_existing=True)
                self.put_dir(os.path.join(source, item), '%s/%s' % (target, item))
    def get_dir(self, remote_dir, local_dir):
        os.path.exists(local_dir) or os.makedirs(local_dir)
        dir_items = self.listdir_attr(remote_dir)
        for item in dir_items:
            # assuming the local system is Windows and the remote system is Linux
            # os.path.join won't help here, so construct remote_path manually
            remote_path = remote_dir + '/' + item.filename
            name = item.filename.split(' ')[0] + '.csv'
            local_path = os.path.join(local_dir, name)
            if stat.S_ISDIR(item.st_mode):
                self.get_dir(remote_path, local_path)
            else:
                self.get(remote_path, local_path)

    # download a file from remote to local
    def get_file(self, remote_path, local_path):
        self.get(remote_path, local_path)
    
    # upload a file to remote
    def put_file(self, local_path, remote_path):
        self.put(local_path, remote_path)
        

    def mkdir(self, path, mode=511, ignore_existing=False):
        ''' Augments mkdir by adding an option to not fail if the folder exists  '''
        try:
            super(MySFTPClient, self).mkdir(path, mode)
        except IOError:
            if ignore_existing:
                pass
            else:
                raise

def sshConnect(host = HOST, username = USERNAME, password = PASSWORD):
    """
    Create SSH connection to remote host
    
    Args:
        host: Remote host address
        username: SSH username 
        password: SSH password
        
    Returns:
        SshClient: Connected SSH client object
        
    Raises:
        Exception: If connection fails
    """
    try:
        ssh = SshClient(host, 22, username, password)
        return ssh

    except Exception as e:
        if ssh is not None:
            ssh.close()
        raise e

def downloadFile(filename, source_dir='/home/torizon/'):
    """
    Download user defined file from remote host
    
    Args:
        filename: Name of file to download
        source_dir: Source directory on remote host, defaults to /home/torizon/
        
    Returns:
        str: Full path to the downloaded file
    """

    ssh = SshClient(HOST, 22, USERNAME, PASSWORD)
    
    # Setup source and target paths
    source_path = f'{source_dir}{filename}'
    target_path = os.path.join(os.getcwd(), filename)
    
    # Download file using SFTP
    sftp = MySFTPClient.from_transport(ssh.client.get_transport())
    try:
        sftp.get(source_path, target_path)
    except Exception as e:
        print(f'Failed to download file: {str(e)}')
    finally:
        sftp.close()
        ssh.close()
    
    return target_path

def uploadFile(source, target, host = HOST, username = USERNAME, password = PASSWORD):
    try:
        transport = paramiko.Transport((host, 22))
        transport.connect(username=username, password=password)
        sftp = paramiko.SFTPClient.from_transport(transport)
        
        # If target is a directory, append source filename to target path
        if target.endswith('/'):
            target = target + os.path.basename(source)
            
        # Get target directory
        target_dir = os.path.dirname(target)
        
        try:
            # Try to create directory if it doesn't exist
            if target_dir:
                try:
                    sftp.stat(target_dir)
                except IOError:
                    sftp.mkdir(target_dir)
        except IOError:
            # Directory might already exist, that's okay
            pass
            
        try:
            sftp.put(source, target)
        except IOError as e:
            raise IOError(f"Failed to copy file: {str(e)}")
        finally:
            sftp.close()
            transport.close()
    except Exception as e:
        raise Exception(f"SFTP operation failed: {str(e)}")

# check if the connection is alive
def isDeviceConnected(host, port=22, timeout=1):
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)  # Set timeout
        result = sock.connect_ex((host, port))
        return result == 0
    except Exception as e:
        return False
    finally:
        sock.close()  # Ensure socket is closed

def editXml(adfName=None):
    # Check device connection status and wait for connection
    while not isDeviceConnected(HOST):
        print("Device not connected. Please connect the device to continue...")
        print("Press Ctrl+C to exit")
        try:
            # Check connection status every 3 seconds
            import time
            time.sleep(3)
        except KeyboardInterrupt:
            print("\nProgram terminated")
            return
    print("Device connected!")
    
    ssh = sshConnect(HOST, USERNAME, PASSWORD)
    adfPath = '/adf/'
    
    if adfName is None:
        # Get list of XML files from the container's /adf/ directory
        result = ssh.execute('docker exec cxldnabit_web find /adf/ -name "*.xml" -type f')
        
        if result['retval'] != 0 or not result['out']:
            print("Failed to retrieve XML files or no XML files found in the container.")
            print("Error:", ''.join(result['err']))
            ssh.close()
            return
        
        targets = []
        for line in result['out']:
            file_path = line.strip()
            file_name = os.path.basename(file_path)
            targets.append(file_name)
        
        if not targets:
            print("No XML files found in the container's /adf/ directory.")
            ssh.close()
            return
        
        print("\nAvailable targets:")
        for i, target in enumerate(targets, 1):
            print(f"{i}. {target}")
            
        while True:
            try:
                choice = int(input(f"\nSelect target number (1-{len(targets)}): "))
                if 1 <= choice <= len(targets):
                    adfName = targets[choice-1]
                    break
                print(f"Please enter a number between 1 and {len(targets)}")
            except ValueError:
                print("Please enter a valid number")
        
        if not adfName:
            print("No file selected. Exiting.")
            ssh.close()
            return
    
    # cp file from cxldnabit_web:/adf/{adfName} to /home/torizon/
    ssh.execute(f'docker cp cxldnabit_web:{adfPath}{adfName} /home/torizon/')
    local_file_path = downloadFile(adfName)

    # prompt user to edit the xml file
    print(f"File downloaded to: {local_file_path}")
    input(f"Please edit {local_file_path} in your text editor, save the file, and press Enter when done...")

    # Check if file exists and has content before uploading
    if not os.path.exists(local_file_path):
        print(f"Error: {local_file_path} not found. Upload aborted.")
        ssh.close()
        return
        
    if os.path.getsize(local_file_path) == 0:
        print(f"Warning: {local_file_path} is empty. Are you sure you want to upload an empty file? (y/n)")
        confirm = input().lower()
        if confirm != 'y':
            print("Upload aborted.")
            ssh.close()
            return

    # Upload the edited file back to remote host
    upload_success = False
    try:
        uploadFile(local_file_path, '/home/torizon/')
        ssh.execute(f'docker cp /home/torizon/{adfName} cxldnabit_web:{adfPath}')
        initFilePath = f'/CxlDnaBit/InitialStartUpData/adf/{adfName}'
        ssh.execute(f'docker cp /home/torizon/{adfName} cxldnabit_web:{initFilePath}')
        upload_success = True
    except Exception as e:
        print(f"Error uploading file: {str(e)}")
    finally:
        # Always clean up temporary files on remote host, regardless of success or failure
        print("Cleaning up temporary files...")
        cleanup_result = ssh.execute(f'rm -f /home/torizon/{adfName}')
        if cleanup_result['retval'] != 0:
            print(f"Warning: Failed to remove temporary file on remote host: {''.join(cleanup_result['err'])}")
        
        ssh.close()
        
        if upload_success:
            print("File successfully uploaded and copied to required locations!")
        else:
            print("Upload process failed or was incomplete.")
            return

if __name__ == '__main__':
    editXml()