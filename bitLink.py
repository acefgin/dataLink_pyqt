import paramiko, os, stat
import requests
from PySide2.QtCore import *
from PySide2.QtGui import *
from PySide2.QtWidgets import *

from bitLink_ui import Ui_BitLink as BitLink_Form
from linkUtils import downloadDB, exportToJson, API_BASEURL, getUserSession
from io import StringIO
import socket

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

class UsbCtl_Widget(QWidget, BitLink_Form):
    def __init__(self, parent=None):
        super(UsbCtl_Widget, self).__init__(parent)
        self.setupUi(self)
        self.host = '169.254.21.151'
        self.username = 'torizon'
        self.password = 'torizon1'
        self.ftp = None
        self.ssh = None
        self.signInButton.clicked.connect(self.getUserSession)
        self.backupButton.clicked.connect(self.backupRuns)
        self.updateSoftwareButton.clicked.connect(self.startBITos)
        self.loadTemplateButton.clicked.connect(self.uploadTemplate)
        self.downloadLogsButton.clicked.connect(self.downloadLogs)
        self.connectDeviceButton.clicked.connect(self.sshConnect)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.isDeviceConnected)
        self.timer.start(1000)

    # check if the connection is alive
    def isDeviceConnected(self):
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        result = sock.connect_ex(('169.254.21.151', 22))
        if result == 0:
            self.connectDeviceButton.setEnabled(True)
        else:
            self.connectDeviceButton.setEnabled(False)
        self.timer.start(1000)

    def sshConnect(self):
        self.ssh = SshClient(self.host, 22, self.username, self.password)
    
    def backupRuns(self):
        # download the database
        homeDir = '/var/rootdirs/home/torizon/'
        dbPath = '/sqlite/cxl.db'

        exportDB = f'docker cp cxldnabit_web:{dbPath} {homeDir}'

        stdin, stdout, stderr = self.ssh.client.exec_command(exportDB)

        print(stdout.read().decode('utf-8'))
        downloadFileFromRemote(self.host, self.username, self.password, homeDir + 'cxl.db', 'cxl.db')

        # export the runs to json
        file = 'cxl.db'
        

        json = exportToJson(file)


        stdin, stdout, stderr = self.ssh.client.exec_command('docker exec cxldnabit_web rm /adf/P_infestans.xml && docker exec cxldnabit_web rm -rf /templates/instructions/custom/P_infestans')
        ret = self.ssh.execute('systemctl stop figma-compose', sudo=True)
        self.label.setText('IDLE')
    
    def getUserSession(self):
        email = self.emailInput.text()
        password = self.passwordInput.text()
        self.userSession = getUserSession(email, password)
        if self.userSession == 'Invalid email or password':
            self.label.setText('Invalid email or password')
        else:
            self.label.setText('Logged in successfully')
        print(self.userSession)
    
    def startBITos(self):
        
        stdin, stdout, stderr = self.ssh.client.exec_command('docker stop $(docker ps -a -q) && docker rm $(docker ps -a -q)')

        ret = self.ssh.execute('systemctl stop figma-compose', sudo=True)
        ret = self.ssh.execute('systemctl restart docker-compose', sudo=True)

        stdin, stdout, stderr = self.ssh.client.exec_command('echo "BITos is running!"')
        self.label.setText(stdout.read().decode('utf-8'))
    
    def uploadTemplate(self):
        dialog = QFileDialog(self, windowTitle='Select package directory')
        source = dialog.getExistingDirectory()
        dirtName = os.path.basename(source)
        target = '/var/rootdirs/home/torizon/'+ dirtName
        ADFPath = target + f'/{dirtName}.xml'
        print(source, dirtName, target, ADFPath)
        
        copyDir2Remote(self.host, self.username, self.password, source, target)
        
        stdin, stdout, stderr = self.ssh.client.exec_command(f'docker cp {ADFPath} cxldnabit_web:/adf/ && rm -rf {ADFPath} && docker cp {target} cxldnabit_web:/templates/instructions/custom && rm -rf {target}')
        
        stdin, stdout, stderr = self.ssh.client.exec_command('echo "Package is uploaded!"')
        self.label.setText(stdout.read().decode('utf-8'))
    
    def downloadLogs(self):
        logSource = '/etc/cxldnabit/log/'
        target = os.path.join(os.getcwd(), 'logs')
        
        print(logSource, target)
        downloadDirFromRemote(self.host, self.username, self.password, logSource, target)
        
        
        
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
    def get(self, remote_path, local_path):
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
    sftp.get(source, target)
    sftp.close()

    
if __name__ == '__main__':
    import sys
    app = QApplication(sys.argv)
    Form = UsbCtl_Widget()
    Form.show()
    sys.exit(app.exec_())