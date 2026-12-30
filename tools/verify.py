import struct,hashlib,zlib,zipfile,io
from pathlib import Path
from cryptography import x509
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import hashes,serialization as ser
P=Path('AdvikaWireless.apk')
raw=P.read_bytes()
def u(b,n):return int.from_bytes(b[n:n+4],'little')
def h(b,n):return int.from_bytes(b[n:n+2],'little')
def q(b,n):return int.from_bytes(b[n:n+8],'little')
def readitems(data):
 seq=io.BytesIO(data)
 while seq.tell()<len(data):
  n,=struct.unpack('<I',seq.read(4));v=seq.read(n);assert len(v)==n;yield v
cd=u(raw,len(raw)-6);assert raw[cd:cd+4]==b'PK\x01\x02'
assert raw[cd-16:cd]==b'APK Sig Block 42'
size=q(raw,cd-24);start=cd-size-8
assert q(raw,start)==size and q(raw,start+8)==size-32
assert u(raw,start+16)==0x7109871a
signers,=readitems(raw[start+20:cd-24]);signer,=readitems(signers)
signed,sigs,key=readitems(signer);digests,certs,attrib=readitems(signed)
sig,=readitems(sigs);cert,=readitems(certs);dg,=readitems(digests)
assert u(dg,0)==u(sig,0)==259
signature,=readitems(sig[4:]);hashvalue,=readitems(dg[4:]);pub=x509.load_der_x509_certificate(cert).public_key()
assert pub.public_bytes(ser.Encoding.DER,ser.PublicFormat.SubjectPublicKeyInfo)==key
pub.verify(signature,signed,padding.PKCS1v15(),hashes.SHA256())
eo=bytearray(raw[-22:]);struct.pack_into('<I',eo,16,start)
chunks=[]
for part in [raw[:start],raw[cd:-22],eo]:
 for i in range(0,len(part),1<<20):
  bb=part[i:i+(1<<20)]
  chunks.append(hashlib.sha256(struct.pack('<BI',165,len(bb))+bb).digest())
assert hashlib.sha256(struct.pack('<BI',90,len(chunks))+b''.join(chunks)).digest()==hashvalue
print('APK v2 signature, certificate and 3 section hashes OK')
with zipfile.ZipFile(P) as z:
 assert z.testzip()==None
 x=z.read('AndroidManifest.xml');d=z.read('classes.dex')
assert h(x,0)==3 and u(x,4)==len(x)
i=8;stack=[];perms=[];actions=[];features=[]
while i<len(x):
 k,s,n=struct.unpack_from('<HHI',x,i)
 b=x[i:i+n];i+=n
 if k==1:
  strings=[]
  for j in range(u(b,8)):
   off=u(b,20)+u(b,28+j*4);strings.append(b[off+2:off+2+2*h(b,off)].decode("utf-16le"))
 if k==0x102:
  tag=strings[u(b,20)];stack.append(tag)
  attrs={}
  for j in range(h(b,28)):
   off=36+j*20;name=strings[u(b,off+4)];value=u(b,off+16);attrs[name]=strings[value] if b[off+15]==3 else value
  if tag=='uses-feature':assert attrs['required']==0; features.append(attrs['name'])
  if tag=='manifest':assert attrs['package']=='in.amit.advikawireless' and attrs['versionCode']==1
  if tag=='uses-sdk':assert attrs['minSdkVersion']==31
  if tag=='uses-permission':perms.append(attrs['name'])
  if tag in ['action','category','activity']:actions.append(attrs['name'])
  print(tag,attrs)
 if k==0x103:assert strings[u(b,20)]==stack.pop()
assert not stack and i==len(x)
assert perms==['android.permission.TRANSMIT_IR','android.permission.BLUETOOTH_CONNECT','android.permission.BLUETOOTH_ADVERTISE']
assert features==['android.hardware.consumerir','android.hardware.bluetooth']
assert actions==['in.amit.advikawireless.Main','android.intent.action.MAIN','android.intent.category.LAUNCHER']
assert d[:8]==b'dex\n035\0' and len(d)==u(d,32) and u(d,8)==zlib.adler32(d[12:]) and d[12:32]==hashlib.sha1(d[32:]).digest()
def readul(i):
 a=j=0
 while True:
  c=d[i];i+=1;a|=(c&127)<<j;j+=7
  if c<128:return a,i
def section(i,step):return range(u(d,i+4),u(d,i+4)+u(d,i)*step,step)
ss=[]
for i in section(56,4):
 n,j=readul(u(d,i));v=d[j:d.index(0,j)].decode();assert len(v)==n;ss.append(v)
assert sorted(ss)==ss and Path('app/src/main/assets/remote.html').read_text() in ss
types=[ss[u(d,j)] for j in section(64,4)];assert types==sorted(types)
def tl(i):return [] if not i else [types[h(d,i+4+2*j)] for j in range(u(d,i))]
ps=[(types[u(d,j+4)],tl(u(d,j+8))) for j in section(72,12)];assert ps==sorted(ps)
fields=[(types[h(d,j)],ss[u(d,j+4)],types[h(d,j+2)]) for j in section(80,8)]
methods=[(types[h(d,j)],ss[u(d,j+4)],ps[h(d,j+2)]) for j in section(88,8)]
assert fields==sorted(fields) and methods==sorted(methods)
assert not any('android/net/nsd' in t for t in types)
C='Lin/amit/advikawireless/Main;';P='Lin/amit/advikawireless/Profile;';HC='Lin/amit/advikawireless/HidCallback;'
code_by={}
for at in section(96,32):
 c=types[u(d,at)];parent=types[u(d,at+8)]
 assert {C:'Landroid/app/Activity;',P:'Ljava/lang/Object;',HC:'Landroid/bluetooth/BluetoothHidDevice$Callback;'}[c]==parent
 if c==C:
  adir=u(d,at+20);n=u(d,adir+8)
  got=[methods[u(d,adir+16+8*j)][1] for j in range(n)]
  assert got==sorted(['tap','enableBluetooth','discoverBluetooth','reconnectBluetooth','stopBluetooth','btStatus','bluetoothKey','infrared','customNec'])
  for j in range(n):
   aset=u(d,adir+20+8*j);ann=u(d,aset+4)
   assert u(d,aset)==1 and d[ann]==1 and types[readul(ann+1)[0]]=='Landroid/webkit/JavascriptInterface;'
 elif c==P:assert tl(u(d,at+12))==['Landroid/bluetooth/BluetoothProfile$ServiceListener;']
 pos=u(d,at+24)
 def read():
  global pos
  k,pos=readul(pos);return k
 static,instance,direct,virtual=[read() for _ in range(4)];assert static==0 and direct==1
 index=0
 for _ in range(instance):
  index+=read();acc=read();assert fields[index][0]==c
 for count in (direct,virtual):
  index=0
  for _ in range(count):
   index+=read();acc=read();off=read();method=methods[index]
   reg,ins,outs,tr,db,n=struct.unpack_from('<HHHHII',d,off)
   assert method[0]==c and off%4==0 and reg==10+ins and ins==1+len(method[2][1]);assert outs>=6
   code=struct.unpack_from('<%dH'%n,d,off+16);code_by[(c,method[1])]=(method,code,reg,off,tr)
# Decode every instruction and payload. Verify branch offsets, method signatures, array types and try handlers.
def signed16(x):return x if x<32768 else x-65536
def width(op):
 if op in (0,1,7,10,12,13,14,15,18):return 1
 if op in (0x13,0x1a,0x1f,0x22,0x23,0x29,0x32,0x33,0x34,0x36,0x38,0x39,0x3a,0x4b,0x4d,0x52,0x54,0x55,0x59,0x5b,0x5c,0x95,0x96,0xd8,0xdd,0xdf,0xe0,0xe2):return 2
 if op in (0x14,0x26,0x6e,0x6f,0x70,0x71,0x74,0x75,0x76,0x77):return 3
 raise AssertionError(f'unknown opcode {op:02x}')
def walk(code):
 i=0
 while i<len(code):
  word=code[i];op=word&255
  if word==0x0300:
   n=code[i+2]|code[i+3]<<16;size=4+(n*code[i+1]+1)//2
   yield i,word,size;i+=size;continue
  w=width(op);yield i,op,w;i+=w
 assert i==len(code)
for (c,n),(md,code,reg,off,tr) in code_by.items():
 starts={i:op for i,op,w in walk(code)};pays={i for i,op in starts.items() if op==0x300}
 for i,op,w in walk(code):
  if op==0x300: assert i%2==0; continue
  if op in (0x29,0x32,0x33,0x34,0x36,0x38,0x39,0x3a):
   dest=i+signed16(code[i+1]);assert dest in starts and dest not in pays,(n,i,dest)
  if op==0x26:
   dest=i+signed16(code[i+1]);assert dest in pays and code[i+2]==0
  if op in (0x6e,0x6f,0x70,0x71,0x74,0x75,0x76,0x77):
   called=methods[code[i+1]];israng=op>=0x74;static=op in (0x71,0x77)
   size=code[i]>>(8 if israng else 12);assert size==len(called[2][1])+(not static),(n,called,size)
   regs=list(range(code[i+2],code[i+2]+size)) if israng else [code[i+2]>>j&15 for j in (0,4,8,12)]+[code[i]>>8&15]
   assert all(r<reg for r in regs[:size])
   if i+3<len(code) and code[i+3]&255 in (10,12):
    assert called[2][0]!='V' and (code[i+3]&255==12)==(called[2][0][0] in '[L')
  if op in (0x52,0x54,0x55,0x59,0x5b,0x5c):assert code[i+1]<len(fields)
  if op==0xf:assert md[2][0] in ('I','Z')
  if op==0xe:assert md[2][0]=='V'
 if tr:
  end=off+16+2*len(code);end=(end+3)&~3
  start=u(d,end);count=h(d,end+4);assert h(d,end+6)==1 and start in starts and start+count in starts
  j=end+8;nn,j=readul(j);assert nn==1;nn,j=readul(j);assert nn==1;tyid,j=readul(j);dest,j=readul(j)
  assert types[tyid]=='Ljava/lang/RuntimeException;' and code[dest]==0x000d
 print(c.split('/')[-1],n,len(code))
assert len(code_by)==32
# Independently inspect the emitted byte arrays for fixed IR, HID and descriptor reports.
from ir import CODES,java as ir_java
from hid import DESCRIPTOR,REPORTS,java as hid_java
assert Path('app/src/main/java/in/amit/advikawireless/IrCodes.java').read_text()==ir_java()
assert Path('app/src/main/java/in/amit/advikawireless/HidCodes.java').read_text()==hid_java()
def payloads(n,width):
 code=code_by[(C,n)][1];out=[]
 for i,op,w in walk(code):
  if op==0x300:
   assert code[i+1]==width
   count=code[i+2]|code[i+3]<<16
   out.append(struct.pack('<%dH'%(w-4),*code[i+4:i+w])[:count*width])
 return out
assert payloads('register',1)==[DESCRIPTOR]
assert payloads('bluetoothKey',1)==[r[1] for k,r in sorted(REPORTS.items())]
assert payloads('infrared',4)==[struct.pack('<%dI'%len(pat),*pat) for k,(freq,pat) in sorted(CODES.items())]
print('Verified all three class records, bridge annotations, native branches, HID descriptor/reports, and fixed IR waveforms')
# Execute the emitted Dalvik subset with fake Android objects. This verifies logic and
# exact signal/report bytes independently of the source-language counterpart.
def i32(v):
 v&=0xffffffff;return v if v<0x80000000 else v-0x100000000
class Mock:
 def __init__(self,kind,**kw):self.kind=kind;self.f=kw
events=[]
class VM:
 def __init__(self):
  self.adapter=Mock('adapter',enabled=True)
  self.ir=Mock('ir',has=True)
  self.device=Mock('device')
  self.hid=Mock('hid')
  self.activity=Mock('activity',panel=Mock('view'),state=0,registered=0,reportMode=1,adapter=None,hid=None,host=None,lastHost=None)
  self.allow=True;self.profile_ok=True;self.register_ok=True
 def call(self,md,a):
  cls,name,(rt,ps)=md
  if (cls,name) in code_by:return self.run(cls,name,*a)
  if name=='<init>':
   if len(a)>1:a[0].f['args']=a[1:]
   return None
  if name=='getSystemService':assert a[1]=='consumer_ir';return self.ir
  if name=='hasIrEmitter':return int(a[0].f['has'])
  if name=='transmit':events.append(('ir',a[1],list(a[2])));return None
  if name=='sendReport':events.append(('report',a[1],a[2],bytes(a[3])));return 1
  if name=='getDefaultAdapter':return self.adapter
  if name=='checkSelfPermission':return 0 if self.allow else -1
  if name=='requestPermissions':events.append(('permission',a[1],a[2]));return
  if name=='isEnabled':return int(a[0].f['enabled'])
  if name=='startActivityForResult':events.append(('intent',a[1].f['args'],a[2]));return
  if name=='getProfileProxy':events.append(('proxy',a[2],a[3]));return int(self.profile_ok)
  if name=='getMainExecutor':return Mock('executor')
  if name=='registerApp':events.append(('register',a[1].f['args'],a[5]));return int(self.register_ok)
  if name=='unregisterApp':events.append(('unregister',));return 1
  if name=='closeProfileProxy':events.append(('closeProxy',a[1]));return
  if name=='connect':events.append(('connect',a[1]));return 1
  if name=='putExtra':events.append(('extra',a[1],a[2]));return a[0]
  if name=='getKeyCode':return a[0].f['key']
  if name=='getAction':return a[0].f['action']
  if name=='evaluateJavascript':events.append(('js',a[1]));return
  if name=='dispatchKeyEvent':events.append(('super',a[1]));return 0
  if name=='replyReport':events.append(('reply',a[1],a[2],a[3],bytes(a[4])));return 1
  if name in ('onDestroy','onRequestPermissionsResult','onActivityResult'):return
  raise AssertionError(('unmocked',md))
 def run(self,cls,name,*args):
  md,code,reg,off,tr=code_by[(cls,name)];r=[None]*reg;r[10:10+len(args)]=args
  pc=0;result=None
  for _ in range(20000):
   word=code[pc];op=word&255;a=word>>8;b=word>>12;lo=a&15
   if op==0x12:r[lo]=b if b<8 else b-16
   elif op==0x13:r[a]=signed16(code[pc+1])
   elif op==0x14:r[a]=i32(code[pc+1]|code[pc+2]<<16)
   elif op in (1,7):r[lo]=r[b]
   elif op in (10,12):r[a]=result
   elif op==14:return None
   elif op==15:return r[a]
   elif op==0x1a:r[a]=ss[code[pc+1]]
   elif op==0x22:r[a]=Mock(types[code[pc+1]])
   elif op==0x1f:pass
   elif op==0x23:r[lo]=[0]*r[b]
   elif op==0x26:
    p=pc+signed16(code[pc+1]);w=code[p+1];n=code[p+2]|code[p+3]<<16
    by=struct.pack('<%dH'%((n*w+1)//2),*code[p+4:p+4+(n*w+1)//2]);r[a][:]=[int.from_bytes(by[j:j+w],'little') for j in range(0,n*w,w)]
   elif op in (0x4b,0x4d):
    v=code[pc+1];r[v&255][r[v>>8]]=r[a]
   elif op in (0x52,0x54,0x55):
    f=fields[code[pc+1]];r[lo]=r[b].f.get(f[1],0)
   elif op in (0x59,0x5b,0x5c):
    f=fields[code[pc+1]];r[b].f[f[1]]=r[lo]
   elif op==0x29:pc+=signed16(code[pc+1]);continue
   elif op in (0x32,0x33,0x34,0x36,0x38,0x39,0x3a):
    if op==0x32:yes=r[lo]==r[b]
    elif op==0x33:yes=r[lo]!=r[b]
    elif op==0x34:yes=r[lo]<r[b]
    elif op==0x36:yes=r[lo]>r[b]
    elif op==0x38:yes=not r[a]
    elif op==0x39:yes=bool(r[a])
    else:yes=r[a]<0
    if yes:pc+=signed16(code[pc+1]);continue
   elif op in (0x95,0x96):
    q=code[pc+1];x,y=r[q&255],r[q>>8]
    r[a]=i32(x&y if op==0x95 else x|y)
   elif op in (0xd8,0xdd,0xdf,0xe0,0xe2):
    q=code[pc+1];x=r[q&255];y=q>>8;y=y if y<128 else y-256
    r[a]=i32(x+y if op==0xd8 else x&y if op==0xdd else x^y if op==0xdf else x<<(y&31) if op==0xe0 else (x&0xffffffff)>>(y&31))
   elif op in (0x6e,0x6f,0x70,0x71,0x74,0x75,0x76,0x77):
    dst=methods[code[pc+1]]
    if op>=0x74:rr=list(range(code[pc+2],code[pc+2]+a))
    else:rr=([code[pc+2]>>j&15 for j in (0,4,8,12)]+[lo])[:b]
    result=self.call(dst,[r[x] for x in rr])
   else:raise AssertionError(('emulation',name,pc,op))
   pc+=width(op)
  raise AssertionError(('loop',name))
vm=VM();act=vm.activity
def main(name,*args):return vm.run(C,name,act,*args)
assert main('infrared',0)==1
vm.ir.f['has']=False;assert main('infrared',2026)==0;vm.ir.f['has']=True
for k,(freq,pattern) in CODES.items():
 before=len(events);assert main('infrared',k)==1 and events[before:]==[('ir',freq,pattern)]
assert main('infrared',777)==0
assert main('customNec',0xf700,0x0c)==1 and events[-1]==('ir',*CODES[2026])
for addr,cmd in [(-1,0),(65536,0),(0,-1),(0,256)]:assert main('customNec',addr,cmd)==0
assert main('customNec',0x1234,0xa5)==1
pat=events[-1][2];word=sum((pat[2*i+3]>1000)<<i for i in range(32))
assert word==0x5aa51234 and len(pat)==68 and pat[:2]==[9000,4500] and pat[-2:]==[560,12000]
assert main('bluetoothKey',25)==0
act.f.update(registered=1,hid=vm.hid,host=vm.device,reportMode=1)
for k,(rid,pressed) in REPORTS.items():
 before=len(events);assert main('bluetoothKey',k)==1
 assert events[before:]==[('report',vm.device,rid,pressed),('report',vm.device,rid,bytes(len(pressed)))]
act.f['reportMode']=0;before=len(events);assert main('bluetoothKey',25)==0 and len(events)==before
assert main('bluetoothKey',19)==1 and events[-2][2]==0
act.f.update(registered=0,hid=None,host=None,state=0)
vm.allow=False;main('initBt');assert act.f['state']==1 and events[-1][0]=='permission'
vm.allow=True;vm.adapter.f['enabled']=False;main('initBt');assert act.f['state']==7 and events[-1][0]=='intent'
vm.adapter.f['enabled']=True;main('initBt');assert act.f['state']==2 and events[-1][0]=='proxy' and events[-1][2]==19
listener=events[-1][1];vm.run(P,'onServiceConnected',listener,19,vm.hid)
assert events[-1][0]=='register' and bytes(events[-1][1][-1])==DESCRIPTOR
callback=events[-1][2];vm.run(HC,'onAppStatusChanged',callback,vm.device,1)
assert act.f['registered']==1 and act.f['state']==3 and act.f['lastHost'] is vm.device
main('discover');assert events[-2]==('extra','android.bluetooth.adapter.extra.DISCOVERABLE_DURATION',120)
vm.run(HC,'onConnectionStateChanged',callback,vm.device,2);assert act.f['state']==5 and act.f['host'] is vm.device
vm.run(HC,'onGetReport',callback,vm.device,1,2,2);assert events[-1]==('reply',vm.device,1,2,b'\0\0')
vm.run(HC,'onSetProtocol',callback,vm.device,0);assert act.f['reportMode']==0
vm.run(HC,'onConnectionStateChanged',callback,vm.device,0);assert act.f['state']==3 and not act.f['host']
main('reconnect');assert act.f['state']==4 and events[-1][0]=='connect'
main('stop');assert act.f['state']==0 and not act.f['hid'] and not act.f['registered']
assert main('dispatchKeyEvent',Mock('key',key=24,action=0))==1 and events[-1]==('js','window.hardwareVolume && window.hardwareVolume(24)')
before=len(events);assert main('dispatchKeyEvent',Mock('key',key=25,action=1))==1 and len(events)==before
assert main('dispatchKeyEvent',Mock('key',key=4,action=0))==0 and events[-1][0]=='super'
print('Executed emitted native bytecode against mock Android services: IR codes and custom NEC, HID registration/connection/press-release/boot mode, permissions, discoverability, hardware keys passed')
