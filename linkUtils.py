import requests, paramiko, os, stat, sqlalchemy, json
from pathlib import Path
from io import StringIO
import pandas as pd
import logging

from runUtils import BIT_Runs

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

def copyDir2Remote(host, username, password, source, target):
    # copy directory
    transport = paramiko.Transport((host, 22))
    transport.connect(username=username, password=password)
    sftp = MySFTPClient.from_transport(transport)
    sftp.mkdir(target, ignore_existing=True)
    sftp.put_dir(source, target)
    sftp.close()

def copyFile2Remote(host, username, password, source, target):
    try:
        transport = paramiko.Transport((host, 22))
        transport.connect(username=username, password=password)
        sftp = paramiko.SFTPClient.from_transport(transport)
        
        # Get the target directory
        target_dir = os.path.dirname(target)
        
        try:
            # Try to create directory if it doesn't exist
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
# API_BASEURL = "http://127.0.0.1:5001/cxlnabit/us-central1/bithub_api/"

def userLogin(email, password):
    url = API_BASEURL + "auth/login"
    data = {
        "email": email,
        "password": password
    }
    response = requests.post(url, json=data)
    if response.status_code != 202:
        return None, None
    return response.json()['idToken'], response.json()['uuid'], response.json()['username']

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

def sql2Dataframes( db_name = "cxl.db"):
   
    table_name = ['Runs', 'TargetResults', 'Readings', 'LysisReadings','AssayDefinitions']
    dfDict = {}

    engine = sqlalchemy.create_engine("sqlite:///%s" % db_name, execution_options={"sqlite_raw_colnames": True})
    for table in table_name:
        df = pd.read_sql_table(table, engine)
        dfDict[table] = df
    return dfDict

def createJson(dbPath = 'cxl.db'):
    dfDict = sql2Dataframes(dbPath)
    # Check if Runs table is empty
    if dfDict['Runs'].empty:
        return None, None
    
    # Read device ID lookup table
    try:
        deviceID_lookup = pd.read_csv('deviceID_lookup.csv', dtype=str)
    except:
        deviceID_lookup = None
        
    bitrunsObj = BIT_Runs(dfDict, deviceID_lookup)
    jsonFilePath = bitrunsObj.jsonBuilder()
    return jsonFilePath, bitrunsObj

def uploadRuns(idToken, uuid, runsJson, label=None, timeout=30):
    url = API_BASEURL + "runs"
    headers = {
        "Authorization": 'Bearer ' + idToken,
        "Uuid": uuid,
        "Content-Type": "application/json"
    }

    try:
        with open(runsJson, 'r') as file:
            data = json.load(file)

        logging.info(f"Uploading {runsJson.name} to {url}")
        if label is not None: 
            label.setText(f"Uploading {runsJson.name} to {url}")
        
        response = requests.post(url, json=data, headers=headers, timeout=timeout)
        response.raise_for_status()
        logging.info("Upload successful")
        if label is not None:
            label.setText("Upload successful")
        return response.json()

    except requests.exceptions.HTTPError as http_err:
        msg = f"HTTP error occurred: {http_err} - {response.content.decode()}"
        logging.error(msg)
        if label is not None:
            label.setText(msg)
        return {"error": msg}
    except requests.exceptions.RequestException as req_err:
        msg = f"Error occurred: {req_err}"
        logging.error(msg)
        if label is not None:
            label.setText(msg)
        return {"error": msg}
    except IOError as io_err:
        msg = f"File error occurred: {io_err}"
        logging.error(msg)
        if label is not None:
            label.setText(msg)
        return {"error": msg}
    except Exception as e:
        msg = f"An unexpected error occurred: {str(e)}"
        logging.error(msg)
        if label is not None:
            label.setText(msg)
        return {"error": msg}

def fatchRuns(idToken, uuid):
    url = API_BASEURL + "runs"
    headers = {
        "Authorization": 'Bearer ' + idToken,
        "Uuid": uuid
    }
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
    except requests.exceptions.HTTPError as http_err:
        msg = f"HTTP error occurred: {http_err} - {response.content.decode()}"
        logging.error(msg)
        return {"error": msg}
    return response.json()

def extractJsonSubset(input_file, output_file, id_list, id_key='ruid'):
    """
    Extract a subset of a JSON file based on a list of IDs and write to a new file.

    Parameters:
        input_file (str): The path to the input JSON file.
        output_file (str): The path to the output JSON file.
        id_list (list): A list of IDs to extract.
        id_key (str): The key in the JSON objects that holds the ID (default is 'id').
    """
    try:
        # Read the input JSON file
        with open(input_file, 'r') as f:
            data = json.load(f)

        # Filter the data to include only entries with the specified IDs
        subset = [item for item in data if item.get(id_key) in id_list]

        # Write the filtered data to the output file
        with open(output_file, 'w') as f:
            json.dump(subset, f, indent=4)

        print(f"Subset successfully written to {output_file}")

    except Exception as e:
        print(f"Error occurred: {e}") 

if __name__ == "__main__":
    userSession, uuid = userLogin("test1@gmail.com", "test123")
    # print(fatchRuns(userSession, uuid))
    

    # dfDict = sql2Dataframes('./DBs/cxl_test.db')
    # bitrunsObj = BIT_Runs(dfDict)
    # runJson = bitrunsObj.jsonBuilder()
    runJson = Path.cwd() / 'json' / 'TESTNABITA_1.0.0-rc1_test3_22.json'
    uploadRuns(userSession, uuid, runJson)

