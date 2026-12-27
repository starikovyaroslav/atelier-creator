// R35 · no simulation, mutation, clocks or new save keys. Scoped to Arrakis.
export async function prepareWatershed35(fs,body,fetcher=fetch) {
  const root='/xash/worlds/arrakis/basin/watershed/', dir='/rodir/valve/models/hive/';
  const expected=[[3, "ar35_west"], [4, "ar35_east"], [5, "ar35_divide"], [6, "ar35_erg_w"], [7, "ar35_erg_e"], [44, "ar35_weir"], [45, "ar35_breather"], [46, "ar35_tithe"]];
  const lamps=[[3,16.82,10.16,5.87,134,215,210,177],[4,24.42,10.51,6.4,255,165,86,175],[5,16.4,28.51,3.81,127,211,205,125],[6,-16.4,28.51,3.81,127,211,205,125]];
  const digest=async raw=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',raw)),v=>v.toString(16).padStart(2,'0')).join('');
  const read=async path=>{
    const res=await fetcher(root+path);
    if(!res.ok) throw Error('Нет ресурса водосбора');
    return new Uint8Array(await res.arrayBuffer());
  };
  const bytes=await read('manifest.json');
  if(await digest(bytes)!=='6752fcbda393a89220f492d7caa38990fb092187f92e5d0314493485915876e6')throw Error('Неверный комплект водосбора');
  const m=JSON.parse(new TextDecoder().decode(bytes));
  if(m.version!==1||m.bspSha256!=='d9b7b769581ec0e0946cbd37a5c141f5fe61074606277d03d6b36d4625eda33a'||m.models?.length!==expected.length)throw Error('Неверная карта водосбора');
  const verified=await Promise.all(m.models.map(async(e,k)=>{
    const [slot,id]=expected[k];
    if(e.slot!==slot||e.id!==id||e.file!==id+'.mdl'||e.bytes>=2097152||e.triangles>7000)throw Error('Неверная привязка водосбора');
    const raw=await read(e.file),d=new DataView(raw.buffer);
    if(raw.length!==e.bytes||await digest(raw)!==e.sha256||d.getInt32(0,true)!==0x54534449||d.getInt32(4,true)!==10||d.getInt32(72,true)!==e.bytes||d.getInt32(204,true)!==e.parts)throw Error('Повреждён модуль водосбора');
    return {e,raw};
  }));
  fs.mkdirTree(dir.slice(0,-1));
  for(const {e,raw} of verified)fs.writeFile(dir+e.file,raw);
  const commands=m.models.map(e=>'hive_actor '+[e.slot,e.id,...e.anchorNative.map(x=>x.toFixed(3)),0,0].join(' '));
  const names=new Set(m.models.map(e=>e.file)), loaded=new Set();
  let phase='';
  body.dataset.watershed35='pending';
  return {
    draw(command,state){
      for(const line of commands)command(line);
      const next=state.decision||(state.used?.['recover-water']?'recovered':state.sceneSeen?'ready':'approach');
      if(next===phase)return;
      for(const [slot,x,y,z,r,g,b,rad] of lamps){
        const colors=slot===3?({ready:[255,169,79],recovered:[107,239,226],expedition:[227,173,84],community:[102,221,198]}[next]||[r,g,b]):[r,g,b];
        command('hive_chapter_light '+[slot,...[x,y,z].map(v=>(36*v).toFixed(2)),...colors,rad].join(' '));
      }
      body.dataset.watershedPhase=phase=next;
    },
    observe(line){
      const file=/(?:^|\s)HIVE_ACTOR_LOADED models\/hive\/(ar35_[a-z_]+\.mdl)(?:\s|$)/.exec(line)?.[1];
      if(!names.has(file))return;
      loaded.add(file);
      body.dataset.watershedCount=String(loaded.size);
      if(loaded.size===names.size)body.dataset.watershed35='loaded';
    }
  };
}
