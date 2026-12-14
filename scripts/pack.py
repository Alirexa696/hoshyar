import zipfile, struct, os, sys, shutil
import os
B=os.environ['WORK']
SRC=B+'/apk2/app.apk'; OUT=B+'/build/unsigned.apk'
OLD='ARKA S2_4.5'; NEW=os.environ.get('APP_LABEL','Hoshyar')
VNAME=os.environ.get('VERSION_NAME','1.0.0'); VCODE=int(os.environ.get('VERSION_CODE','1'))
def patch_vcode(rest,names):
    rest=bytearray(rest); p=0; iman=names.index('manifest'); ivc=names.index('versionCode')
    while p+8<=len(rest):
        t,hs,sz=struct.unpack_from('<HHI',rest,p)
        if t==0x0102:
            name,=struct.unpack_from('<I',rest,p+20)
            astart,asize,acount=struct.unpack_from('<HHH',rest,p+24)
            if name==iman:
                for k in range(acount):
                    a=p+16+astart+k*asize
                    an,=struct.unpack_from('<I',rest,a+4); dt=rest[a+15]
                    if an==ivc and dt==0x10: struct.pack_into('<I',rest,a+16,VCODE); return bytes(rest)
                raise SystemExit('versionCode attr not found')
        p+=sz
    raise SystemExit('manifest element not found')
def patch_label(m):
    assert struct.unpack_from('<HH',m,0)==(3,8)
    p=8; typ,hs,size,sc,stc,flags,ss,sts=struct.unpack_from('<HHIIIIII',m,p)
    assert typ==1 and stc==0 and not (flags&0x100), (typ,stc,flags)
    offs=struct.unpack_from('<%dI'%sc,m,p+28); base=p+ss
    strs=[]
    for i in range(sc):
        q=base+offs[i]; n=struct.unpack_from('<H',m,q)[0]; q2=q+2
        if n&0x8000: n=((n&0x7fff)<<16)|struct.unpack_from('<H',m,q+2)[0]; q2=q+4
        strs.append(m[q:q2+n*2+2])
    for o,nw in ((OLD,NEW),('new',VNAME)):
        hit=[i for i,s in enumerate(strs) if s[2:-2].decode('utf-16le')==o]
        assert len(hit)==1,(o,hit)
        strs[hit[0]]=struct.pack('<H',len(nw))+nw.encode('utf-16le')+b'\0\0'
    data=b''; noffs=[]
    for s in strs: noffs.append(len(data)); data+=s
    data+=b'\0'*((-len(data))%4)
    hdr=struct.pack('<HHIIIIII',1,28,28+4*sc+len(data),sc,0,flags,28+4*sc,0)
    pool=hdr+struct.pack('<%dI'%sc,*noffs)+data
    rest=patch_vcode(m[p+size:],[x[2:-2].decode('utf-16le') for x in strs])
    body=pool+rest
    return struct.pack('<HHI',3,8,8+len(body))+body
import re
def pad(txt,n):
    b=txt.encode(); assert len(b)<=n,(txt,len(b),n); return b+b' '*(n-len(b))
def patch_bal(n,d):
    def sub(old,new,minc=1):
        nonlocal d
        assert len(old)==len(new),(old,new)
        d2,c=re.subn(re.escape(old),lambda m:new,d,flags=re.I); assert c>=minc,(n,old,c); d=d2
    if n=='assets/abo.bal':
        sub('شرکت آرکا الکترونیک'.encode(),pad('شرکت ویراگستر',36))
        sub(b'09014501988',pad('نسخه '+VNAME,11) if False else pad('v'+VNAME,11))
        sub(b'asliset1 back.png',b'aboutviragost.png',2)
    elif n=='assets/loginlayout.bal':
        sub('راه های ارتباطی'.encode(),b' '*len('راه های ارتباطی'.encode()))
        sub(b'call.png',b'blnk.png',2)
    return d
zin=zipfile.ZipFile(SRC); zout=zipfile.ZipFile(OUT,'w')
stats={'assets':0,'icon':0,'manifest':0,'skipped_sig':0,'kept':0}
for zi in zin.infolist():
    n=zi.filename
    if n.startswith('META-INF/'): stats['skipped_sig']+=1; continue
    data=zin.read(n); comp=zi.compress_type
    if n in ('assets/abo.bal','assets/loginlayout.bal'): data=patch_bal(n,data); stats['bal']=stats.get('bal',0)+1
    if n=='AndroidManifest.xml': data=patch_label(data); stats['manifest']+=1
    elif n=='res/drawable/icon.png': data=open(B+'/build/res_drawable/icon.png','rb').read(); stats['icon']+=1
    elif n.startswith('assets/') and os.path.exists(B+'/build/'+n): data=open(B+'/build/'+n,'rb').read(); stats['assets']+=1
    else: stats['kept']+=1
    ni=zipfile.ZipInfo(n,date_time=zi.date_time); ni.compress_type=comp; ni.external_attr=zi.external_attr
    zout.writestr(ni,data)
have={z.filename for z in zin.infolist()}
for f in sorted(os.listdir(B+'/build/assets')):
    n='assets/'+f
    if n not in have:
        zout.writestr(zipfile.ZipInfo(n,date_time=(2026,12,14,0,0,0)),open(B+'/build/'+n,'rb').read(),zipfile.ZIP_DEFLATED); stats['new']=stats.get('new',0)+1
zout.close(); print(stats); print('resources.arsc compress:',[ (z.filename,z.compress_type) for z in zin.infolist() if z.filename=='resources.arsc'])
