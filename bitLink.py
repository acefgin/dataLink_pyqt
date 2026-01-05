import paramiko, os, stat
import bitLink_rc


from PySide2.QtCore import *
from PySide2.QtGui import *
from PySide2.QtWidgets import *

from bitLink_ui import Ui_BitLink as BitLink_Form
from linkUtils import userLogin, downloadDB, createJson, uploadRuns, extractJsonSubset
from linkUtils import  copyDir2Remote, downloadDirFromRemote, copyFile2Remote
from io import StringIO
import socket, json
from pathlib import Path
from datetime import datetime
import time

VERSION = '0.4.0'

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

        self.verLabel.setText(f'v{VERSION}')
        self.logo.setPixmap(QPixmap(':/CXL-logo-55x55.png'))

        self.listWidget.setVisible(False)
        self.axisRangeFrame.setVisible(False)
        self.exportLogButton.setVisible(False)
        self.loadDbButton.setVisible(False)
        self.displayNameLabel.setVisible(False)
    
        self.signInButton.clicked.connect(self.login)

        self.exportRunsButton.clicked.connect(self.exportRuns)
        self.uploadRunsButton.clicked.connect(self.backupRuns)
        self.updateBitOsButton.clicked.connect(self.updateBitos)
        self.resetDbButton.clicked.connect(self.resetDb)
        self.uploadTemplateButton.clicked.connect(self.uploadTemplate)
        self.connectDeviceButton.clicked.connect(self.sshConnect)
        self.devButton.clicked.connect(self.toggleDevMode)
        self.loadDbButton.clicked.connect(self.exportDb)
        self.exportLogButton.clicked.connect(self.downloadLogs)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.isDeviceConnected)
        self.timer.timeout.connect(self.isSshConnected)
        # self.timer.timeout.connect(self.isUserLoggedIn)
        self.timer.timeout.connect(self.isJsonLoaded)
        self.timer.start(250)

    # check if the connection is alive
    def isDeviceConnected(self):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)  # Set 1 second timeout
            result = sock.connect_ex((self.host, 22))  # Use self.host instead of hardcoded IP
            if result == 0:
                self.connectDeviceButton.setEnabled(True)
            else:
                self.connectDeviceButton.setEnabled(False)
                self.ssh = None
                self.updateBitOsButton.setEnabled(False)
                self.uploadTemplateButton.setEnabled(False)
                self.statusLabel.setText('Device not connected') 
        except Exception as e:
            self.connectDeviceButton.setEnabled(False)
            self.statusLabel.setText(f'Connection error: {str(e)}')
        finally:
            sock.close()  # Ensure socket is closed

    
    # check if ssh established
    def isSshConnected(self):
        if self.ssh is not None:
            self.updateBitOsButton.setEnabled(True)
            self.uploadTemplateButton.setEnabled(True)

    # check if user account logged in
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
            self.axisRangeFrame.setVisible(True)

    def sshConnect(self):
        try:
            self.ssh = SshClient(self.host, 22, self.username, self.password)
            self.statusLabel.setText('Connected to device')
            if not self.devModeFlag:
                self.exportRunsButton.setEnabled(True)
                downloadDB()
                self.jsonFilePath, self.runsObj = createJson()
                if self.jsonFilePath is not None:
                    self.loadJson()
                else:
                    self.statusLabel.setText('No runs data available')
        except Exception as e:
            self.statusLabel.setText(f'Connection error: {str(e)}')
            if hasattr(self, 'ssh') and self.ssh is not None:
                self.ssh.close()
                self.ssh = None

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
        try:
            x_max = float(self.xMaxInput.text()) if self.xMaxInput.text() else 30
            y_max = float(self.yMaxInput.text()) if self.yMaxInput.text() else 500
            
            if x_max <= 0 or y_max <= 0:
                self.statusLabel.setText('Axis range must be greater than 0')
                return
            
        except ValueError:
            self.statusLabel.setText('Invalid axis range values')
            return

        selectedItems = self.listWidget.selectedItems()
        # Extract the IDs of the selected items
        selectedIds = []
        for item in selectedItems:
            # The ID is after "ID: " in the display text
            itemText = item.text()
            runId = itemText.split(' | ')[0].split(': ')[1]
            selectedIds.append(runId)  # Assuming IDs are integers
        
        self.runsObj.exportRuns(selectedIds, axis_range={'x_max': x_max, 'y_max': y_max})
        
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
        if self.jsonFilePath is None:
            self.statusLabel.setText('No JSON file path specified')
            return
        
        try:
            with open(self.jsonFilePath, 'r') as f:
                self.json_data = json.load(f)

            # Clear existing items in the list
            self.listWidget.clear()

            # Add items to the list from the loaded JSON data
            for item in self.json_data:
                ruid = item.get('ruid', 'N/A')
                self.deviceSN = ruid.split('-')[0]
                id = ruid.split('-')[1]
                display_text = f"ID: {id} | Name: {item.get('sampleId', 'Unnamed')} | Result: {item.get('overallResult', 'N/A')}"
                self.listWidget.addItem(display_text)
        except Exception as e:
            self.statusLabel.setText(f'Error loading JSON: {str(e)}')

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
    
    def resetDb(self):
        # Prompt user to confirm this action would erase all runs data
        reply = QMessageBox.warning(self, 'WARNING: Factory Reset', 
                                  'WARNING: This action will permanently delete ALL run data, templates, and ADF files and cannot be undone!\n\n'
                                  'Are you absolutely sure you want to continue?',
                                  QMessageBox.Yes | QMessageBox.No,
                                  QMessageBox.No)
        if reply == QMessageBox.No:
            return

        # Stop and remove all containers
        self.statusLabel.setText('Stopping BitOS...')
        QApplication.processEvents()
        
        ret = self.ssh.execute('docker stop $(docker ps -a -q) && docker rm $(docker ps -a -q)', sudo=True)
        ret = self.ssh.execute('docker volume rm sqlite', sudo=True)
        ret = self.ssh.execute('docker volume rm templates', sudo=True)
        ret = self.ssh.execute('docker volume rm adffiles', sudo=True)
        QApplication.processEvents()

        # restart docker-compose service
        self.statusLabel.setText('Restarting BitOS...')
        QApplication.processEvents()

        if ret['err']:
            self.statusLabel.setText(f'Failed to reset database: {ret["err"]}')
        else:
            self.statusLabel.setText('Database reset successfully')

        ret = self.ssh.execute('systemctl restart docker-compose', sudo=True)
        QApplication.processEvents()
        
    def updateBitos(self):
        try:
            # copy .tar to /var/rootdirs/home/torizon/
            dialog = QFileDialog(self, windowTitle='Select bitos.tar file')
            source = dialog.getOpenFileName(filter='TAR files (*.tar)')[0]
            if not source:
                self.statusLabel.setText('No file selected')
                return
            
            # Get source filename and verify it's bitos.tar
            filename = os.path.basename(source)
            self.statusLabel.setText(f'Copying {filename} to device...')
            QApplication.processEvents()
            
            # Create target directory if it doesn't exist and set proper permissions
            target_dir = '/var/rootdirs/home/torizon/'
            target = os.path.join(target_dir, filename)
            
            # Ensure target directory exists
            ret = self.ssh.execute(f'mkdir -p {target_dir}', sudo=True)
            ret = self.ssh.execute(f'chmod 777 {target_dir}', sudo=True)
            QApplication.processEvents()
            
            # Copy file
            try:
                copyFile2Remote(self.host, self.username, self.password, source, target)
                QApplication.processEvents()
            except IOError as e:
                self.statusLabel.setText(f'Failed to copy file: {str(e)}')
                return
                
            # Stop and remove all containers
            self.statusLabel.setText('Stopping BitOS...')
            QApplication.processEvents()
            
            ret = self.ssh.execute('docker stop $(docker ps -a -q) && docker rm $(docker ps -a -q)', sudo=True)
            QApplication.processEvents()
            
            self.statusLabel.setText('Loading new BitOS image...')
            QApplication.processEvents()
            
            # Load new image from tar file and get image ID
            ret = self.ssh.execute(f'docker load -i {target}', sudo=True)
            QApplication.processEvents()
            
            if not ret['out']:
                self.statusLabel.setText(f'Failed to load image: {ret["err"]}')
                return
                
            # Extract full image name from output like "Loaded image: name:tag"
            try:
                image_name = ret['out'][0].strip().split(': ')[1]
            except (IndexError, KeyError) as e:
                self.statusLabel.setText(f'Invalid docker load output: {ret["out"]}')
                print(f"Invalid docker load output: {ret['out']}")
                return
                
            # Get sha256 ID using docker inspect
            # Add retry logic to ensure image is loaded
            max_retries = 5
            retry_delay = 2  # seconds
            new_image_id = None
            
            for attempt in range(max_retries):
                inspect_ret = self.ssh.execute(f'docker inspect --format="{{{{.Id}}}}" {image_name}', sudo=True)
                if inspect_ret['out']:
                    new_image_id = inspect_ret['out'][0].strip()
                    break
                else:
                    print(f"Attempt {attempt + 1}: Image not ready yet, waiting...")
                    self.statusLabel.setText(f'Waiting for image load to complete ({attempt + 1}/{max_retries})...')
                    QApplication.processEvents()
                    time.sleep(retry_delay)
            
            if new_image_id is None:
                self.statusLabel.setText(f'Failed to inspect new image after {max_retries} attempts')
                return
                
            # Get sha256 ID of old image before deleting
            repository = 'cxlthylacine/bitos'
            self.statusLabel.setText('Checking current BitOS version...')
            QApplication.processEvents()

            ret = self.ssh.execute(f'docker images {repository} --format="{{{{.Tag}}}}"', sudo=True)
            print(f"Docker images command output: {ret}")  # Print command output for debugging
            
            # Initialize old image variables
            old_image_id = 'no_previous_image'
            old_image_tag = 'none'
            old_image_backup = None  # For storing old image temporary tag
            
            # If old image exists, get its info
            if ret['out']:
                try:
                    old_image_tag = ret['out'][0].strip()
                    imName = f'{repository}:{old_image_tag}'
                    inspect_ret = self.ssh.execute(f'docker inspect --format="{{{{.Id}}}}" {imName}', sudo=True)
                    
                    if inspect_ret['out']:
                        old_image_id = inspect_ret['out'][0].strip()
                        
                        # Create temporary tag for old image before deletion
                        old_image_backup = f'{repository}:backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}'
                        ret = self.ssh.execute(f'docker tag {old_image_id} {old_image_backup}', sudo=True)
                        if ret['err']:
                            print(f"Warning: Failed to create backup tag: {ret['err']}")
                        
                        # Only try to delete if old image was found
                        self.statusLabel.setText('Removing old image...')
                        QApplication.processEvents()
                        ret = self.ssh.execute(f'docker rmi {imName}', sudo=True)  # Only delete old tag, keep backup
                except Exception as e:
                    print(f"Warning when handling old image: {str(e)}")
                    # Continue execution, don't interrupt update process
            
            # Set common image name
            common_image = 'cxlthylacine/bitos:v2MB'
            
            try:
                # Tag new image
                ret = self.ssh.execute(f'docker tag {new_image_id} {common_image}', sudo=True)
                if ret['err']:
                    raise Exception(f"Failed to tag new image: {ret['err']}")
                
                # Delete temporary image name
                ret = self.ssh.execute(f'docker rmi {image_name}', sudo=True)
                
                # Update docker-compose.yml
                compose_file = '/var/sota/storage/docker-compose/docker-compose.yml'
                sed_cmd = (
                    f'sed -i'
                    f' "/^  cxldnabit:/,/^  [a-z]/ '
                    f's|image: .*|image: {common_image}|"'
                    f' {compose_file}'
                )
                ret = self.ssh.execute(sed_cmd, sudo=True)
                
                # If everything is ok, delete backup image
                if old_image_backup:
                    ret = self.ssh.execute(f'docker rmi {old_image_backup}', sudo=True)
                    if ret['err']:
                        print(f"Warning: Failed to remove backup image: {ret['err']}")
                
                # Restart services
                self.statusLabel.setText('Restarting BitOS...')
                QApplication.processEvents()
                
                ret = self.ssh.execute('systemctl restart docker-compose', sudo=True)
                QApplication.processEvents()

                # Delete tar file
                ret = self.ssh.execute(f'rm -rf {target}', sudo=True)
                
                # Record update information
                timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                version_info = {
                    'timestamp': timestamp,
                    'new_image': filename,
                    'old_image_id': old_image_id,
                    'old_image_tag': old_image_tag,
                    'new_image_id': new_image_id,
                    'status': 'success',
                    'update_type': 'fresh_install' if old_image_id == 'no_previous_image' else 'update'
                }

                # Write version history
                version_log = '/var/rootdirs/home/torizon/version_history.json'
                update_cmd = f"""
                echo '{json.dumps(version_info)}' >> {version_log}
                """
                ret = self.ssh.execute(update_cmd, sudo=True)
                
                self.statusLabel.setText(f'BitOS updated to version: {new_image_id[7:13]}!')
                QApplication.processEvents()
                
            except Exception as e:
                # If update fails, try to restore old image
                if old_image_backup:
                    self.statusLabel.setText('Update failed, restoring previous version...')
                    QApplication.processEvents()
                    
                    try:
                        # Delete failed new tag
                        self.ssh.execute(f'docker rmi {common_image}', sudo=True)
                        # Restore old image to common name
                        ret = self.ssh.execute(f'docker tag {old_image_backup} {common_image}', sudo=True)
                        if ret['err']:
                            raise Exception(f"Failed to restore old image: {ret['err']}")
                        # Delete backup tag
                        self.ssh.execute(f'docker rmi {old_image_backup}', sudo=True)
                        
                        self.statusLabel.setText('Previous version restored successfully')
                    except Exception as restore_error:
                        print(f"Error during restoration: {restore_error}")
                        self.statusLabel.setText('Failed to restore previous version')
                
                # Record failure information
                try:
                    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    version_info = {
                        'timestamp': timestamp,
                        'attempted_image': filename if 'filename' in locals() else 'unknown',
                        'error': str(e),
                        'status': 'failed',
                        'restoration': 'successful' if old_image_backup else 'not_needed'
                    }
                    
                    version_log = '/var/rootdirs/home/torizon/version_history.json'
                    update_cmd = f"""
                    echo '{json.dumps(version_info)}' >> {version_log}
                    """
                    self.ssh.execute(update_cmd, sudo=True)
                except:
                    print("Failed to log error information")
                
                raise  # Re-raise exception to trigger outer error handling
            
        except Exception as e:
            self.statusLabel.setText(f'Update failed: {str(e)}')
            import traceback
            print(f"Error details:\n{traceback.format_exc()}")
            QApplication.processEvents()
            
            # Record failure information
            try:
                timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                version_info = {
                    'timestamp': timestamp,
                    'attempted_image': filename if 'filename' in locals() else 'unknown',
                    'error': str(e),
                    'status': 'failed',
                    'restoration': 'not_needed'
                }
                
                version_log = '/var/rootdirs/home/torizon/version_history.json'
                update_cmd = f"""
                echo '{json.dumps(version_info)}' >> {version_log}
                """
                self.ssh.execute(update_cmd, sudo=True)
            except:
                print("Failed to log error information")
    
    def uploadTemplate(self):
        try:
            dialog = QFileDialog(self, windowTitle='Select package directory')
            source = dialog.getExistingDirectory()
            if not source:  # User cancelled selection
                return
            
            dirtName = os.path.basename(source)
            target = '/var/rootdirs/home/torizon/'+ dirtName

            # Find subfolders
            templateFolderList = [os.path.basename(f.path) for f in os.scandir(source) if f.is_dir()]
            
            # Find XML files
            xml_files = [f for f in os.listdir(source) if f.endswith('.xml')]
            if not xml_files:
                self.statusLabel.setText("Error: No XML file found in selected directory")
                return
            
            xmlFile = xml_files[0]
            ADFPath = target + f'/{xmlFile}'
            
            # Copy directory to remote
            self.statusLabel.setText("Copying files to device...")
            QApplication.processEvents()
            copyDir2Remote(self.host, self.username, self.password, source, target)

            # Build upload command
            uploadCmd = f'docker cp \'{ADFPath}\' cxldnabit_web:/adf/'
            if templateFolderList:
                folder = templateFolderList[0]
                path = target + f'/{folder}'
                uploadCmd += f' && docker cp \'{path}\' cxldnabit_web:/templates/instructions/custom'

            uploadCmd += f' && rm -rf \'{target}\''

            # Execute command
            self.statusLabel.setText("Uploading template...")
            QApplication.processEvents()
            stdin, stdout, stderr = self.ssh.client.exec_command(uploadCmd)
            
            # Check command execution result
            if stderr.read():
                self.statusLabel.setText("Error uploading template")
                return
            
            self.statusLabel.setText("Template uploaded successfully!")
            
        except Exception as e:
            self.statusLabel.setText(f"Error: {str(e)}")
    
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
        
        
    
    def getVersionHistory(self):
        try:
            ret = self.ssh.execute('cat /var/rootdirs/home/torizon/version_history.json', sudo=True)
            history = [json.loads(line) for line in ret['out'] if line.strip()]
            return history
        except Exception as e:
            self.statusLabel.setText(f'Failed to get version history: {str(e)}')
            return []
    
if __name__ == '__main__':
    import sys
    app = QApplication(sys.argv)
    Form = BitLink_Widget()
    Form.show()
    sys.exit(app.exec_())