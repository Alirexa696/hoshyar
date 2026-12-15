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
import re, hashlib, zlib
SPLASH_MS = int(os.environ.get('SPLASH_MS', '2500'))
def patch_splash_dex(d):
    # Changes in main._activity_create: splash display time (1500 ms -> SPLASH_MS) and splash view bounds.
    off = 1462340; old = bytes([0x16, 0x04, 0xDC, 0x05]); assert d[off:off+4] == old, 'dex layout differs'
    assert 0 < SPLASH_MS < 32768
    d = bytearray(d); d[off:off+4] = bytes([0x16, 0x04]) + SPLASH_MS.to_bytes(2, 'little')
    # Splash view: full screen instead of a band (top 25%y -> 0, height 30%y -> 100%y). const/high16 v1, <float>
    for o, before, after in ((1463740, '1501c841', '15010000'), (1463780, '1501f041', '1501c842')):
        assert d[o:o+4] == bytes.fromhex(before), 'dex layout differs'
        d[o:o+4] = bytes.fromhex(after)
    # Splash frame count 78 -> 44: far fewer bitmaps to decode before the animation starts. const/16 v1, <count>
    o = d.find(bytes.fromhex('13014e00'), off, off + 2000); assert o == 1463324, 'dex layout differs'
    d[o+2:o+4] = (44).to_bytes(2, 'little')
    # Activity_Resume rewritten: start the animation and re-arm the splash timer at that moment, so the splash ends
    # SPLASH_MS after the animation started (animation ~1.5 s + about 1 s pause), however long loading took.
    # (the old body only started the animation and loaded the now transparent halo overlay layout "wwwe")
    r = 1463896; n = 58 * 2
    assert d[r:r+8] == bytes.fromhex('6200db6154007561') and d[r+n-2:r+n] == bytes.fromhex('1102'), 'dex layout differs'
    code = bytes.fromhex(
        '6200db61' '54007561' '6e10225a0000'    # mostCurrent.AnimatedAndroid.Start
        '6200c861'                              # sget-object v0, tims
        '1201' '6e207a151000'                   # tims.Enabled = False
        '1211' '6e207a151000'                   # tims.Enabled = True  (countdown starts now)
        '1a020000' '1102')                      # return ""
    d[r:r+n] = code + bytes(n - len(code))      # rest: nop
    # Splash replayed: the animation was created with OneShot=False, so it looped. Pass v6 (holds true) to setOneShot instead of v3 (false).
    # v6 was also used for the two MediaPlayer strings in that spot; those move to v7 (free at that point).
    c = 1463574
    assert d[c:c+2] == bytes.fromhex('1a06') and d[c+4:c+6] == bytes.fromhex('6e30') and d[c+8:c+10] == bytes.fromhex('1006'), 'dex layout differs'
    assert d[c+26:c+28] == bytes.fromhex('1a06') and d[c+30:c+32] == bytes.fromhex('6e30') and d[c+34:c+36] == bytes.fromhex('1006'), 'dex layout differs'
    assert d[c+60:c+62] == bytes.fromhex('6e20') and d[c+64:c+66] == bytes.fromhex('3000'), 'dex layout differs'
    d[c+1] = 0x07; d[c+9] = 0x07; d[c+27] = 0x07; d[c+35] = 0x07   # const-string v6/v7 and the two invoke args
    d[c+64:c+66] = bytes.fromhex('6000')                           # setOneShot(v0, v3) -> (v0, v6)
    d[12:32] = hashlib.sha1(bytes(d[32:])).digest()
    d[8:12] = (zlib.adler32(bytes(d[12:])) & 0xffffffff).to_bytes(4, 'little')
    return bytes(d)
def pad(txt,n):
    b=txt.encode(); assert len(b)<=n,(txt,len(b),n); return b+b' '*(n-len(b))
def patch_bal(n,d):
    def sub(old,new,minc=1):
        nonlocal d
        assert len(old)==len(new),(old,new)
        d2,c=re.subn(re.escape(old),lambda m:new,d,flags=re.I); assert c>=minc,(n,old,c); d=d2
    if n=='assets/abo.bal':
        sub('شرکت آرکا الکترونیک'.encode(),pad('نسخه '+VNAME,36))
        sub(b'09014501988',b' '*11)
        sub(b'asliset1 back.png',b'aboutviragost.png',2)
    elif n=='assets/loginlayout.bal':
        sub('راه های ارتباطی'.encode(),b' '*len('راه های ارتباطی'.encode()))
        sub(b'call.png',b'blnk.png',2)
    elif n=='assets/wwwe.bal':
        # splash only: the blurred halo (yu6.png) laid over the animation is swapped for a clear image
        sub(b'yu6.png',b'yu0.png')
    return d
zin=zipfile.ZipFile(SRC); zout=zipfile.ZipFile(OUT,'w')
stats={'assets':0,'icon':0,'manifest':0,'skipped_sig':0,'kept':0}
for zi in zin.infolist():
    n=zi.filename
    if n.startswith('META-INF/'): stats['skipped_sig']+=1; continue
    data=zin.read(n); comp=zi.compress_type
    if n=='classes6.dex': data=patch_splash_dex(data); stats['dex']=1
    if n in ('assets/abo.bal','assets/loginlayout.bal','assets/wwwe.bal'): data=patch_bal(n,data); stats['bal']=stats.get('bal',0)+1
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
