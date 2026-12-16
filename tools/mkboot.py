#!/usr/bin/env python3
"""mkboot.py STOCK_BOOT IMAGE DTB INIT BUSYBOX FWDIR OUT"""
import sys,struct,gzip,hashlib,subprocess,os
stock,image,dtb,init,bb,fw,out=sys.argv[1:8]
s=open(stock,'rb').read(); h=list(struct.unpack('<10I',s[8:48])); ps=h[7]
pad=lambda b:b+b'\0'*(-len(b)%ps)
sdt=s[ps+sum(len(pad(b'x'*n)) for n in (h[0],h[2],h[4])):][:h[8]]
d=subprocess.run(['dtc','-q','-I','dtb','-O','dtb','-p','8192',dtb],capture_output=True,check=True).stdout
d=pad(d); th=bytearray(sdt[:0x800]); struct.pack_into('<I',th,0x24,len(d)); dt=bytes(th)+d
ents=[]
def add(n,mode,data=b'',maj=0,mn=0): ents.append((n,mode,data,maj,mn))
for n in ['.','bin','dev','lib','lib/firmware','lib/firmware/brcm']: add(n,0o40755)
add('dev/console',0o20600,b'',5,1)
add('bin/busybox',0o100755,open(bb,'rb').read()); add('init',0o100755,open(init,'rb').read())
for f in sorted(os.listdir(fw)): add('lib/firmware/brcm/'+f,0o100644,open(f'{fw}/{f}','rb').read())
c=b''
for i,(n,m,data,a,b) in enumerate(ents+[('TRAILER!!!',0,b'',0,0)],1):
    nm=n.encode()+b'\0'
    c+=b'070701'+b''.join(b'%08X'%v for v in (i,m,0,0,1,0,len(data),0,0,a,b,len(nm),0))+nm
    c+=b'\0'*(-len(c)%4)+data; c+=b'\0'*(-len(c)%4)
rd=gzip.compress(c,9,mtime=0); k=open(image,'rb').read()
hd=bytearray(s[:ps])
struct.pack_into('<I',hd,8,len(k)); struct.pack_into('<I',hd,16,len(rd)); struct.pack_into('<I',hd,40,len(dt))
hd[64:576]=b'\0'*512
sha=hashlib.sha1()
for blob in (k,rd,b'',dt): sha.update(blob); sha.update(struct.pack('<I',len(blob)))
hd[576:608]=sha.digest()+b'\0'*12
img=bytes(hd)+pad(k)+pad(rd)+pad(dt)+b'SEANDROIDENFORCE'
assert len(img)<=32*1024*1024, 'too big for BOOT'
open(out,'wb').write(img); print(out,len(img))
