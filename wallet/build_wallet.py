from pathlib import Path
import struct
import subprocess
import zipfile
import zlib

ROOT=Path(__file__).resolve().parent.parent
HERE=Path(__file__).resolve().parent
PUBLIC=ROOT/'vercel-app/public'
PUBLIC.mkdir(parents=True,exist_ok=True)

def logo(size):
    rows=[]
    for y in range(size):
        row=bytearray()
        for x in range(size):
            dx=(x-size*.5)/(size*.34);dy=(y-size*.48)/(size*.34)
            radius=dx*dx+dy*dy
            ring=.48<radius<1
            tail=(size*.54<x<size*.83 and abs((y-size*.56)-(x-size*.54))<size*.055)
            shade=20 if ring or tail else 255
            row.extend([shade,shade,shade,255])
        rows.append(b'\0'+bytes(row))
    def chunk(kind,data):return struct.pack('>I',len(data))+kind+data+struct.pack('>I',zlib.crc32(kind+data)&0xffffffff)
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',size,size,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(rows)))+chunk(b'IEND',b'')

assets=HERE/'Assets';assets.mkdir(exist_ok=True)
for name,size in [('StoreLogo',50),('Logo150',150),('Logo44',44)]:
    (assets/(name+'.png')).write_bytes(logo(size))
icon=logo(256)
(HERE/'Wallet.ico').write_bytes(struct.pack('<HHH',0,1,1)+struct.pack('<BBBBHHII',0,0,0,0,1,32,len(icon),22)+icon)
payload=HERE/'wallet-payload.zip'
with zipfile.ZipFile(payload,'w',zipfile.ZIP_DEFLATED) as archive:
    for name in ['wallet.pyw','wallet_core.py','vault_languages.py','pqsb_local.py']:
        archive.writestr(name,(HERE/name).read_bytes())
    for file in (HERE/'engine').rglob('*'):
        if file.is_file() and '__pycache__' not in file.parts:archive.write(file,file.relative_to(HERE).as_posix())
subprocess.run([r'C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe','/nologo','/target:winexe','/define:WALLET','/optimize+',
    '/out:'+str(PUBLIC/'SegQWallet.exe'),'/win32icon:'+str(HERE/'Wallet.ico'),'/reference:System.Windows.Forms.dll',
    '/reference:System.IO.Compression.dll','/resource:'+str(payload)+',VaultKit.Payload',str(ROOT/'VaultKitLauncher.cs')],check=True)
with zipfile.ZipFile(PUBLIC/'SegQWallet.zip','w',zipfile.ZIP_DEFLATED) as archive:
    archive.write(PUBLIC/'SegQWallet.exe','SegQWallet.exe')
with zipfile.ZipFile(ROOT/'SegQWallet-source.zip','w',zipfile.ZIP_DEFLATED) as archive:
    if (HERE/'LICENSE').exists():archive.write(HERE/'LICENSE','LICENSE')
    archive.write(ROOT/'VaultKitLauncher.cs','VaultKitLauncher.cs')
    for file in HERE.rglob('*'):
        if file.is_file() and '__pycache__' not in file.parts and 'vendor' not in file.relative_to(HERE).parts and file.suffix not in ['.msix'] and file.name not in ['wallet-payload.zip','wallet-ui.json','wallet-public.json','holder.py']:
            archive.write(file,'wallet/'+file.relative_to(HERE).as_posix())
print('Compiled SegQWallet.exe and single-file download ZIP; source archive includes the Store manifest.')
