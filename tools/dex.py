"""Small deterministic Dalvik assembler for the offline Android test build.
The equivalent normal Android Studio source is in app/src/main/java.
"""
import struct,zlib,hashlib
from pathlib import Path
from ir import CODES
from hid import DESCRIPTOR,REPORTS
def H(*v):return struct.pack('<'+'H'*len(v),*(x&65535 for x in v))
def I(*v):return struct.pack('<'+'I'*len(v),*(x&0xffffffff for x in v))
def ul(v):return bytes([v]) if v<128 else bytes([128|v&127])+ul(v>>7)
def pad(b):return b+bytes(-len(b)%4)
def T(n):return 'L'+n+';'
pkg='in/amit/advikawireless/'
C,P,HC=map(T,[pkg+'Main',pkg+'Profile',pkg+'HidCallback'])
A,W,S,X,Str,V,Run,Q,Bun,Obj,Err,JS,VC,IR=map(T,['android/app/Activity','android/webkit/WebView','android/webkit/WebSettings','android/content/Context','java/lang/String','android/view/View','java/lang/Runnable','java/util/concurrent/ConcurrentLinkedQueue','android/os/Bundle','java/lang/Object','java/lang/RuntimeException','android/webkit/JavascriptInterface','android/webkit/ValueCallback','android/hardware/ConsumerIrManager'])
BA,BP,SL,HD,CB,SDP,QOS,BD,EX,Intent,KE=map(T,['android/bluetooth/BluetoothAdapter','android/bluetooth/BluetoothProfile','android/bluetooth/BluetoothProfile$ServiceListener','android/bluetooth/BluetoothHidDevice','android/bluetooth/BluetoothHidDevice$Callback','android/bluetooth/BluetoothHidDeviceAppSdpSettings','android/bluetooth/BluetoothHidDeviceAppQosSettings','android/bluetooth/BluetoothDevice','java/util/concurrent/Executor','android/content/Intent','android/view/KeyEvent'])
IA,BArr,SA='[I','[B','[Ljava/lang/String;'
strings=set();types=set();fields=set();protos=set();methods=set();body={};annmethods=set()
classes={C:(A,(Run,)),P:(Obj,(SL,)),HC:(CB,())}
def st(s):strings.add(s);return s
def ty(t):types.add(t);return st(t)
def fld(c,n,t):f=(ty(c),st(n),ty(t));fields.add(f);return f
def shorty(t):return 'L' if t[0] in '[L' else t
def meth(c,n,r='V',*ps):
 p=(ty(r),tuple(ty(x) for x in ps));protos.add(p);st(shorty(r)+''.join(shorty(a) for a in ps))
 m=(ty(c),st(n),p);methods.add(m);return m
for c,(supc,iface) in classes.items():
 for t in (c,supc,*iface,Err,JS):ty(t)
panel=fld(C,'panel',W);queue=fld(C,'queue',Q);adapter=fld(C,'adapter',BA);hid=fld(C,'hid',HD)
host=fld(C,'host',BD);last=fld(C,'lastHost',BD);reg=fld(C,'registered','Z');mode=fld(C,'reportMode','Z');state=fld(C,'state','I')
pm=fld(P,'m',C);hm=fld(HC,'m',C)
def fun(c,n,r='V',*ps,js=False):
 global code,payloads
 code=[];payloads=[];m=meth(c,n,r,*ps);body[m]=(code,1+len(ps))
 if js:annmethods.add(m)
 return m
def emit(*v):code.extend(v)
def label(s):emit('@'+s)
def branch(op,s):emit(op,'>'+s)
def eqz(r,s):branch(0x38|r<<8,s)
def nez(r,s):branch(0x39|r<<8,s)
def eq(a,b,s):branch(0x32|a<<8|b<<12,s)
def ne(a,b,s):branch(0x33|a<<8|b<<12,s)
def goto(s):branch(0x29,s)
def call(op,c,n,rs,r='V',*ps):
 m=meth(c,n,r,*ps);assert len(rs)==(0 if op==0x71 else 1)+len(ps),(n,rs,ps)
 if len(rs)>5:
  assert rs==list(range(rs[0],rs[0]+len(rs)));emit((op+6)|len(rs)<<8,('m',m),rs[0])
 else:
  z=rs+[0]*5;emit(op|len(rs)<<12|z[4]<<8,('m',m),sum(z[j]<<(4*j) for j in range(4)))
def v(*a):call(0x6e,*a)
def direct(c,rs,*ps):call(0x70,c,'<init>',rs,'V',*ps)
def static(c,n,rs,r,*ps):call(0x71,c,n,rs,r,*ps)
def sup(c,n,rs,r='V',*ps):call(0x6f,c,n,rs,r,*ps)
def res(r,obj=False):emit((0x0c if obj else 0x0a)|r<<8)
def const(r,n):
 if -8<=n<=7:emit(0x12|r<<8|(n&15)<<12)
 elif -32768<=n<=32767:emit(0x13|r<<8,n)
 else:emit(0x14|r<<8,n&65535,n>>16)
def mov(a,b,obj=False):emit((0x07 if obj else 0x01)|a<<8|b<<12)
def string(r,s):emit(0x1a|r<<8,('s',st(s)))
def new(r,t):emit(0x22|r<<8,('t',ty(t)))
def cast(r,t):emit(0x1f|r<<8,('t',ty(t)))
def get(r,f,o=10):emit((0x54 if f[2][0] in '[L' else 0x55 if f[2]=='Z' else 0x52)|r<<8|o<<12,('f',f))
def put(r,f,o=10):emit((0x5b if f[2][0] in '[L' else 0x5c if f[2]=='Z' else 0x59)|r<<8|o<<12,('f',f))
def setf(f,n,o=10,r=0):const(r,n);put(r,f,o)
def array(r,size,t):emit(0x23|r<<8|size<<12,('t',ty(t)))
def aput(val,arr,idx,obj=False):emit((0x4d if obj else 0x4b)|val<<8,arr|idx<<8)
def arith(op,d,a,b):emit(op|d<<8,a|b<<8)
def lit8(op,d,a,n):emit(op|d<<8,a|(n&255)<<8)
def ret(r=None):emit(0x0e if r is None else (0x0f|r<<8))
def retconst(n,r=0):const(r,n);ret(r)
def try_start():label('try')
def catch_end(value=None):
 label('endtry');label('catch');emit(0x000d)
 if value is None:ret()
 else:retconst(value)
def data_array(r,name,data,width):
 emit(0x26|r<<8,'>'+name,0);payloads.append((name,width,list(data)))
def finish_payloads():
 if sum(not(isinstance(x,str) and x.startswith('@')) for x in code)%2:emit(0)
 for name,width,data in payloads:
  if sum(not(isinstance(x,str) and x.startswith('@')) for x in code)%2:emit(0)
  label(name);emit(0x0300,width,len(data)&65535,len(data)>>16)
  raw=b''.join(int(n).to_bytes(width,'little',signed=False) for n in data);raw+=bytes(-len(raw)%2)
  emit(*struct.unpack('<%dH'%(len(raw)//2),raw))
def oj(r,n,args=(),rtype='V',*ps):v(C,n,[r,*args],rtype,*ps)
def evaljs(s):
 get(0,panel);string(1,s);const(2,0);v(W,'evaluateJavascript',[0,1,2],'V',Str,VC)
def no_if_ir_missing():
 string(1,'consumer_ir');v(X,'getSystemService',[10,1],Obj,Str);res(0,True);cast(0,IR);eqz(0,'no')
 v(IR,'hasIrEmitter',[0],'Z');res(1);eqz(1,'no')
# Activity lifecycle and safe local WebView.
fun(C,'<init>');direct(A,[10]);new(0,Q);direct(Q,[0]);put(0,queue);setf(mode,1);ret()
fun(C,'onCreate','V',Bun)
sup(A,'onCreate',[10,11],'V',Bun);new(0,W);direct(W,[0,10],X);put(0,panel)
v(W,'getSettings',[0],S);res(1,True)
for x,n in [(1,'JavaScriptEnabled'),(1,'DomStorageEnabled'),(0,'AllowFileAccess'),(0,'AllowContentAccess')]:
 const(2,x);v(S,'set'+n,[1,2],'V','Z')
string(1,'AdvikaNative');v(W,'addJavascriptInterface',[0,10,1],'V',Obj,Str);v(A,'setContentView',[10,0],'V',V)
for j,x in enumerate(['https://advika.local/',Path('app/src/main/assets/remote.html').read_text(),'text/html','UTF-8'],1):string(j,x)
const(5,0);v(W,'loadDataWithBaseURL',list(range(6)),'V',Str,Str,Str,Str,Str);ret()
# Bridge requests are posted to the UI thread.
fun(C,'post','V',Str);get(0,queue);v(Q,'add',[0,11],'Z',Obj);get(0,panel);v(V,'post',[0,10],'Z',Run);ret()
for n,x in [('tap','tap'),('enableBluetooth','enable'),('discoverBluetooth','discover'),('reconnectBluetooth','reconnect'),('stopBluetooth','stop')]:
 fun(C,n,js=True);string(0,x);oj(10,'post',[0],'V',Str);ret()
fun(C,'btStatus','I',js=True);get(0,state);ret(0)
fun(C,'run');get(0,queue);v(Q,'poll',[0],Obj);res(1,True);eqz(1,'done');cast(1,Str)
for task,n in [('tap',None),('enable','initBt'),('discover','discover'),('reconnect','reconnect'),('stop','stop')]:
 string(2,task);v(Str,'equals',[1,2],'Z',Obj);res(3);eqz(3,'next'+task)
 if n:oj(10,n)
 else:get(0,panel);const(2,1);v(V,'performHapticFeedback',[0,2],'Z','I')
 ret();label('next'+task)
label('done');ret()
CONNECT='android.permission.BLUETOOTH_CONNECT';ADVERTISE='android.permission.BLUETOOTH_ADVERTISE'
fun(C,'permissions','Z')
for x in [CONNECT,ADVERTISE]:
 string(0,x);v(X,'checkSelfPermission',[10,0],'I',Str);res(0);nez(0,'no')
retconst(1);label('no');retconst(0)
fun(C,'initBt');try_start()
oj(10,'permissions',[],'Z');res(0);nez(0,'allowed')
setf(state,1);const(1,2);array(0,1,SA)
for i,x in enumerate([CONNECT,ADVERTISE]):
 string(2,x);const(3,i);aput(2,0,3,True)
const(1,701);v(A,'requestPermissions',[10,0,1],'V',SA,'I');ret()
label('allowed');static(BA,'getDefaultAdapter',[],BA);res(0,True);put(0,adapter);eqz(0,'error')
v(BA,'isEnabled',[0],'Z');res(1);nez(1,'enabled')
setf(state,7);new(0,Intent);string(1,'android.bluetooth.adapter.action.REQUEST_ENABLE');direct(Intent,[0,1],Str);const(1,702);v(A,'startActivityForResult',[10,0,1],'V',Intent,'I');ret()
label('enabled');get(0,reg);eqz(0,'notregistered');get(0,host);eqz(0,'waiting');setf(state,5);ret()
label('waiting');setf(state,3);ret()
label('notregistered');setf(state,2);get(0,hid);eqz(0,'proxy');oj(10,'register');ret()
label('proxy');get(0,adapter);new(1,P);direct(P,[1,10],C);const(2,19);v(BA,'getProfileProxy',[0,10,1,2],'Z',X,SL,'I');res(0);nez(0,'ok')
label('error');setf(state,6);label('ok');ret()
label('endtry');label('catch');emit(0x000d);setf(state,6);ret()
fun(C,'onRequestPermissionsResult','V','I',SA,IA);sup(A,'onRequestPermissionsResult',[10,11,12,13],'V','I',SA,IA)
const(0,701);ne(11,0,'done');oj(10,'permissions',[],'Z');res(0);eqz(0,'denied');oj(10,'initBt');ret()
label('denied');setf(state,1);label('done');ret()
fun(C,'onActivityResult','V','I','I',Intent);sup(A,'onActivityResult',[10,11,12,13],'V','I','I',Intent)
const(0,702);ne(11,0,'done');const(0,-1);ne(12,0,'done');oj(10,'initBt');label('done');ret()
fun(C,'register');try_start();get(0,hid);eqz(0,'error')
new(0,SDP);string(1,'Advika Wireless Remote');string(2,'TV keyboard and media remote');string(3,'Advika');const(4,64)
const(6,len(DESCRIPTOR));array(5,6,BArr);data_array(5,'descriptor',DESCRIPTOR,1)
direct(SDP,list(range(6)),Str,Str,Str,'B',BArr)
mov(1,0,True);get(0,hid);const(2,0);const(3,0);v(X,'getMainExecutor',[10],EX);res(4,True);new(5,HC);direct(HC,[5,10],C);setf(mode,1,r=6)
v(HD,'registerApp',list(range(6)),'Z',SDP,QOS,QOS,EX,CB);res(0);nez(0,'done')
label('error');setf(state,6);label('done');ret()
label('endtry');label('catch');emit(0x000d);setf(state,6);ret();finish_payloads()
fun(C,'discover');try_start();get(0,reg);eqz(0,'done')
new(0,Intent);string(1,'android.bluetooth.adapter.action.REQUEST_DISCOVERABLE');direct(Intent,[0,1],Str)
string(1,'android.bluetooth.adapter.extra.DISCOVERABLE_DURATION');const(2,120);v(Intent,'putExtra',[0,1,2],Intent,Str,'I')
const(1,703);v(A,'startActivityForResult',[10,0,1],'V',Intent,'I');label('done');ret()
label('endtry');label('catch');emit(0x000d);setf(state,6);ret()
fun(C,'reconnect');try_start();get(0,reg);eqz(0,'done');get(0,hid);eqz(0,'done');get(1,last);eqz(1,'done');get(2,host);nez(2,'done')
setf(state,4,r=2);v(HD,'connect',[0,1],'Z',BD);res(0);nez(0,'done');setf(state,3);label('done');ret()
label('endtry');label('catch');emit(0x000d);setf(state,6);ret()
fun(C,'stop');try_start();get(0,hid);eqz(0,'cleanup');v(HD,'unregisterApp',[0],'Z');get(1,adapter);eqz(1,'cleanup');const(2,19);v(BA,'closeProfileProxy',[1,2,0],'V','I',BP)
label('endtry');goto('cleanup');label('catch');emit(0x000d)
label('cleanup');const(0,0)
for f in (hid,host,reg,state):put(0,f)
ret()
fun(C,'onDestroy');oj(10,'stop');sup(A,'onDestroy',[10]);ret()
# HID reports: paired host only; each button sends press + release.
fun(C,'bluetoothKey','Z','I',js=True);try_start();get(0,reg);eqz(0,'no');get(0,hid);eqz(0,'no');get(1,host);eqz(1,'no')
for k,(rid,report) in sorted(REPORTS.items()):
 const(2,k);ne(11,2,'next'+str(k));const(2,rid);get(5,mode);nez(5,'report'+str(k))
 if rid==2:goto('no')
 else:const(2,0)
 label('report'+str(k));const(4,len(report));array(3,4,BArr);data_array(3,'pressed'+str(k),report,1)
 v(HD,'sendReport',[0,1,2,3],'Z',BD,'I',BArr);res(5)
 array(3,4,BArr);v(HD,'sendReport',[0,1,2,3],'Z',BD,'I',BArr);res(6)
 arith(0x95,5,5,6);ret(5);label('next'+str(k))
label('no');retconst(0);catch_end(0);finish_payloads()
# Infrared candidate frames, only allowlisted IDs.
fun(C,'infrared','Z','I',js=True);try_start();no_if_ir_missing();eqz(11,'yes')
for k,(freq,pat) in sorted(CODES.items()):
 const(2,k);ne(11,2,'next'+str(k));const(2,len(pat));array(3,2,IA);data_array(3,'ir'+str(k),pat,4)
 const(2,freq);v(IR,'transmit',[0,2,3],'V','I',IA);retconst(1,1);label('next'+str(k))
label('no');retconst(0,1);label('yes');retconst(1,1);catch_end(0);finish_payloads()
# Bounded NEC custom code builder. Address stores two on-wire bytes (low first).
fun(C,'customNec','Z','I','I',js=True);try_start()
branch(0x3a|11<<8,'no');const(1,65535);branch(0x36|11<<8|1<<12,'no')
branch(0x3a|12<<8,'no');const(1,255);branch(0x36|12<<8|1<<12,'no')
no_if_ir_missing()
mov(1,11);lit8(0xe0,5,12,16);arith(0x96,1,1,5);lit8(0xdf,5,12,255);lit8(0xe0,5,5,24);arith(0x96,1,1,5)
const(3,68);array(2,3,IA)
for idx,duration in [(0,9000),(1,4500)]:
 const(3,idx);const(4,duration);aput(4,2,3)
const(3,2);const(6,66)
label('loop');const(4,560);aput(4,2,3);lit8(0xd8,3,3,1);lit8(0xdd,5,1,1);eqz(5,'short')
const(4,1690);goto('space');label('short');const(4,560);label('space');aput(4,2,3)
lit8(0xd8,3,3,1);lit8(0xe2,1,1,1);branch(0x34|3<<8|6<<12,'loop')
for idx,duration in [(66,560),(67,12000)]:
 const(3,idx);const(4,duration);aput(4,2,3)
const(1,38000);v(IR,'transmit',[0,1,2],'V','I',IA);retconst(1)
label('no');retconst(0);catch_end(0)
# Physical volume keys; other Android keys delegate normally.
fun(C,'dispatchKeyEvent','Z',KE);v(KE,'getKeyCode',[11],'I');res(0)
for k in (24,25):
 const(1,k);ne(0,1,'next'+str(k));v(KE,'getAction',[11],'I');res(2);nez(2,'consume'+str(k))
 get(0,panel);eqz(0,'consume'+str(k));string(1,'window.hardwareVolume && window.hardwareVolume(%d)'%k);const(2,0);v(W,'evaluateJavascript',[0,1,2],'V',Str,VC)
 label('consume'+str(k));retconst(1);label('next'+str(k))
sup(A,'dispatchKeyEvent',[10,11],'Z',KE);res(0);ret(0)
# Profile listener: service binding and registration.
fun(P,'<init>','V',C);direct(Obj,[10]);put(11,pm);ret()
fun(P,'onServiceConnected','V','I',BP);try_start();const(0,19);ne(11,0,'done');get(0,pm);get(1,state,0);const(2,2);eq(1,2,'register')
get(1,adapter,0);eqz(1,'done');v(BA,'closeProfileProxy',[1,11,12],'V','I',BP);ret()
label('register');cast(12,HD);put(12,hid,0);oj(0,'register');label('done');ret();catch_end()
fun(P,'onServiceDisconnected','V','I');const(0,19);ne(11,0,'done');get(0,pm);const(1,0)
for f in (hid,host,reg,state):put(1,f,0)
label('done');ret()
# HID callback state, report protocol and read-back.
fun(HC,'<init>','V',C);direct(CB,[10]);put(11,hm);ret()
fun(HC,'onAppStatusChanged','V',BD,'Z');get(0,hm);put(12,reg,0);eqz(12,'inactive');eqz(11,'status');put(11,last,0)
label('status');get(1,host,0);eqz(1,'waiting');setf(state,5,0,1);ret()
label('waiting');setf(state,3,0,1);ret()
label('inactive');const(1,0);put(1,host,0);put(1,state,0);ret()
fun(HC,'onConnectionStateChanged','V',BD,'I');get(0,hm);const(1,2);ne(12,1,'connecting')
put(11,host,0);put(11,last,0);setf(mode,1,0,1);setf(state,5,0,1);ret()
label('connecting');const(1,1);ne(12,1,'disconnected');setf(state,4,0,1);ret()
label('disconnected');nez(12,'done');setf(host,0,0,1);get(1,reg,0);eqz(1,'inactive');setf(state,3,0,1);ret()
label('inactive');setf(state,0,0,1);label('done');ret()
fun(HC,'onSetProtocol','V',BD,'B');get(0,hm);eqz(12,'boot');setf(mode,1,0,1);ret();label('boot');setf(mode,0,0,1);ret()
fun(HC,'onGetReport','V',BD,'B','B','I');try_start();get(0,hm);get(0,hid,0);eqz(0,'done')
branch(0x3a|13<<8,'done');const(1,2);branch(0x36|13<<8|1<<12,'done');eq(13,1,'small');const(1,8);goto('reply')
label('small');const(1,2);label('reply');array(4,1,BArr);v(HD,'replyReport',[0,11,12,13,4],'Z',BD,'B','B',BArr);label('done');ret();catch_end()
fun(HC,'onVirtualCableUnplug','V',BD);get(0,hm);const(1,0);put(1,host,0);put(1,last,0);get(1,reg,0);eqz(1,'inactive');setf(state,3,0,1);ret();label('inactive');setf(state,0,0,1);ret()
# DEX layout. Sort all ID tables and emit three class data records and one JS annotation directory.
strings=sorted(strings);types=sorted(types);fields=sorted(fields);protos=sorted(protos);methods=sorted(methods);classes=dict(sorted(classes.items()))
def ix(seq):return {x:i for i,x in enumerate(seq)}
s,t,f,p,m=map(ix,[strings,types,fields,protos,methods]);tables={'m':m,'f':f,'s':s,'t':t}
off=112;header=b'';mapping=[(0,1,0)]
for k,seq,size in [(1,s,4),(2,t,4),(3,p,12),(4,f,8),(5,m,8),(6,classes,32)]:
 header+=I(len(seq),off);mapping.append((k,len(seq),off));off+=size*len(seq)
blob=bytearray()
def pos():return off+len(blob)
def align():blob.extend(bytes(-pos()%4))
def item(k,n):mapping.append((k,n,pos()))
def add(data):start=pos();blob.extend(data);return start
item(0x2002,len(s));strids=b''
for x in strings:
 assert '\0' not in x and all(ord(c)<65536 for c in x)
 strids+=I(add(ul(len(x))+x.encode()+b'\0'))
align();lists=sorted({r[1] for r in protos if r[1]}|{tuple(sorted(v[1])) for v in classes.values() if v[1]})
item(0x1001,len(lists));loc={():0}
for x in lists:loc[x]=add(pad(I(len(x))+H(*(t[y] for y in x))))
item(0x2004,1);annotation=add(bytes([1])+ul(t[JS])+ul(0));align();item(0x1003,1);aset=add(I(1,annotation))
item(0x2006,1);adir=add(I(0,0,len(annmethods),0)+b''.join(I(m[x],aset) for x in sorted(annmethods)))
item(0x2001,len(body));codes={}
for md in sorted(body):
 ins,nargs=body[md];align();ops=[];labels={}
 for x in ins:
  if isinstance(x,str) and x.startswith('@'):labels[x[1:]]=len(ops)
  elif isinstance(x,tuple):ops.append(tables[x[0]][x[1]])
  else:ops.append(x)
 for i,x in enumerate(ops):
  if isinstance(x,str) and x.startswith('>'):
   delta=labels[x[1:]]-i+1;assert -32768<=delta<32768 and delta
   ops[i]=delta
 hastry='try' in labels
 data=H(10+nargs,nargs,6,int(hastry))+I(0,len(ops))+H(*ops)
 if hastry:
  start,end,handler=map(labels.__getitem__,('try','endtry','catch'));assert start<end and ops[handler]==13 and end-start<65536
  data=pad(data)+I(start)+H(end-start,1)+ul(1)+ul(1)+ul(t[Err])+ul(handler)
 codes[md]=add(data)
item(0x2000,len(classes));cls_off={}
for c in classes:
 ff=[x for x in fields if x[0]==c];directs=[x for x in sorted(body) if x[0]==c and x[1]=='<init>'];virtuals=[x for x in sorted(body) if x[0]==c and x[1]!='<init>']
 data=ul(0)+ul(len(ff))+ul(len(directs))+ul(len(virtuals));prev=0
 for x in ff:
  data+=ul(f[x]-prev)+ul(0x41 if c==C and x in (adapter,hid,host,last,reg,mode,state) else 1);prev=f[x]
 for group in [directs,virtuals]:
  prev=0
  for x in group:data+=ul(m[x]-prev)+ul(0x10001 if x[1]=='<init>' else 1)+ul(codes[x]);prev=m[x]
 cls_off[c]=add(data)
align();item(0x1000,1);mapoff=add(I(len(mapping))+b''.join(H(k,0)+I(n,o) for k,n,o in mapping))
ids=strids+b''.join(I(s[x]) for x in types)
ids+=b''.join(I(s[shorty(rt)+''.join(shorty(i) for i in ps)],t[rt],loc[ps]) for rt,ps in protos)
ids+=b''.join(H(t[cls],t[tpe])+I(s[name]) for cls,name,tpe in fields)
ids+=b''.join(H(t[cls],p[proto])+I(s[name]) for cls,name,proto in methods)
for c,(superc,iface) in classes.items():ids+=I(t[c],0x11,t[superc],loc[tuple(sorted(iface))],0xffffffff,adir if c==C else 0,cls_off[c],0)
assert len(ids)+112==off
data=I(pos(),112,0x12345678,0,0,mapoff)+header+I(len(blob),off)+ids+blob
data=hashlib.sha1(data).digest()+data
dex=b'dex\n035\0'+I(zlib.adler32(data))+data;Path('classes.dex').write_bytes(dex)
print('DEX',len(dex),len(body),'methods',len(classes),'classes')
