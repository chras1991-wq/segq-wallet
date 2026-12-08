"""Create a real MSIX with Windows' installed, signed Appx Packaging API.

Uses the same public OS packaging interfaces as MakeAppx; does not sign, install,
change Windows trust settings or suppress any security prompt.
"""
import ctypes as c
from ctypes import wintypes as w
from pathlib import Path
import uuid
import mimetypes

P=c.c_void_p
HRESULT=c.c_long

class GUID(c.Structure):
    _fields_=[('bytes',c.c_ubyte*16)]
    def __init__(self,value):super().__init__((c.c_ubyte*16).from_buffer_copy(uuid.UUID(value).bytes_le))

class Settings(c.Structure):
    _fields_=[('forceZip32',w.BOOL),('hashMethod',P)]

def check(result):
    if result<0:raise OSError('Windows packaging API returned HRESULT 0x%08X'%(result&0xffffffff))

def call(pointer,index,types,*arguments,result=HRESULT):
    vtable=c.cast(pointer,c.POINTER(c.POINTER(P))).contents
    function=c.WINFUNCTYPE(result,P,*types)(vtable[index])
    return function(pointer,*arguments)

def release(pointer):
    if pointer:call(pointer,2,[],result=w.ULONG)

def create_package(source,destination):
    source=Path(source).resolve();destination=Path(destination).resolve()
    ole=c.OleDLL('ole32');shell=c.OleDLL('shlwapi');url=c.OleDLL('urlmon')
    ole.CoInitializeEx.argtypes=[P,w.DWORD]
    ole.CoCreateInstance.argtypes=[c.POINTER(GUID),P,w.DWORD,c.POINTER(GUID),c.POINTER(P)]
    shell.SHCreateStreamOnFileEx.argtypes=[w.LPCWSTR,w.DWORD,w.DWORD,w.BOOL,P,c.POINTER(P)]
    url.CreateUri.argtypes=[w.LPCWSTR,w.DWORD,c.c_size_t,c.POINTER(P)]
    check(ole.CoInitializeEx(None,0))
    factory=P();writer=P();output=P();hash_uri=P();manifest=P()
    def stream(path,write=False):
        value=P();check(shell.SHCreateStreamOnFileEx(str(path),0x1011 if write else 0x10,0,write,None,c.byref(value)));return value
    try:
        output=stream(destination,True)
        check(url.CreateUri('http://www.w3.org/2001/04/xmlenc#sha256',0,0,c.byref(hash_uri)))
        clsid=GUID('5842a140-ff9f-4166-8f5c-62f5b7b0c781');iid=GUID('beb94909-e451-438b-b5a7-d79e767b75d8')
        check(ole.CoCreateInstance(c.byref(clsid),None,1,c.byref(iid),c.byref(factory)))
        settings=Settings(True,hash_uri)
        check(call(factory,3,[P,c.POINTER(Settings),c.POINTER(P)],output,c.byref(settings),c.byref(writer)))
        files=sorted(path for path in source.rglob('*') if path.is_file() and path.name!='AppxManifest.xml')
        for path in files:
            name=str(path.relative_to(source)).replace('/','\\')
            input_stream=stream(path)
            try:check(call(writer,3,[w.LPCWSTR,w.LPCWSTR,c.c_int,P],name,mimetypes.guess_type(name)[0] or 'application/octet-stream',1,input_stream))
            finally:release(input_stream)
        manifest=stream(source/'AppxManifest.xml')
        check(call(writer,4,[P],manifest))
        print('Windows Packaging API validated the manifest and wrote',len(files),'payload files.')
    finally:
        for pointer in [manifest,writer,factory,hash_uri,output]:release(pointer)
        ole.CoUninitialize()

if __name__=='__main__':
    import sys
    create_package(sys.argv[1],sys.argv[2])
