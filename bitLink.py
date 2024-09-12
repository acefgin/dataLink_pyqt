import paramiko, os, stat
import requests
from PySide2.QtCore import *
from PySide2.QtGui import *
from PySide2.QtWidgets import *

from bitLink_ui import Ui_BitLink as BitLink_Form
from linkUtils import userLogin, downloadDB, createJson, uploadRuns, extractJsonSubset
from linkUtils import  copyDir2Remote, downloadDirFromRemote
from io import StringIO
import socket, json
from pathlib import Path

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
        self.displayName = None
        self.runsObj = None
        self.jsonFilePath = None
        self.bitOSPath = None
        self.ADFPath = None

        self.devModeFlag = False

        self.listWidget.setVisible(False)
        self.exportLogButton.setVisible(False)
        self.loadDbButton.setVisible(False)
        self.displayNameLabel.setVisible(False)
    
        self.signInButton.clicked.connect(self.login)

        self.exportRunsButton.clicked.connect(self.exportRuns)
        self.uploadRunsButton.clicked.connect(self.backupRuns)
        self.updateBitOsButton.clicked.connect(self.updateBitos)
        self.uploadTemplateButton.clicked.connect(self.uploadTemplate)
        self.connectDeviceButton.clicked.connect(self.sshConnect)
        self.devButton.clicked.connect(self.toggleDevMode)
        self.loadDbButton.clicked.connect(self.exportDb)
        self.exportLogButton.clicked.connect(self.downloadLogs)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.isDeviceConnected)
        self.timer.timeout.connect(self.isUserLoggedIn)
        self.timer.timeout.connect(self.isJsonLoaded)
        self.timer.start(250)

    # check if the connection is alive
    def isDeviceConnected(self):
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        result = sock.connect_ex(('169.254.21.151', 22))
        if result == 0:
            self.connectDeviceButton.setEnabled(True)
        else:
            self.connectDeviceButton.setEnabled(False)

        self.timer.start(1000)
    
    # check if ssh established
    def isSshConnected(self):
        if self.ssh is not None:
            self.updateBitOsButton.setEnabled(True)
            self.uploadTemplateButton.setEnabled(True)

    # check if user account loged in
    def isUserLoggedIn(self):
        if self.userSession is None:
            self.updateBitOsButton.setEnabled(False)
            self.uploadTemplateButton.setEnabled(False)
            self.uploadRunsButton.setEnabled(False)
        else:
            self.summaryButton.setEnabled(True)
            if self.bitOSPath is not None:
                self.updateBitOsButton.setEnabled(True)
            if self.ADFPath is not None:
                self.uploadTemplateButton.setEnabled(True)

    def isJsonLoaded(self):
        if self.jsonFilePath is not None:
            self.uploadRunsButton.setEnabled(True)
            self.listWidget.setVisible(True)

    def sshConnect(self):
        self.ssh = SshClient(self.host, 22, self.username, self.password)
        self.statusLabel.setText('Connected to device')
        if not self.devModeFlag:
            self.exportRunsButton.setEnabled(True)
            downloadDB()
            self.jsonFilePath, self.runsObj = createJson()
            self.loadJson()

    def login(self):
        email = self.emailInput.text()
        password = self.passwordInput.text()
        self.userSession, self.uuid, self.displayName = userLogin(email, password)
        if self.userSession is None:
            self.statusLabel.setText('Invalid email or password')
        else:
            self.statusLabel.setText('Logged in successfully')
            self.displayNameLabel.setText(f'Hello, {self.displayName}!')
            self.displayNameLabel.setVisible(True)
            self.loginFrame.hide()
    
    def exportRuns(self):
        selectedItems = self.listWidget.selectedItems()
        # Extract the IDs of the selected items
        selectedIds = []
        for item in selectedItems:
            # The ID is after "ID: " in the display text
            itemText = item.text()
            runId = itemText.split(' | ')[0].split(': ')[1]
            selectedIds.append(runId)  # Assuming IDs are integers
        self.runsObj.exportRuns(selectedIds)
        
    def backupRuns(self):
        selected_items = self.listWidget.selectedItems()
        if not selected_items:
            # Nothing selected, upload all
            uploadRuns(self.userSession, self.uuid, self.jsonFilePath, self.statusLabel)
        else:
            # Extract selected items and upload
            selectedJsonFilePath = self.extractSelected()
            uploadRuns(self.userSession, self.uuid, selectedJsonFilePath, self.statusLabel)
        
    def loadJson(self):

        with open(self.jsonFilePath, 'r') as f:
            self.json_data = json.load(f)

        # Clear existing items in the list
        self.listWidget.clear()

        # Add items to the list from the loaded JSON data
        for item in self.json_data:
            #
            ruid = item.get('ruid', 'N/A')

            self.deviceSN = ruid.split('-')[0]
            id = ruid.split('-')[1]
            display_text = f"ID: {id} | Name: {item.get('sampleId', 'Unnamed')} | Reuslt: {item.get('overallResult', 'N/A')}"
            self.listWidget.addItem(display_text)

    def extractSelected(self):
        selected_items = self.listWidget.selectedItems()
        # Extract the IDs of the selected items
        selected_ids = []
        for item in selected_items:
            # The ID is after "ID: " in the display text
            item_text = item.text()
            item_id = item_text.split(' | ')[0].split(': ')[1]
            runid = f'{self.deviceSN}-{item_id}'
            selected_ids.append(runid)  # Assuming IDs are integers

        print(f"Selected IDs: {selected_ids}")
        # File dialog to select output file location
        outputFile = Path.cwd() / 'json' / "selected.json"
        if outputFile:
            extractJsonSubset(self.jsonFilePath, outputFile, selected_ids)
            self.statusLabel.setText(f"Selected items extracted to {outputFile}")
            return outputFile

    def updateBitos(self):
        
        stdin, stdout, stderr = self.ssh.client.exec_command('docker stop $(docker ps -a -q) && docker rm $(docker ps -a -q)')

        ret = self.ssh.execute('systemctl stop figma-compose', sudo=True)
        ret = self.ssh.execute('systemctl restart docker-compose', sudo=True)

        stdin, stdout, stderr = self.ssh.client.exec_command('echo "BITos is running!"')
        self.statusLabel.setText(stdout.read().decode('utf-8'))
    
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
        self.statusLabel.setText(stdout.read().decode('utf-8'))
    
    def toggleDevMode(self):
        if not self.devModeFlag:
            self.devModeFlag = True
            self.listWidget.setVisible(True)
            self.exportLogButton.setVisible(True)
            self.loadDbButton.setVisible(True)
            self.exportRunsButton.setEnabled(True)
            self.statusLabel.setText('Developer mode enabled')
        else:
            self.devModeFlag = False
            self.listWidget.setVisible(False)
            self.exportLogButton.setVisible(False)
            self.loadDbButton.setVisible(False)
            self.exportRunsButton.setEnabled(False)

            self.statusLabel.setText('Normal mode enabled')

    def exportDb(self):
        # pop up a dialog to select the db file
        dbFilePath = QFileDialog.getOpenFileName(self, 'Open file', '/home')[0]
        # 
        self.jsonFilePath, self.runsObj = createJson(dbFilePath)
        self.loadJson()

    def downloadLogs(self):
        logSource = '/etc/cxldnabit/log/'
        target = os.path.join(os.getcwd(), 'logs')
        
        downloadDirFromRemote(self.host, self.username, self.password, logSource, target)
        
        
    
    
if __name__ == '__main__':
    import sys
    app = QApplication(sys.argv)
    Form = BitLink_Widget()
    Form.show()
    sys.exit(app.exec_())