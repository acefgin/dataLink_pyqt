import paramiko, os, stat
import requests
from PySide2.QtCore import *
from PySide2.QtGui import *
from PySide2.QtWidgets import *

from bitLink_ui import Ui_BitLink as BitLink_Form
from linkUtils import downloadDB, createJson, API_BASEURL, userLogin, copyDir2Remote, downloadDirFromRemote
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

class BitLink_Widget(QWidget, BitLink_Form):
    def __init__(self, parent=None):
        super(BitLink_Widget, self).__init__(parent)
        self.setupUi(self)
        self.host = '169.254.21.151'
        self.username = 'torizon'
        self.password = 'torizon1'
        self.ftp = None
        self.ssh = None
        self.userSession = None
        self.uuid = None
        self.signInButton.clicked.connect(self.login)
        self.backupButton.clicked.connect(self.backupRuns)
        self.updateSoftwareButton.clicked.connect(self.updateBitos)
        self.loadTemplateButton.clicked.connect(self.uploadTemplate)
        self.downloadLogsButton.clicked.connect(self.downloadLogs)
        self.connectDeviceButton.clicked.connect(self.sshConnect)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.isDeviceConnected)
        self.timer.timeout.connect(self.isUserLoggedIn)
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

    # check if user account loged in
    def isUserLoggedIn(self):
        if self.userSession is None:
            self.backupButton.setEnabled(False)
            self.updateSoftwareButton.setEnabled(False)
            self.loadTemplateButton.setEnabled(False)
            self.downloadLogsButton.setEnabled(False)
        else:
            self.backupButton.setEnabled(True)
            self.updateSoftwareButton.setEnabled(True)
            self.loadTemplateButton.setEnabled(True)
            self.downloadLogsButton.setEnabled(True)

    # check if new json file is available for upload
    def isNewJsonAvailable(self):
        pass

    def sshConnect(self):
        self.ssh = SshClient(self.host, 22, self.username, self.password)
    
    def backupRuns(self):
        downloadDB()
        jsonFile = createJson()
        


        stdin, stdout, stderr = self.ssh.client.exec_command('docker exec cxldnabit_web rm /adf/P_infestans.xml && docker exec cxldnabit_web rm -rf /templates/instructions/custom/P_infestans')
        ret = self.ssh.execute('systemctl stop figma-compose', sudo=True)
        self.label.setText('IDLE')
    
    def login(self):
        email = self.emailInput.text()
        password = self.passwordInput.text()
        self.userSession, self.uuid = userLogin(email, password)
        if self.userSession is None:
            self.label.setText('Invalid email or password')
        else:
            self.label.setText('Logged in successfully\n' + self.uuid)
    
    def updateBitos(self):
        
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
        
        
    
    
if __name__ == '__main__':
    import sys
    app = QApplication(sys.argv)
    Form = BitLink_Widget()
    Form.show()
    sys.exit(app.exec_())