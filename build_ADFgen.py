import PyInstaller.__main__, os, shutil

PyInstaller.__main__.run([
    'ADFgen.py',
    '--clean',
    '--log-level=WARN', 
    '--noconfirm',
    '--onefile',
    '--console',
    '--distpath=./',
    '-n=ADFgen',
])

# remove the build directory
shutil.rmtree('build')
# remove the spec file 
os.remove('./ADFgen.spec')