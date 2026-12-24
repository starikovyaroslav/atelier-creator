"""Compatibility fixture, not a production rig or synthetic motion.
Takes an existing original Atelier MDL v10 with zero bind rotations and
uses the *existing* Xash 7c58854 extended Studio layout. Guarded test only.
Source engine/studio.h and ref/gl/gl_studio.c define bit flags, boneinfo
after bones, 4 x byte weights/indices and two blend info offsets.
"""
import argparse,struct,pathlib,math,json,hashlib
def convert(source,out):
    a=bytearray(source.read_bytes())
    i=lambda p:struct.unpack_from('<i',a,p)[0]
    f=lambda p:struct.unpack_from('<3f',a,p)
    wi=lambda p,v:struct.pack_into('<i',a,p,v)
    wf=lambda p,v:struct.pack_into('<3f',a,p,*v)
    def append(n):
        p=(len(a)+3)&~3;a.extend(b'\0'*(p-len(a)+n));return p
    if a[:4]!=b'IDST' or i(4)!=10 or i(72)!=len(a) or i(136)&0xC0000000:raise ValueError('Expected original unweighted v10 fixture')
    n,old=i(140),i(144)
    if not 1<=n<128:raise ValueError('Bad bones')
    table=bytes(a[old:old+n*112]);new=append(n*(112+128));a[new:new+len(table)]=table;wi(144,new)
    world=[];parents=[];names=[]
    for k in range(n):
        b=new+k*112;parent=i(b+32);pos=f(b+64);rot=f(b+76)
        if any(abs(x)>1e-6 for x in rot) or parent>=k:raise ValueError('Fixture requires translation-only parent-first bind pose')
        parents.append(parent);world.append(tuple(pos[j]+(world[parent][j] if parent>=0 else 0) for j in range(3)))
        names.append(bytes(a[b:b+32]).split(b'\0')[0].decode('ascii'))
        bi=new+n*112+k*128;x,y,z=world[-1]
        struct.pack_into('<12f',a,bi,1,0,0,-x,0,1,0,-y,0,0,1,-z)
        struct.pack_into('<4f',a,bi+48,0,0,0,1);struct.pack_into('<4f',a,bi+72,0,0,0,1)
    # A handful of existing elbow/knee vertices near the pivot use two
    # nonzero weights to force the real weighted code path. These are
    # test-only blends, not authored final weights.
    parts,base=i(204),i(208);weighted=0;verts=0
    for p in range(parts):
        b=base+p*76
        for k in range(i(b+64)):
            m=i(b+72)+k*112;vcount,vi,vp=i(m+80),i(m+84),i(m+88)
            nc,ni,np=i(m+92),i(m+96),i(m+100)
            if nc!=vcount or not 0<vcount<=1800:raise ValueError('Unexpected fixture normal/vertex layout')
            vw,nw=append(vcount*8),append(nc*8);wi(m+104,vw);wi(m+108,nw)
            for q in range(vcount):
                bone=a[vi+q];parent=parents[bone];local=f(vp+q*12)
                wf(vp+q*12,tuple(local[j]+world[bone][j] for j in range(3)))
                blend=parent>=0 and ('_shin' in names[bone] or '_fore' in names[bone]) and math.sqrt(sum(x*x for x in local))<5
                record=struct.pack('<4B4b',128,127,0,0,bone,parent,-1,-1) if blend else struct.pack('<4B4b',255,0,0,0,bone,-1,-1,-1)
                a[vw+q*8:vw+q*8+8]=record;a[nw+q*8:nw+q*8+8]=record
                weighted+=int(blend);verts+=1
    if not weighted:raise ValueError('No two-bone test samples')
    struct.pack_into('<I',a,136,i(136)|0xC0000000);wi(72,len(a));out.write_bytes(a)
    return {'sourceSha256':hashlib.sha256(source.read_bytes()).hexdigest(),'fixtureSha256':hashlib.sha256(a).hexdigest(),'bones':n,'vertices':verts,'twoBoneVertices':weighted,'bytes':len(a),'note':'Format probe only: existing model/animations, test blends, no final art claim'}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=pathlib.Path);p.add_argument('out',type=pathlib.Path);a=p.parse_args();print(json.dumps(convert(a.source,a.out),indent=2))
