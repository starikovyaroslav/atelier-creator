// Verified same-origin bytes, versioned private cache keys, bounded retry.
// This verifies explicit assets returned through bytes(), not every internal
// Emscripten dynamic-linker fetch or the authenticity of the hosting origin.
const digest=async data=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)),v=>v.toString(16).padStart(2,'0')).join('');
const validPath=p=>typeof p==='string'&&p.length<=240&&!p.startsWith('/')&&!p.includes('\\')&&!/[?#\u0000-\u001f]/.test(p)&&p.split('/').every(s=>s&&s!=='.'&&s!=='..');
export function assetInventory(data){
 if(!Array.isArray(data?.files)||data.files.length<1||data.files.length>4000)throw Error('Invalid resource inventory');const map=new Map();
 for(const f of data.files){if(!validPath(f.path)||map.has(f.path)||!Number.isSafeInteger(f.bytes)||f.bytes<0||f.bytes>256*1024*1024||!/^[a-f0-9]{64}$/.test(f.sha256))throw Error('Invalid resource record');map.set(f.path,{...f});}return map;
}
export function createAssetGate(data,{origin=location.origin,fetcher=globalThis.fetch}={}){
 const inventory=assetInventory(data),stats={requests:0,retries:0,decodedBytes:0,verifiedUnpacked:0,unpackedBytes:0};
 function lookup(url){const u=new URL(url,origin);if(u.origin!==origin)throw Error('Resource origin not authorized');const path=decodeURIComponent(u.pathname.slice(1));if(!validPath(path))throw Error('Invalid resource path');const record=inventory.get(path);if(!record)throw Error('Resource absent from verified inventory: '+path);return{u,record};}
 function versioned(url){const {u,record}=lookup(url);u.searchParams.set('v',record.sha256.slice(0,16));return u.href;}
 async function bytes(url){const {record}=lookup(url),u=versioned(url);let last;
 for(const cache of ['force-cache','reload']){try{stats.requests++;const r=await fetcher(u,{cache,credentials:'same-origin',signal:typeof AbortSignal.timeout==='function'?AbortSignal.timeout(90000):undefined});if(!r.ok)throw Error('HTTP '+r.status);const b=await r.arrayBuffer();if(b.byteLength!==record.bytes||await digest(b)!==record.sha256)throw Error('Resource integrity mismatch: '+record.path);stats.decodedBytes+=b.byteLength;return new Uint8Array(b);}catch(e){last=e;if(cache==='force-cache')stats.retries++;}}
 throw last;
 }
 async function verify(url,data){const {record}=lookup(url);if(!(data instanceof Uint8Array)||data.byteLength!==record.bytes||await digest(data)!==record.sha256)throw Error('Resource integrity mismatch: '+record.path);stats.verifiedUnpacked++;stats.unpackedBytes+=data.byteLength;return data;}
 return{versioned,bytes,verify,record:url=>({...lookup(url).record}),stats};
}
export async function loadAssetInventory(fetcher=globalThis.fetch){
 for(const path of ['/shift-lab-manifest.json','/hive-build-manifest.json']){const r=await fetcher(path,{cache:'no-cache',credentials:'same-origin'});if(r.status===404)continue;if(!r.ok)throw Error('Resource inventory unavailable: '+r.status);const m=await r.json();assetInventory(m);return m;}throw Error('No verified resource inventory');
}
