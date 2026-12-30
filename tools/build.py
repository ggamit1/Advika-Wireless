import struct,hashlib,zipfile,io,os,datetime as dt
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric import rsa,padding
from cryptography.hazmat.primitives import hashes,serialization as ser
from cryptography import x509
from dex import H,I,pad
def axml():
 android='http://schemas.android.com/apk/res/android'
 attrs={'required':0x0101028e,'icon':0x01010002,'theme':0x01010000,'label':0x01010001,'name':0x01010003,'exported':0x01010010,'minSdkVersion':0x0101020c,'versionCode':0x0101021b,'versionName':0x0101021c,'targetSdkVersion':0x01010270,'allowBackup':0x01010280,'usesCleartextTraffic':0x010104ec}
 strings=list(attrs)
 def idx(s):
  if s not in strings: strings.append(s)
  return strings.index(s)
 null=0xffffffff;uri=idx(android);pref=idx('android')
 nodes=[]
 def node(k,data):nodes.append(H(k,16)+I(16+len(data),1,null)+data)
 node(0x100,I(pref,uri))
 def begin(tag,**kw):
  data=b''
  for key,val in sorted(kw.items(),key=lambda a:attrs.get(a[0],0)):
   if type(val)==str:kind=3;raw=v=idx(val)
   else:
    raw=null
    if type(val)==tuple:kind,v=val
    elif type(val)==bool:kind=18;v=null if val else 0
    else:kind=16;v=val
   data+=I(uri if key in attrs else null,idx(key),raw)+H(8,kind<<8)+I(v)
  node(0x102,I(null,idx(tag))+H(20,20,len(kw),0,0,0)+data)
 def end(tag):node(0x103,I(null,idx(tag)))
 def leaf(tag,**kw):begin(tag,**kw);end(tag)
 begin('manifest',package='in.amit.advikawireless',versionCode=1,versionName='1.0')
 leaf('uses-sdk',minSdkVersion=31,targetSdkVersion=34)
 for a in ('TRANSMIT_IR','BLUETOOTH_CONNECT','BLUETOOTH_ADVERTISE'):leaf('uses-permission',name='android.permission.'+a)
 leaf('uses-feature',name='android.hardware.consumerir',required=False)
 leaf('uses-feature',name='android.hardware.bluetooth',required=False)
 begin('application',theme=(1,0x01030009),label='Advika Wireless Remote',icon=(1,0x7f010000),allowBackup=False)
 begin('activity',name='in.amit.advikawireless.Main',exported=True)
 begin('intent-filter');leaf('action',name='android.intent.action.MAIN');leaf('category',name='android.intent.category.LAUNCHER')
 for tag in ['intent-filter','activity','application','manifest']:end(tag)
 node(0x101,I(pref,uri))
 buf=b'';offs=b''
 for u in strings:
  offs+=I(len(buf));buf+=H(len(u))+u.encode('utf-16le')+H(0)
 st=28+len(offs);pool=H(1,28)+I(st+len(pad(buf)),len(strings),0,0,st,0)+offs+pad(buf)
 res=H(0x180,8)+I(8+len(attrs)*4,*attrs.values())
 allparts=pool+res+b''.join(nodes)
 return H(3,8)+I(8+len(allparts))+allparts
def pool(strings):
 buf=b''; offsets=b''
 for s in strings:
  offsets+=I(len(buf));buf+=H(len(s))+s.encode('utf-16le')+H(0)
 start=28+len(offsets)
 return H(1,28)+I(start+len(pad(buf)),len(strings),0,0,start,0)+offsets+pad(buf)

def resources():
 # Android resource table: one package, one drawable, one PNG path.
 gp=pool(['res/drawable-nodpi/ic_launcher.png'])
 tp=pool(['drawable']);kp=pool(['ic_launcher'])
 spec=H(0x0202,16)+I(20)+bytes([1,0])+H(0)+I(1,0x40000000)
 cfg=bytearray(64);struct.pack_into('<I',cfg,0,64);struct.pack_into('<H',cfg,14,0xffff)
 header=20+len(cfg);start=header+4
 entry=H(8,0)+I(0)+H(8,0x0300)+I(0)
 typ=H(0x0201,header)+I(start+len(entry))+bytes([1,0])+H(0)+I(1,start)+cfg+I(0)+entry
 body=tp+kp+spec+typ
 pkg=H(0x0200,288)+I(288+len(body),0x7f)+'in.amit.advikawireless'.encode('utf-16le').ljust(256,b'\0')+I(288,1,288+len(tp),1,0)+body
 return H(2,12)+I(12+len(gp)+len(pkg),1)+gp+pkg

def u64(n):return struct.pack('<Q',n)
def lp(a):return I(len(a))+a
def sha(b):return hashlib.sha256(b).digest()
out=io.BytesIO()
with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED) as z:
 z.writestr("AndroidManifest.xml",axml())
 z.write("classes.dex","classes.dex")
 zi=zipfile.ZipInfo('resources.arsc')
 zi.compress_type=zipfile.ZIP_STORED
 extra=(- (out.tell()+30+len(zi.filename)+4))%4
 zi.extra=H(0xd935,extra)+bytes(extra)
 z.writestr(zi,resources())
 z.write('app/src/main/res/drawable-nodpi/ic_launcher.png','res/drawable-nodpi/ic_launcher.png')
raw=out.getvalue(); e=raw[-22:]; co=struct.unpack_from('<I',e,16)[0]
front,center=raw[:co],raw[co:-22]
assert e[:4]==b'PK\x05\x06'
digest=sha(b'\x5a'+I(3)+b''.join(sha(b'\xa5'+lp(x)) for x in [front,center,e]))
keypath=Path('.localkey')
if not keypath.exists():
 key=rsa.generate_private_key(public_exponent=65537,key_size=3072)
 with os.fdopen(os.open(keypath,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600),'wb') as h:h.write(key.private_bytes(ser.Encoding.PEM,ser.PrivateFormat.PKCS8,ser.NoEncryption()))
else:key=ser.load_pem_private_key(keypath.read_bytes(),None)
name=x509.Name([x509.NameAttribute(x509.NameOID.COMMON_NAME,'Advika Wireless local test build')])
if not Path('.cert').exists():
 cert=x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(key.public_key()).serial_number(x509.random_serial_number()).not_valid_before(dt.datetime(2025,1,1)).not_valid_after(dt.datetime(2055,1,1)).sign(key,hashes.SHA256())
 Path('.cert').write_bytes(cert.public_bytes(ser.Encoding.DER))
der=Path('.cert').read_bytes()
pub=key.public_key().public_bytes(ser.Encoding.DER,ser.PublicFormat.SubjectPublicKeyInfo)
alg=I(0x103)
data=lp(lp(alg+lp(digest)))+lp(lp(der))+lp(b'')
sig=key.sign(data,padding.PKCS1v15(),hashes.SHA256())
signer=lp(data)+lp(lp(alg+lp(sig)))+lp(pub)
blockdata=I(0x7109871a)+lp(lp(signer))
pairs=u64(len(blockdata))+blockdata
size=u64(len(pairs)+24)
block=size+pairs+size+b'APK Sig Block 42'
apk=front+block+center+e[:16]+I(co+len(block))+e[20:]
Path('AdvikaWireless.apk').write_bytes(apk)
print(len(apk),sha(apk).hex())
