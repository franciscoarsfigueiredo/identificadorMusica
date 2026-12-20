import addonHandler
addonHandler.initTranslation()
import ctypes as c
import time, wave, uuid, struct, math
from ctypes import wintypes as w
P=c.c_void_p
U=c.c_uint32
H=c.c_long
class GUID(c.Structure):
    _fields_=[('data',c.c_ubyte*16)]
    def __init__(self,s): super().__init__((c.c_ubyte*16).from_buffer_copy(uuid.UUID(s).bytes_le))
def check(hr):
    if hr<0: raise OSError('WASAPI: 0x%08X'%(hr&0xffffffff))
def call(p,i,types,*args):
    v=c.cast(p,c.POINTER(c.POINTER(P))).contents
    return c.WINFUNCTYPE(H,P,*types)(v[i])(p,*args)
def release(p):
    if p.value: call(p,2,[])
def capture(path,seconds,cancel,source="system",device_id=""):
    ole=c.windll.ole32
    check(ole.CoInitializeEx(None,0))
    en,dev,client,cap,fmt=[P() for _ in range(5)]
    started=False
    try:
        cls=GUID('BCDE0395-E52F-467C-8E3D-C4579291692E'); iid=GUID('A95664D2-9614-4F35-A746-DE8DB63617E6')
        check(ole.CoCreateInstance(c.byref(cls),None,23,c.byref(iid),c.byref(en)))
        if source == "microphone" and device_id:
            check(call(en,5,[c.c_wchar_p,c.POINTER(P)],device_id,c.byref(dev)))
        else:
            check(call(en,4,[U,U,c.POINTER(P)],1 if source == "microphone" else 0,1,c.byref(dev)))
        iid=GUID('1CB9AD4C-DBFA-4c32-B178-C2F568A703B2')
        check(call(dev,3,[P,U,P,c.POINTER(P)],c.byref(iid),23,None,c.byref(client)))
        check(call(client,8,[c.POINTER(P)],c.byref(fmt)))
        tag,ch,rate,avg,align,bits,extra=struct.unpack('<HHIIHHH',c.string_at(fmt,18))
        if tag==65534: tag=struct.unpack_from('<I',c.string_at(fmt,40),24)[0]
        if tag not in (1,3) or bits not in (16,24,32,64) or (tag==3 and bits not in (32,64)) or (tag==1 and bits==64): raise RuntimeError(_('Formato de áudio não suportado'))
        check(call(client,3,[U,U,c.c_longlong,c.c_longlong,P,P],0,0 if source == "microphone" else 0x20000,10000000,0,fmt,None))
        iid=GUID('C8ADBD64-E71E-48a0-A4DE-185C395CD317')
        check(call(client,14,[P,c.POINTER(P)],c.byref(iid),c.byref(cap)))
        check(call(client,10,[])); started=True
        total=0; peak=0; target=rate*seconds; deadline=time.monotonic()+seconds+5
        with wave.open(path,'wb') as f:
            f.setnchannels(1); f.setsampwidth(2); f.setframerate(rate)
            while total<target and time.monotonic()<deadline and not cancel.is_set():
                n=U(); check(call(cap,5,[c.POINTER(U)],c.byref(n)))
                if not n.value: time.sleep(.015); continue
                data=P(); frames=U(); flags=U()
                check(call(cap,3,[c.POINTER(P),c.POINTER(U),c.POINTER(U),P,P],c.byref(data),c.byref(frames),c.byref(flags),None,None))
                try:
                    count=min(frames.value,target-total)
                    if flags.value&2: out=bytes(count*2)
                    else:
                        raw=c.string_at(data,frames.value*align); out=bytearray(count*2); size=bits//8
                        for i in range(count):
                            vals=[]
                            for j in range(ch):
                                off=i*align+j*size
                                if tag==3:
                                    x=struct.unpack_from('<f' if bits==32 else '<d',raw,off)[0]; x=x if math.isfinite(x) else 0
                                else: x=int.from_bytes(raw[off:off+size],'little',signed=True)/(1<<(bits-1))
                                vals.append(x)
                            x=max(-32768,min(32767,int(sum(vals)/ch*32768))); peak=max(peak,abs(x)); struct.pack_into('<h',out,i*2,x)
                    f.writeframesraw(out); total+=count
                finally: check(call(cap,4,[U],frames.value))
        if cancel.is_set(): raise RuntimeError(_('Cancelado'))
        if total<rate*10: raise RuntimeError(_('Não foi captado áudio suficiente. Confirma a fonte de áudio selecionada.'))
    finally:
        if started: call(client,11,[])
        for p in (cap,client,dev,en): release(p)
        if fmt.value: ole.CoTaskMemFree(fmt)
        ole.CoUninitialize()


def microphones():
    ole=c.windll.ole32
    hr=ole.CoInitializeEx(None,0)
    if hr < 0 and hr & 0xffffffff != 0x80010106: check(hr)
    en,collection=P(),P()
    result=[]
    class PROPVARIANT(c.Structure):
        _fields_=[('vt',c.c_ushort),('reserved',c.c_ushort*3),('value',P),('extra',P)]
    class PROPERTYKEY(c.Structure):
        _fields_=[('fmtid',GUID),('pid',U)]
    try:
        cls=GUID('BCDE0395-E52F-467C-8E3D-C4579291692E'); iid=GUID('A95664D2-9614-4F35-A746-DE8DB63617E6')
        check(ole.CoCreateInstance(c.byref(cls),None,23,c.byref(iid),c.byref(en)))
        check(call(en,3,[U,U,c.POINTER(P)],1,1,c.byref(collection)))
        count=U(); check(call(collection,3,[c.POINTER(U)],c.byref(count)))
        for i in range(count.value):
            dev,store,ident=P(),P(),P(); prop=PROPVARIANT()
            try:
                check(call(collection,4,[U,c.POINTER(P)],i,c.byref(dev)))
                check(call(dev,5,[c.POINTER(P)],c.byref(ident)))
                check(call(dev,4,[U,c.POINTER(P)],0,c.byref(store)))
                key=PROPERTYKEY(GUID('A45C254E-DF1C-4EFD-8020-67D146A850E0'),14)
                check(call(store,5,[P,P],c.byref(key),c.byref(prop)))
                name=c.wstring_at(prop.value) if prop.vt==31 and prop.value else 'Microfone '+str(i+1)
                result.append((c.wstring_at(ident),name))
            finally:
                ole.PropVariantClear(c.byref(prop))
                if ident.value: ole.CoTaskMemFree(ident)
                release(store); release(dev)
        return result
    finally:
        release(collection); release(en)
        if hr>=0: ole.CoUninitialize()
