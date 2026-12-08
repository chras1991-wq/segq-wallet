"""Build a self-contained Store payload from an installed official Python runtime."""
from pathlib import Path
import shutil
import os
import subprocess
import sys
import zipfile

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
STAGE=ROOT/'wallet-release'/'package'
RUNTIME=STAGE/'runtime'
STAGE.mkdir(parents=True,exist_ok=True);RUNTIME.mkdir(exist_ok=True)
PYTHON=Path(sys.executable).resolve().parent
for name in ['python.exe','pythonw.exe','python3.dll','python312.dll','vcruntime140.dll','vcruntime140_1.dll','LICENSE.txt']:
    shutil.copy2(PYTHON/name,RUNTIME/name)
# Ship the standard library and Tcl/Tk; no user-installed packages or path hooks.
skip={'site-packages','__pycache__','test','idlelib','ensurepip','turtledemo','__phello__'}
for folder in ['Lib','DLLs','tcl']:
    for directory,dirs,names in os.walk(PYTHON/folder):
        dirs[:]=[name for name in dirs if name not in skip]
        for name in names:
            source=Path(directory)/name;relative=source.relative_to(PYTHON)
            if source.suffix in ('.pyc','.pyo'):continue
            destination=RUNTIME/relative
            if destination.exists() and destination.stat().st_size==source.stat().st_size and destination.stat().st_mtime_ns==source.stat().st_mtime_ns:continue
            destination.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,destination)
APP=STAGE/'app';APP.mkdir(exist_ok=True)
for name in ['wallet.pyw','wallet_core.py','vault_languages.py','pqsb_local.py']:
    shutil.copy2(HERE/name,APP/name)
for source in (HERE/'engine').rglob('*'):
    if source.is_file() and '__pycache__' not in source.parts:
        destination=APP/source.relative_to(HERE);destination.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,destination)
shutil.copytree(HERE/'Assets',STAGE/'Assets',dirs_exist_ok=True)
shutil.copy2(ROOT/'vercel-app/public/SegQWallet.exe',STAGE/'SegQWallet.exe')
shutil.copy2(HERE/'AppxManifest.xml',STAGE/'AppxManifest.xml')
print('Self-contained payload bytes:',sum(p.stat().st_size for p in STAGE.rglob('*') if p.is_file()))
subprocess.run([str(RUNTIME/'python.exe'),'-I','-B',str(APP/'wallet.pyw'),'--self-test'],check=True)
subprocess.run([str(RUNTIME/'python.exe'),'-I','-B',str(APP/'pqsb_local.py'),'--check'],check=True)
output=ROOT/'wallet-release'/'SegQWallet-0.2-x64.msix'
subprocess.run([sys.executable,str(HERE/'package_msix.py'),str(STAGE),str(output)],check=True)
print('Self-contained MSIX:',output)
