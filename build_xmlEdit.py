import PyInstaller.__main__
import os
import shutil

VERSION = '0.0.1'  

PyInstaller.__main__.run([
    'xmlEdit.py',
    '--clean',
    '--log-level=WARN',
    '--noconfirm',
    '--onefile',
    '--console',  
    '--distpath=./',
    f'-n=Thy_XmlEdit_v{VERSION}',
])

# 清理构建文件
shutil.rmtree('build')
os.remove(f'./Thy_XmlEdit_v{VERSION}.spec')
