import PyInstaller.__main__, os, shutil
from bitLink import VERSION

PyInstaller.__main__.run([
    'bitLink.py',
    '--clean',
    '--log-level=WARN', 
    '--noconfirm',
    '--onefile',
    '--windowed',
    '--icon=bitLink.ico',
    '--add-data=.env;.',
    '--distpath=./',
    f'-n=Thy_BitLink_v{VERSION}',
])

# remove the build directory
shutil.rmtree('build')
# remove the spec file 
os.remove(f'./Thy_BitLink_v{VERSION}.spec')