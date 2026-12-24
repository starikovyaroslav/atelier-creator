import {ShiftNpcBrain,SHIFT_ART_NPCS} from '../view/shift-npc-brain.mjs';
const B=globalThis.BABYLON,canvas=document.querySelector('#view'),status=document.querySelector('#status'),params=new URLSearchParams(location.search);
const json=async p=>{const r=await fetch('./assets/'+p);if(!r.ok)throw Error('Missing reference asset '+p);return r.json();};
const ref=await json('reference.json'),world=await json('world.json');
if(ref.source!==world.sha256)throw Error('BSP reference mismatch');
const engine=new B.Engine(canvas,true,{preserveDrawingBuffer:true,stencil:true,disableWebGL2Support:false},false);
engine.setHardwareScalingLevel(1/(Number(params.get('quality'))||1));const scene=new B.Scene(engine);scene.useRightHandedSystem=true;scene.clearColor=new B.Color4(.028,.042,.052,1);scene.ambientColor=new B.Color3(.18,.18,.18);
const V=a=>new B.Vector3(...a),C=a=>new B.Color3(...a),camera=new B.UniversalCamera('same-native-eye',V(ref.camera),scene);camera.setTarget(V([0,ref.camera[1],0]));camera.fov=2*Math.atan(Math.tan(Math.PI/4)*(canvas.clientHeight/canvas.clientWidth));camera.minZ=.06;camera.maxZ=90;camera.speed=.22;camera.ellipsoid=V([.45,.95,.45]);camera.checkCollisions=true;scene.collisionsEnabled=true;camera.attachControl(canvas,true);
const high={on:true},ambient=new B.HemisphericLight('soft industrial ambient',V([0,1,0]),scene);ambient.intensity=.18;ambient.diffuse=C([.60,.72,.76]);ambient.groundColor=C([.12,.09,.05]);
scene.fogMode=B.Scene.FOGMODE_EXP2;scene.fogColor=C([.055,.081,.09]);scene.fogDensity=.018;
const tex=name=>new B.Texture('./assets/'+name,scene,false,false),worldMeshes=[],actorMeshes=[],propsMeshes=[];
function meshFrom(name,g,material,parent=null){const m=new B.Mesh(name,scene);const vd=new B.VertexData();vd.positions=g.position;vd.normals=g.normal;vd.uvs=g.uv;vd.indices=g.indices;vd.applyToMesh(m,true);m.material=material;if(parent)m.parent=parent;return m;}
for(const [name,g] of Object.entries(world.groups)){
 const m=new B.PBRMaterial(name,scene);m.albedoTexture=tex(name+'.png');m.roughness=name.includes('GRATE')?.4:name.includes('STEEL')?.56:.75;m.metallic=/STEEL|IRON|GRATE|BRASS|METAL/.test(name)?.42:.08;m.environmentIntensity=0;m.directIntensity=1.3;m.backFaceCulling=false;
 if(g.normalMap){m.bumpTexture=tex(name+'_normal.png');m.bumpTexture.level=1.25;}
 if(g.luma){m.emissiveTexture=tex(name+'_luma.png');m.emissiveColor=C([1,1,1]);m.emissiveIntensity=.9;}
 const mesh=meshFrom('BSP:'+name,g,m);mesh.checkCollisions=true;mesh.receiveShadows=true;worldMeshes.push(mesh);
}
const lights=[],shadows=[];
for(const [i,l] of world.lights.entries()){
 const power=Math.min(4,Math.max(.08,l.power/310));let light;
 if(l.target){const p=V(l.position);light=new B.SpotLight('native-spot-'+i,p,V(l.target).subtract(p).normalize(),Math.PI*.48,2,scene);}
 else light=new B.PointLight('native-point-'+i,V(l.position),scene);
 light.diffuse=C(l.rgb.map(v=>v/255));light.intensity=power;light.range=l.type==='light_spot'?15:10;lights.push(light);
 // Two primary native-position spotlights get actual dynamic shadows.
 if(l.target&&shadows.length<2){const s=new B.ShadowGenerator(1024,light);s.usePercentageCloserFiltering=true;s.filteringQuality=B.ShadowGenerator.QUALITY_LOW;s.bias=.001;s.normalBias=.035;shadows.push(s);for(const m of worldMeshes)s.addShadowCaster(m);}
}
const post=params.get('post')==='1',glow=post?new B.GlowLayer('fixture bloom',scene,{mainTextureFixedSize:512,blurKernelSize:24}):null;if(glow)glow.intensity=.25;
let ao=null;try{if(post)ao=new B.SSAO2RenderingPipeline('reference AO',scene,{ssaoRatio:.5,combineRatio:1},[camera],true);if(ao){ao.radius=1.15;ao.totalStrength=1.15;ao.samples=8;}}catch{status.textContent='SSAO unavailable; compare without it';}
function studioMaterial(name,t){const m=new B.StandardMaterial(name,scene);m.diffuseTexture=tex(t.file);if(t.masked){m.diffuseTexture.hasAlpha=true;m.useAlphaFromDiffuseTexture=true;}if(t.fullbright){m.emissiveTexture=m.diffuseTexture;m.emissiveColor=C([1,1,1]);}m.specularColor=C([.08,.08,.08]);m.backFaceCulling=false;return m;}
function skin(g,matrices,positions,normals){for(let i=0;i<g.bone.length;i++){const k=i*3,x=g.position[k],y=g.position[k+1],z=g.position[k+2],m=matrices[g.bone[i]],n=matrices[g.normalBone[i]],nx=g.normal[k],ny=g.normal[k+1],nz=g.normal[k+2];positions[k]=m[0]*x+m[1]*y+m[2]*z+m[3];positions[k+1]=m[4]*x+m[5]*y+m[6]*z+m[7];positions[k+2]=m[8]*x+m[9]*y+m[10]*z+m[11];normals[k]=n[0]*nx+n[1]*ny+n[2]*nz;normals[k+1]=n[4]*nx+n[5]*ny+n[6]*nz;normals[k+2]=n[8]*nx+n[9]*ny+n[10]*nz;}}
async function studio(entry,dynamic){const data=await json(entry.file);if(data.sha256!==entry.sha256)throw Error('Studio source mismatch');const root=new B.TransformNode(entry.id||entry.style,scene),materials=data.textures.map((t,i)=>studioMaterial(root.name+i,t)),parts=[];const pose=data.frames['0'].frames[0];
 for(const g of data.groups){const p=new Float32Array(g.position.length),n=new Float32Array(g.normal.length);skin(g,pose,p,n);const mesh=meshFrom(root.name,{...g,position:p,normal:n},materials[g.texture],root);mesh.receiveShadows=true;for(const s of shadows)s.addShadowCaster(mesh);(dynamic?actorMeshes:propsMeshes).push(mesh);parts.push({g,p,n,mesh});}
 if(entry.anchor)root.position=V(entry.anchor);
 return{root,data,parts,last:null,pose(seq,phase){const a=data.frames[String(seq)]||data.frames['0'],i=Math.min(a.frames.length-1,Math.floor(phase*(a.frames.length-1))),key=seq+':'+i;if(this.last===key)return;this.last=key;for(const {g,p,n,mesh} of parts){skin(g,a.frames[i],p,n);mesh.updateVerticesData(B.VertexBuffer.PositionKind,p);mesh.updateVerticesData(B.VertexBuffer.NormalKind,n);}}};
}
const props=await Promise.all(ref.props.map(e=>studio(e,false))),actors=await Promise.all(ref.actors.map(e=>studio(e,true)));
const styleBy={clerk:'shift-clerk',worker:'shift-ivo','queue-witness':'shift-witness',engineer:'shift-rem',guard:'shift-guard','queue-resident':'shift-resident','ration-keeper':'shift-ration'},byStyle=new Map(ref.actors.map((a,i)=>[a.style,actors[i]])),brain=new ShiftNpcBrain(SHIFT_ART_NPCS),phases=new Map(),lastYaw=new Map();
let time=0,actorCount=0;
const shaftMat=new B.StandardMaterial('same sprite light shaft',scene);shaftMat.emissiveTexture=tex('steam.png');shaftMat.opacityTexture=shaftMat.emissiveTexture;shaftMat.emissiveColor=C([.44,.72,.82]);shaftMat.alpha=.3;shaftMat.disableLighting=true;shaftMat.backFaceCulling=false;shaftMat.alphaMode=B.Engine.ALPHA_ADD;
const shafts=[];for(const [top,bottom,w] of [[[0,6.6,11.8],[0,.4,12],1.88],[[0,6.6,20.8],[0,.4,20],1.86],[[0,6.6,3.2],[0,.5,2],1.6],[[14,5.1,-3],[14,.5,-3.9],1.44]]){
 for(const axis of [0,2]){const a=[...top],b=[...top],c=[...bottom],d=[...bottom];a[axis]-=.25;b[axis]+=.25;c[axis]+=w;d[axis]-=w;shafts.push(meshFrom('authored shaft',{position:[...a,...b,...c,...d],normal:[0,1,0,0,1,0,0,1,0,0,1,0],uv:[0,0,1,0,1,1,0,1],indices:[0,1,2,0,2,3]},shaftMat));}
}
const smokeMat=new B.StandardMaterial('original steam',scene);smokeMat.diffuseTexture=tex('steam.png');smokeMat.diffuseTexture.hasAlpha=true;smokeMat.useAlphaFromDiffuseTexture=true;smokeMat.disableLighting=true;smokeMat.backFaceCulling=false;smokeMat.alpha=.4;const puffs=[];for(let i=0;i<18;i++){const m=B.MeshBuilder.CreatePlane('steam'+i,{size:1},scene);m.billboardMode=B.Mesh.BILLBOARDMODE_ALL;m.material=smokeMat;puffs.push(m);}
function fx(on){high.on=on;scene.fogMode=on?B.Scene.FOGMODE_EXP2:B.Scene.FOGMODE_NONE;for(const s of shafts)s.setEnabled(on);for(const m of puffs)m.setEnabled(on);for(const s of shadows)s.getShadowMap().refreshRate=on?1:0;if(ao)ao.totalStrength=on?1.15:0;if(glow)glow.intensity=on?.25:0;}
window.e1SetEffects=fx;window.e1Stats=()=>({actorCount,worldTriangles:ref.triangles,actorTriangles:ref.actors.reduce((s,a)=>s+a.triangles,0),meshes:scene.meshes.length,drawCallsCounter:engine._drawCalls?.current??null,activeMeshes:scene.getActiveMeshes().length,post,renderer:engine.getGlInfo?.().renderer??null,camera:camera.position.asArray(),canvas:[engine.getRenderWidth(),engine.getRenderHeight()],effects:high.on});
window.addEventListener('keydown',e=>{if(e.code==='KeyE'){const ray=camera.getForwardRay(2.8),hit=scene.pickWithRay(ray,m=>actorMeshes.includes(m)||propsMeshes.includes(m));status.textContent=hit?.hit?'Взаимодействие: '+(hit.pickedMesh?.parent?.name||'фигура')+' · ТЕХНИЧЕСКИЙ A/B, без сюжетных наград':'Нет близкого проверенного объекта';}if(e.code==='KeyH')fx(!high.on);});
await scene.whenReadyAsync();
let last=performance.now();engine.runRenderLoop(()=>{const now=performance.now(),dt=Math.min(.20,Math.max(.0,(now-last)/1000));last=now;time+=dt;
 const list=brain.tick(dt);actorCount=list.length;for(const a of list){const m=byStyle.get(styleBy[a.id]);if(!m)continue;m.root.position.set(a.x,a.y,a.z);m.root.rotation.y=a.yaw-1.5*Math.PI;
 let seq=a.sequence;if(['work','inspect','serve'].includes(a.state))seq=11;else if(a.state==='talk')seq=12;else if(a.state==='sit-down')seq=16;else if(a.state==='rest'&&a.id==='queue-resident')seq=14;else if(a.state==='rise')seq=15;else if(seq===0&&Math.abs((lastYaw.get(a.id)??a.yaw)-a.yaw)>.18)seq=13;lastYaw.set(a.id,a.yaw);
 const previous=phases.get(a.id),phase=(previous?.seq===seq?previous.phase:0)+dt*(a.speed>0?a.speed/.78:1),cycle=[15,16].includes(seq)?Math.min(.999,phase):phase%1;phases.set(a.id,{seq,phase});m.pose(seq,cycle);}
 if(high.on)for(let i=0;i<puffs.length;i++){const m=puffs[i],f=(time*.24+i/18)%1,pos=[[16.6,1.15,-3.5],[-16.7,3.65,1],[-16.8,1.25,-19],[5.17,.45,9.75]][i%4];m.position.set(pos[0]-(i%4===3?f*.9:0),pos[1]+f*1.8,pos[2]+Math.sin(i*2.35)*.38);m.scaling.setAll(.75+f*1.8);}
 scene.render();});
window.e1Ready=true;status.textContent='E1 · Babylon.js 8.34.0 · тот же BSP и Studio v7 · H: эффекты · E: близкий объект';
window.addEventListener('resize',()=>engine.resize());
