import base64
import hashlib
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
import zipfile
from urllib.parse import unquote

def verify(path):
    path=Path(path);blocks=0
    with zipfile.ZipFile(path) as archive:
        if archive.testzip() is not None:raise ValueError('Corrupt package member.')
        mapping=ET.fromstring(archive.read('AppxBlockMap.xml'))
        names={unquote(name):name for name in archive.namelist()}
        if len(names)!=len(archive.namelist()):raise ValueError('Duplicate package paths.')
        for entry in mapping:
            raw=archive.read(names[entry.attrib['Name'].replace('\\','/')])
            if len(raw)!=int(entry.attrib['Size']):raise ValueError('Member size mismatch.')
            index=0
            for block in entry:
                if block.tag.endswith('}FileHash'):chunk=raw
                elif block.tag.endswith('}Block'):
                    chunk=raw[index*65536:(index+1)*65536];index+=1;blocks+=1
                else:raise ValueError('Unsupported block map entry.')
                if base64.b64encode(hashlib.sha256(chunk).digest()).decode()!=block.attrib['Hash']:
                    raise ValueError('Block map hash mismatch.')
        required=['SegQWallet.exe','runtime/python.exe','runtime/python312.dll','app/wallet.pyw','app/pqsb_local.py','Assets/Logo150.png']
        if not all(name in archive.namelist() for name in required):raise ValueError('Incomplete self-contained package.')
        manifest=ET.fromstring(archive.read('AppxManifest.xml'))
        identity=manifest.find('{http://schemas.microsoft.com/appx/manifest/foundation/windows10}Identity')
        if identity.attrib['Name']!='zhouvimin.SegQWallet':raise ValueError('Unexpected package identity.')
    print('Verified MSIX CRC,',blocks,'SHA-256 blocks, runtime, engine and identity;',path.stat().st_size,'bytes.')

if __name__=='__main__':verify(sys.argv[1])
