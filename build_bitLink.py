import PyInstaller.__main__, os, shutil

PyInstaller.__main__.run([
    'bitLink.py',
    '--clean',
    '--log-level=WARN', 
    '--noconfirm',
    '--onefile',
    '--windowed',
    '--icon=bitLink.ico',
    '--distpath=./',
    '-n=Thy_BitLink',
])

# remove the build directory
shutil.rmtree('build')
# remove the spec file 
os.remove('./Thy_BitLink.spec')