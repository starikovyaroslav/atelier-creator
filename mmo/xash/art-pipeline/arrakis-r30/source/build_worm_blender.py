"""Original R30 Blender-authoring source. Native metres, +X forward, +Z up."""
import bpy, math, numpy as np, json
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi,sqrt
R=Path(__file__).resolve().parents[1];D=R/'kit';D.mkdir(exist_ok=True);bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.preferences.filepaths.save_version=0
NAMES=['hide','scute','collar','throat','lip','tooth','jaw'];mats=[]
for k,n in enumerate(NAMES):
 m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=[.84,.77,.88,.48,.61,.5,.87][k]
 tex=nt.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(R/'maps'/(n+'.png')));tex.image.pack();nt.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
 h=nt.nodes.new('ShaderNodeTexImage');h.image=bpy.data.images.load(str(R/'maps'/(n+'_height.png')));h.image.colorspace_settings.name='Non-Color';h.image.pack();bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.36;bump.inputs['Distance'].default_value=.10 if k<3 else .035;nt.links.new(h.outputs['Color'],bump.inputs['Height']);nt.links.new(bump.outputs['Normal'],bs.inputs['Normal']);mats.append(m)
cols={}
for n in ('head','body'):
 c=bpy.data.collections.new('arrakis_worm_'+n);bpy.context.scene.collection.children.link(c);cols[n]=c

def mesh(role,name,verts,faces,uvs,mat,smooth=True):
 d=bpy.data.meshes.new(name);d.from_pydata(verts,[],faces);d.update();o=bpy.data.objects.new(name,d);cols[role].objects.link(o);o['role']=role;o['class']=name.split(':')[0];
 for m in mats:d.materials.append(m)
 uv=d.uv_layers.new(name='Organic longitudinal UV')
 for poly,coords,k in zip(d.polygons,uvs,mat if isinstance(mat,list) else [mat]*len(faces)):
  poly.use_smooth=smooth;poly.material_index=k
  for l,q in zip(poly.loop_indices,coords):uv.data[l].uv=q
 return o

def radial(x,r,a,petal=0,rough=0,phase=0):
 return r*(1+petal*cos(3*a+.24)+rough*(.53*sin(9*a+.81*x+phase)+.31*cos(17*a-.63*x)+.16*sin(23*a+.35*x)))
# body x, radius, irregularity. Recessed neck folds away from widest plates.
B=[(-3.5,2.15,.008),(-3.47,2.63,.012),(-3.36,3.06,.014),(-3.23,3.18,.018),(-3.03,3.22,.022),(-2.84,3.27,.026),(-2.62,3.36,.032),(-2.42,3.49,.04),(-2.21,3.60,.042),(-1.96,3.69,.04),(-1.69,3.52,.05),(-1.46,3.45,.046),(-1.24,3.58,.047),(-.98,3.72,.052),(-.73,3.6,.05),(-.50,3.49,.044),(-.24,3.6,.048),(.03,3.72,.05),(.28,3.61,.048),(.55,3.51,.046),(.80,3.65,.047),(1.03,3.73,.05),(1.31,3.61,.05),(1.55,3.47,.044),(1.79,3.40,.038),(2.00,3.36,.03),(2.25,3.32,.025),(2.51,3.27,.022),(2.78,3.23,.02),(3.06,3.18,.018),(3.23,3.14,.016),(3.36,3.03,.014),(3.47,2.63,.012),(3.5,2.15,.008)]
# head: x, radius, tri-fold lobe, axial lip modulation, roughness. Front legacy silhouette preserved.
H=[(-5.5,1.50,.005,0,.008),(-5.47,2.32,.008,0,.01),(-5.35,2.91,.011,0,.013),(-5.19,3.17,.014,0,.019),(-4.93,3.23,.015,0,.022),(-4.60,3.28,.02,0,.028),(-4.22,3.36,.026,.012,.035),(-3.84,3.49,.03,.025,.036),(-3.45,3.67,.035,.045,.038),(-3.08,3.78,.033,.045,.04),(-2.72,3.72,.038,.035,.04),(-2.35,3.79,.044,.05,.042),(-1.95,3.91,.045,.06,.043),(-1.12,4.14,.055,.09,.046),(-.70,4.25,.065,.11,.046),(-.24,4.43,.082,.15,.046),(.22,4.56,.10,.19,.047),(.69,4.70,.12,.25,.046),(1.13,4.81,.145,.34,.042),(1.62,4.91,.165,.45,.04),(2.08,4.94,.19,.56,.036),(2.55,4.89,.215,.74,.034),(3.56,4.51,.255,.98,.03),(4.08,4.20,.275,1.06,.026)]
L=[H[-1],(4.14,4.11,.264,1.02,.026),(4.08,3.94,.24,.98,.027),(3.94,3.77,.215,.88,.028),(3.67,3.62,.20,.77,.031),(3.34,3.57,.185,.69,.03)]
M=[L[-1],(3.07,3.43,.17,.60,.031),(2.86,3.35,.155,.52,.033),(2.59,3.40,.15,.44,.034),(2.30,3.14,.132,.34,.031),(1.95,3.16,.12,.27,.032),(1.60,2.98,.105,.22,.03),(1.35,2.77,.09,.18,.027),(1.11,2.81,.085,.16,.026),(.78,2.54,.07,.13,.026),(.43,2.48,.063,.11,.025),(.06,2.20,.058,.09,.024),(-.39,2.06,.049,.07,.022),(-.82,1.83,.037,.056,.022),(-1.31,1.49,.024,.03,.018),(-1.83,1.15,.019,.015,.014),(-2.77,.37,.008,0,.008),(-3.00,.12,0,0,0)]

def point(profile,i,a,role):
 q=profile[i];x,r=q[:2]
 if role=='body':petal=.011*(1-min(abs(x)/3.5,1));rough=q[2];rim=0
 else:petal,rim,rough=q[2:]
 rr=radial(x,r,a,petal,rough);return [x+rim*cos(3*a+.24),rr*cos(a),rr*sin(a)]
def shell(role,name,profile,side,material,inner=False):
 pos=[point(profile,i,j/side*2*pi,role) for i in range(len(profile)) for j in range(side)];faces=[];uvs=[];mi=[];span=profile[-1][0]-profile[0][0];flip=(span<0)^inner
 for i in range(len(profile)-1):
  for j in range(side):
   a=i*side+j;b=a+side;an=i*side+(j+1)%side;bn=an+side;v0=i/(len(profile)-1);v1=(i+1)/(len(profile)-1);c=[(j/side,v0),((j+1)/side,v0),((j+1)/side,v1),(j/side,v1)];f=[a,an,bn,b]
   if flip:f=f[::-1];c=c[::-1]
   faces.append(f);uvs.append(c);mi.append(material(i) if callable(material) else material)
 mesh(role,name,pos,faces,uvs,mi);return np.array(pos).reshape(len(profile),side,3)
def seal(role,name,ring,front,mat):
 center=ring.mean(0);p=[list(center)]+ring.tolist();faces=[];uvs=[];side=len(ring)
 for j in range(side):
  f=[0,j+1,(j+1)%side+1];uv=[(.5,.5),(.5+.47*cos(j*2*pi/side),.5+.47*sin(j*2*pi/side)),(.5+.47*cos((j+1)*2*pi/side),.5+.47*sin((j+1)*2*pi/side))]
  if not front:f=f[::-1];uv=uv[::-1]
  faces.append(f);uvs.append(uv)
 mesh(role,name,p,faces,uvs,mat,False)
bodyrings=shell('body','outer: corrugated pressure hide',B,40,lambda i:2 if i<6 or i>26 else 0);seal('body','cap: recessed aft membrane',bodyrings[0],False,2);seal('body','cap: recessed fore membrane',bodyrings[-1],True,2)
headrings=shell('head','outer: folded armored head',H,48,lambda i:2 if i<6 else (6 if H[i][0]>=-.7 else 0));seal('head','cap: recessed aft membrane',headrings[0],False,2)
liprings=shell('head','lip: scalloped fibrous labial fold',L,48,4,True);mawrings=shell('head','throat: muscular secondary folds',M,48,3,True);seal('head','throat: deep dark sealed gullet',mawrings[-1],True,3)
# Staggered pressure plates, physically rooted into underlying continuous shell.
# Not just repeating tubes. Each patch irregular and wrapped on its own native section.
B0=np.array(B);H0=np.array(H)
def base_at(role,x,a):
 if role=='body':r,rough=[np.interp(x,B0[:,0],B0[:,i]) for i in (1,2)];petal=.011*(1-min(abs(x)/3.5,1));return radial(x,r,a,petal,rough)
 r,petal,rim,rough=[np.interp(x,H0[:,0],H0[:,i]) for i in range(1,5)];return radial(x,r,a,petal,rough)
def scute(role,x0,ax,span,width,amp,phase):
 # Embedded perimeter, elevated asymmetric ridge, long organic trailing point.
 nx,na=(4,5) if role=='body' else (3,4);pos=[];faces=[];uv=[]
 for i in range(nx+1):
  t=i/nx
  for j in range(na+1):
   v=j/na;s=2*v-1; x=x0+span*(t-.5)+.14*span*s*s*(1-t); a=ax+width*s*(.68+.32*sin(pi*t))+.08*t*sin(phase)
   rise=amp*(sin(pi*t)**.55)*(max(0,1-s*s)**.48)*(.65+.35*sin(phase+t*3.1)**2)
   rr=base_at(role,x,a)+rise-.10*(1 if i in (0,nx) or j in (0,na) else .12)
   if role=='head':
    # Actual hood ring x deformation follows same three-lobed surface.
    rim=np.interp(x,H0[:,0],H0[:,3]);x=x+rim*cos(3*a+.24);rr=min(rr,6.065)
   pos.append([x,rr*cos(a),rr*sin(a)])
 for i in range(nx):
  for j in range(na):
   a=i*(na+1)+j;b=a+na+1;faces.append([a,a+1,b+1,b]);uv.append([(j/na,i/nx),((j+1)/na,i/nx),((j+1)/na,(i+1)/nx),(j/na,(i+1)/nx)])
 mesh(role,'scute: embedded irregular pressure plate',pos,faces,uv,1)
for i,xx in enumerate([-1.94,-.67,.61,1.77]):
 for j in range(10):
  a=2*pi*(j+.47*(i%2))/10;phase=i*13.1+j*2.318;scute('body',xx+.13*sin(phase),a+.055*sin(phase*1.7),1.22+.11*cos(phase),.26+.025*sin(phase),.26+.055*cos(phase*1.3),phase)
for i,xx in enumerate([-.40,1.66]):
 for j in range(9):
  a=2*pi*(j+.37*(i%2))/9;phase=i*17+j*2.718;scute('head',xx+.12*sin(phase),a+.06*cos(phase),1.58,.285,.31+.045*sin(phase),phase)
# Curved enamel teeth: irregular root offsets, backward hook, tapered tips.
def fang(x,r,a,length,base,seed,steps=4,sides=6):
 radialv=np.array([0,cos(a),sin(a)]);tangent=np.array([0,-sin(a),cos(a)]);P=[];faces=[];uv=[]
 for i in range(steps+1):
  t=i/steps;cx=x+length*(1.35*t-1.05*t*t);rr=r-length*(.12*t+.86*t*t);center=np.array([cx,0,0])+rr*radialv+.055*length*sin(t*pi)*sin(seed)*tangent;d=np.array([1.35-2.10*t,0,0])-(.12+1.72*t)*radialv;d/=np.linalg.norm(d);cross=np.cross(tangent,d);radius=base*(1-t)**.79+.009
  for j in range(sides):
   b=2*pi*j/sides;P.append(center+radius*(cos(b)*cross+sin(b)*tangent))
 for i in range(steps):
  for j in range(sides):
   a0=i*sides+j;b=(i+1)*sides+j;an=i*sides+(j+1)%sides;bn=(i+1)*sides+(j+1)%sides;f=[a0,an,bn,b];u=[(j/sides,i/steps),((j+1)/sides,i/steps),((j+1)/sides,(i+1)/steps),(j/sides,(i+1)/steps)]
   normal=np.cross(P[f[1]]-P[f[0]],P[f[2]]-P[f[0]]);reg=np.mean(np.array(P[i*sides:(i+1)*sides]),axis=0)
   if np.dot(normal,(P[f[0]]+P[f[1]])/2-reg)<0:f=f[::-1];u=u[::-1]
   faces.append(f);uv.append(u)
 mesh('head','tooth: curved hooked enamel',P,faces,uv,5)
for layer,n in enumerate([25,18,11]):
 for j in range(n):
  a=2*pi*(j+.33*layer+.065*sin(j*2.1))/n;petal=cos(3*a+.24);r=[3.63,2.87,2.20][layer]*(1+[.185,.09,.058][layer]*petal);x=[3.34,1.35,.06][layer]+[.69,.18,.09][layer]*petal;length=[1.24,.82,.53][layer]*(1+.26*sin(j*2.391+layer));base=[.19,.135,.103][layer]*(1+.19*cos(j*2.713));fang(x-.055,r+.02,a,length,base,j+layer*25,4 if layer==0 else 3,6 if layer==0 else 5)
# Export Blender evaluated loop triangles, normals and UVs; native export uses these exact values.
bpy.context.view_layer.update();report=[]
for role,col in cols.items():
 pos=[];nor=[];uv=[];mi=[];classid=[];names=[]
 for ob in col.objects:
  me=ob.data;me.calc_loop_triangles();names.append(ob.name);idx=len(names)-1
  for t in me.loop_triangles:
   p=[tuple(me.vertices[v].co) for v in t.vertices];n=[tuple(me.corner_normals[l].vector.normalized()) for l in t.loops];u=[tuple(me.uv_layers.active.data[l].uv) for l in t.loops];cross=np.cross(np.array(p[1])-p[0],np.array(p[2])-p[0]);ll=np.linalg.norm(cross)
   if ll<1e-9:continue
   # Blender corner normals on deeply folded smooth surface can disagree at
   # sharp junctions; use actual face normal at isolated negative vertices.
   val=np.dot(cross/ll,np.mean(n,axis=0))
   if val<=.04:n=[tuple(cross/ll)]*3
   pos.append(p);nor.append(n);uv.append(u);mi.append(me.polygons[t.polygon_index].material_index);classid.append(idx)
 P=np.array(pos,np.float32);N=np.array(nor,np.float32);U=np.array(uv,np.float32);I=np.array(mi,np.int32)
 np.savez_compressed(D/('arrakis_worm_'+role+'.npz'),positions=P,normals=N,uv=U,materials=I,object_id=np.array(classid,np.int32));np.savez_compressed(D/(role+'-sections.npz'),outer=headrings if role=='head' else bodyrings)
 report.append(dict(id='arrakis_worm_'+role,triangles=len(P),objects=len(names),names=names,bounds=[P.min((0,1)).tolist(),P.max((0,1)).tolist()],maxRadial=float(np.linalg.norm(P[:,:,1:],axis=2).max())))
print(json.dumps(report,indent=2));(D/'scene.json').write_text(json.dumps(report,indent=2)+'\n');bpy.ops.wm.save_as_mainfile(filepath=str(D/'arrakis-worm-r30.blend'),compress=True)
