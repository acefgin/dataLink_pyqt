import requests, paramiko, os, stat
from io import StringIO  

# A wrapper of paramiko.SSHClient to execute command with sudo
class SshClient:
    TIMEOUT = 4

    def __init__(self, host, port, username, password, key=None, passphrase=None):
        self.username = username
        self.password = password
        self.host = host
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
        

    def mkdir(self, path, mode=511, ignore_existing=False):
        ''' Augments mkdir by adding an option to not fail if the folder exists  '''
        try:
            super(MySFTPClient, self).mkdir(path, mode)
        except IOError:
            if ignore_existing:
                pass
            else:
                raise

def copyDir2Remote(host, username, password, source, target):
    # copy directory
    transport = paramiko.Transport((host, 22))
    transport.connect(username=username, password=password)
    sftp = MySFTPClient.from_transport(transport)
    sftp.mkdir(target, ignore_existing=True)
    sftp.put_dir(source, target)
    sftp.close()
    
def downloadDirFromRemote(host, username, password, source, target):
    # copy directory
    transport = paramiko.Transport((host, 22))
    transport.connect(username=username, password=password)
    sftp = MySFTPClient.from_transport(transport)

    sftp.get_dir(source, target)
    sftp.close()

def downloadFileFromRemote(host, username, password, source, target):
    # copy file
    transport = paramiko.Transport((host, 22))
    transport.connect(username=username, password=password)
    sftp = MySFTPClient.from_transport(transport)
    sftp.get_file(source, target)
    sftp.close()

API_BASEURL = "https://bithub-api-v7htgv2i4q-uc.a.run.app/"

def getUserSession(email, password):
    url = API_BASEURL + "auth/login"
    data = {
        "email": email,
        "password": password
    }
    response = requests.post(url, json=data)
    if response.status_code != 202:
        return 'Invalid email or password'
    return response.json()['idToken']

def uploadRuns(idToken, runsJson):
    url = API_BASEURL + "runs"
    headers = {
        "Authorization": 'Bearer ' + idToken
    }
    response = requests.post(url, json=runsJson, headers=headers)
    if response.status_code != 201:
        return 'Failed to upload runs'
    return response.json()

def fatchRuns(idToken):
    url = API_BASEURL + "runs"
    headers = {
        "Authorization": 'Bearer ' + idToken
    }
    response = requests.get(url, headers=headers)
    if response.status_code != 200:
        return 'Failed to fetch runs'
    return response.json()

def downloadDB():

    host = '169.254.21.151'
    username = 'torizon'
    password = 'torizon1'
    ssh = SshClient(host, 22, username, password)
    dbPath = 'cxldnabit_web:/sqlite/cxl.db'
    homeDir = '/var/rootdirs/home/torizon/'
    exportDB = f'docker cp {dbPath} {homeDir}'
    stdin, stdout, stderr = ssh.client.exec_command(exportDB)
    exit_status = stdout.channel.recv_exit_status() 
    
    # config sftp
    fileSource = homeDir + 'cxl.db'
    target = os.path.join(os.getcwd(), 'cxl.db')
    sftp = MySFTPClient.from_transport(ssh.client.get_transport())
    if exit_status == 0:
        sftp.get(fileSource, target)
    else:
        print('Failed to copy db file')
    ssh.client.exec_command(f'rm {fileSource}')  

def exportToJson():
    pass
    

if __name__ == "__main__":
    # print(getUserSession("test@gmail.com", "test123"))
    # getUserSession = getUserSession("test@gmail.com", "test123")
    # print(fatchRuns(getUserSession))
    host = '169.254.21.151'
    username = 'torizon'
    password = 'torizon1'

    ssh = SshClient(host, 22, username, password)
    downloadDB(ssh)

