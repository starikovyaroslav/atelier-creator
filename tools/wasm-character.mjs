// Export the actual Atelier morph/attachment pipeline to an intermediate mesh.
// The PoC only supports the default human suit and ponytail; no live editing.
import {readFileSync,writeFileSync} from 'node:fs';
import {initialState,deformSource,fitAttachment} from '../src/state.mjs';
const assets = new URL('../src/assets/',import.meta.url);
const read = name => JSON.parse(readFileSync(new URL(name,assets),'utf8'));
const body=read('female.json'), state=initialState();
const source=deformSource(body,state);
function mesh(data,points,texture) {
  return {vertices:data.refs.map(id=>Array.from(points.slice(id*3,id*3+3))),uv:data.uv,indices:data.indices,texture};
}
const hair=read('ponytail01.json');
const hp=fitAttachment(hair.fit,source,new Float32Array(hair.fit.rows.length*3));
const parts=[mesh(body,source,'suit'),mesh(hair,hp,'ponytail01')];
const eyes=body.eyes;
if (eyes?.fit && eyes?.refs) parts.push(mesh(eyes,fitAttachment(eyes.fit,source,new Float32Array(eyes.fit.rows.length*3)),'eyes'));
writeFileSync(new URL('../wasm-lab/source/character.json',import.meta.url),JSON.stringify({height:state.height,parts}));
console.log('Exported Atelier default appearance:',parts.map(p=>[p.texture,p.vertices.length,p.indices.length/3]));
