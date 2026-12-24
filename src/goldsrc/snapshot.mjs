// Copy the live, already-deformed visible character only. Keep the editor's
// morphs, attachment fitting, wardrobe masks, and material state authoritative.
import * as THREE from 'three';
import jointRefs from './makehuman-joint-refs.json' with {type:'json'};

export const TEXTURE_SIZE = 256;
export const HIVE_UNITS_PER_METER = 36;
const clamp = (n, min, max) => Math.max(min, Math.min(max, n));
const srgb = x => x <= .0031308 ? 12.92*x : 1.055*Math.pow(x,1/2.4)-.055;
const linear = x => x <= .04045 ? x/12.92 : Math.pow((x+.055)/1.055,2.4);
function rasterizeSkinMask(uv, indices, weights, size) {
  const result = new Float32Array(size*size);
  for (let t=0;t<indices.length;t+=3) {
    const [a,b,c]=[indices[t],indices[t+1],indices[t+2]];
    const x0=uv[a*2]*size,y0=(1-uv[a*2+1])*size,x1=uv[b*2]*size,y1=(1-uv[b*2+1])*size,x2=uv[c*2]*size,y2=(1-uv[c*2+1])*size;
    const det=(y1-y2)*(x0-x2)+(x2-x1)*(y0-y2);
    if (Math.abs(det)<1e-8) continue;
    for(let y=clamp(Math.floor(Math.min(y0,y1,y2)),0,size-1);y<=clamp(Math.ceil(Math.max(y0,y1,y2)),0,size-1);y++) {
      for(let x=clamp(Math.floor(Math.min(x0,x1,x2)),0,size-1);x<=clamp(Math.ceil(Math.max(x0,x1,x2)),0,size-1);x++) {
        const u=((y1-y2)*(x+.5-x2)+(x2-x1)*(y+.5-y2))/det;
        const v=((y2-y0)*(x+.5-x2)+(x0-x2)*(y+.5-y2))/det;
        const w=1-u-v;
        if(Math.min(u,v,w)>=-.001)result[y*size+x]=clamp(u*weights[a]+v*weights[b]+w*weights[c],0,1);
      }
    }
  }
  return result;
}
function imagePixels(image,size) {
  const canvas=document.createElement('canvas');canvas.width=canvas.height=size;
  const ctx=canvas.getContext('2d',{willReadFrequently:true});
  ctx.fillStyle='#fff';
  if(image?.data&&image.width&&image.height){
    // Original Hive costume micro-materials are THREE.DataTexture, not DOM images.
    const source=document.createElement('canvas');source.width=image.width;source.height=image.height;
    const sourceCtx=source.getContext('2d');const data=new Uint8ClampedArray(image.width*image.height*4);
    if(image.data.length!==data.length)throw new Error('Unsupported costume texture layout');
    data.set(image.data);sourceCtx.putImageData(new ImageData(data,image.width,image.height),0,0);
    ctx.drawImage(source,0,0,size,size);
  }else if(image)ctx.drawImage(image,0,0,size,size);else ctx.fillRect(0,0,size,size);
  return ctx.getImageData(0,0,size,size).data;
}
function textureFor(scene,object,material,materialIndex,uv,indices,size) {
  const pixels=imagePixels(material.map?.image,size);
  const body=object===scene.body, eye=object===scene.eyes;
  const suit=body&&materialIndex!==0, state=scene.currentState;
  const skinWeights=suit?rasterizeSkinMask(uv,indices,object.geometry.attributes.bodySkinMask.array,size):null;
  const skinTint=scene.skinTint.value, clothTint=suit?scene.suitTints[materialIndex===1?'top':'bottom'].value:null;
  const furWeights=body&&state.head==='felinid'&&object.geometry.attributes.felineEarMask?rasterizeSkinMask(uv,indices,object.geometry.attributes.felineEarMask.array,size):null;
  const tattoo=body&&state.tattoo!=='none'?imagePixels(scene.tattooCanvas,size):null;
  const ink=scene.tattooUniforms.tattooInk.value, strength=scene.tattooUniforms.tattooStrength.value;
  const rgba=new Uint8Array(pixels.length);
  const vertex=material.vertexColors&&object.geometry.attributes.color;
  const vertexTint=[1,1,1];
  if(vertex){vertexTint.fill(0);let count=0;for(const id of new Set(indices)){vertexTint[0]+=vertex.getX(id);vertexTint[1]+=vertex.getY(id);vertexTint[2]+=vertex.getZ(id);count++;}vertexTint.forEach((v,k)=>vertexTint[k]=v/Math.max(1,count));}
  for (let i=0;i<size*size;i++) {
    const j=i*4, blend=skinWeights?.[i]??1;
    let colors=[linear(pixels[j]/255),linear(pixels[j+1]/255),linear(pixels[j+2]/255)];
    let tint=material.color??new THREE.Color(1,1,1);
    if(suit)tint=clothTint.clone().lerp(skinTint,blend);
    if(eye) {
      const lum=.299*colors[0]+.587*colors[1]+.114*colors[2];
      const f=clamp((lum-.22)/(.65-.22),0,1), mask=1-f*f*(3-2*f), iris=scene.eyeTint.value;
      colors=colors.map((c,k)=>c*(1-mask)+lum*[iris.r,iris.g,iris.b][k]*2.5*mask);
      tint=new THREE.Color(1,1,1);
    }
    const tattooBlend=tattoo?(tattoo[j+3]/255)*strength*blend:0;
    for(let k=0;k<3;k++){
      let value=colors[k]*[tint.r,tint.g,tint.b][k]*vertexTint[k]*(1-tattooBlend)+[ink.r,ink.g,ink.b][k]*tattooBlend;
      if(furWeights){const f=clamp((furWeights[i]-.06)/(.82-.06),0,1);const mask=f*f*(3-2*f)*.82;const fur=scene.earFurUniforms.furTint.value;value=value*(1-mask)+[fur.r,fur.g,fur.b][k]*.96*mask;}
      rgba[j+k]=Math.round(clamp(srgb(value),0,1)*255);
    }
    rgba[j+3]=material.alphaTest>0&&pixels[j+3]<material.alphaTest*255?0:255;
  }
  return {width:size,height:size,rgba,masked:material.alphaTest>0,fullbright:material.emissiveIntensity>1&&material.emissive?.getHex()!==0};
}
export function captureGoldSrcSnapshot(scene,{textureSize=TEXTURE_SIZE}={}) {
  if(!scene.currentState||!scene.character)throw new Error('Редактор ещё не готов');
  if(!Number.isInteger(textureSize)||textureSize<32||textureSize>512||(textureSize&(textureSize-1)))throw new Error('Некорректный размер текстуры');
  if(scene.pendingState)scene.apply(scene.pendingState);
  scene.character.updateWorldMatrix(true,true);
  const localRoot=new THREE.Matrix4();if(scene.character.parent)localRoot.copy(scene.character.parent.matrixWorld).invert();
  const meshes=[], textures=[], texIds=new Map();
  // The MakeHuman joint marker vertices are part of the original 19k
  // anatomy topology and remain available after body/wardrobe morphs.
  // Never derive the skeleton from helmet/coat/pauldron bounding boxes.
  let anatomy=null;
  if(scene.source&&scene.body&&scene.data?.source===jointRefs.sourceRevision){
    const matrix=localRoot.clone().multiply(scene.body.matrixWorld),joints={},tmp=new THREE.Vector3();
    for(const [name,ids] of Object.entries(jointRefs.joints)){
      let x=0,y=0,z=0;
      for(const id of ids){x+=scene.source[id*3];y+=scene.source[id*3+1];z+=scene.source[id*3+2];}
      tmp.set(x/ids.length*scene.scale,(y/ids.length-scene.floor)*scene.scale+.065,z/ids.length*scene.scale).applyMatrix4(matrix);
      joints[name]=[-tmp.x*HIVE_UNITS_PER_METER,tmp.z*HIVE_UNITS_PER_METER,(tmp.y-(scene.worldAvatar?0:.065))*HIVE_UNITS_PER_METER];
    }
    if(Object.values(joints).every(a=>a.every(Number.isFinite)))anatomy={joints,height:scene.height*HIVE_UNITS_PER_METER};
  }
  scene.character.traverseVisible(object=>{
    if(!object.isMesh||!object.geometry.attributes.position)return;
    const g=object.geometry, sourcePos=g.attributes.position,sourceNorm=g.attributes.normal,sourceUv=g.attributes.uv;
    const position=new Float32Array(sourcePos.count*3),normal=new Float32Array(sourcePos.count*3),uv=new Float32Array(sourcePos.count*2);
    const tmp=new THREE.Vector3(),matrix=localRoot.clone().multiply(object.matrixWorld),matN=new THREE.Matrix3().getNormalMatrix(matrix);
    for(let i=0;i<sourcePos.count;i++) {
      tmp.fromBufferAttribute(sourcePos,i).applyMatrix4(matrix);
      // Meters -> GoldSrc units; source forward +Z becomes +Y, matching the laboratory model orientation.
      position.set([-tmp.x*HIVE_UNITS_PER_METER,tmp.z*HIVE_UNITS_PER_METER,(tmp.y-(scene.worldAvatar?0:.065))*HIVE_UNITS_PER_METER],i*3);
      if(sourceNorm)tmp.fromBufferAttribute(sourceNorm,i).applyMatrix3(matN).normalize();else tmp.set(0,1,0);
      normal.set([-tmp.x,tmp.z,tmp.y],i*3);
      if(sourceUv)uv.set([sourceUv.getX(i),sourceUv.getY(i)],i*2);
    }
    const allIndices=g.index?.array??Uint32Array.from({length:sourcePos.count},(_,i)=>i);
    const groups=g.groups.length?g.groups:[{start:0,count:allIndices.length,materialIndex:0}];
    const hair=Object.entries(scene.hairs??{}).find(([,entry])=>entry.object===object)?.[0];
    let ancestor=object;while(ancestor&&ancestor!==scene.robot&&ancestor!==scene.character)ancestor=ancestor.parent;
    const role=object===scene.tailMesh?'felinid-tail':object===scene.eyes?'eyes':hair?'hair-'+hair:ancestor===scene.robot?'robot-head':object.name||'mesh';
    for(const group of groups) {
      const material=Array.isArray(object.material)?object.material[group.materialIndex]:object.material;
      if(!material||!material.visible||group.count<3)continue;
      const indices=Uint32Array.from(allIndices.subarray(group.start,group.start+group.count));
      const key=material.vertexColors?object.uuid+":"+material.uuid:material;
      let texture=texIds.get(key);
      if(texture===undefined){
        texture=textures.length;texIds.set(key,texture);
        textures.push({name:'atelier_'+texture,...textureFor(scene,object,material,group.materialIndex,uv,indices,textureSize)});
      }
      meshes.push({name:role,position,normal,uv,indices,texture});
    }
  });
  if(!meshes.length)throw new Error('У персонажа нет видимой геометрии');
  return {version:1,state:{...scene.currentState},meshes,textures,...(anatomy?{anatomy}:{})};
}
