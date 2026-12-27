// Only the immutable outcome projected by the campaign reducer selects a pair.
export async function prepareDistrict36(fs,state,fetcher=fetch) {
  const verdict=state?.decisions?.verdict;
  if(!['order','compromise','residents'].includes(verdict))throw Error('Нет подтверждённого решения совета');
  const root='/xash/worlds/hive/epilogue/district/',dir='/rodir/valve/models/hive/';
  const digest=async bytes=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),v=>v.toString(16).padStart(2,'0')).join('');
  async function read(path){
    const res=await fetcher(root+path);
    if(!res.ok)throw Error('Не удалось открыть ресурс жилого квартала');
    return new Uint8Array(await res.arrayBuffer());
  }
  const bytes=await read('manifest.json');
  if(await digest(bytes)!=='dde629eee6a54c661ce5b15850d89782547351ccccf48e542d4aed5c26011ab6')throw Error('Неверный комплект жилого квартала');
  const m=JSON.parse(new TextDecoder().decode(bytes));
  if(m.version!==1||m.bspSha256!=='e12ec03569d11525c42d7ecb7703dae2d9822810cb68b37170c67a0c82e74294'||m.models?.length!==20)throw Error('Не совпадает карта жилого квартала');
  const chosen=m.models.filter(e=>e.verdict===null||e.verdict===verdict);
  if(chosen.length!==16)throw Error('Нет всех секций квартала');
  const verified=await Promise.all(chosen.map(async(e,i)=>{
    if(e.slot!==16+i||!/^r36_[a-z0-9]+$/.test(e.id)||e.file!==e.id+'.mdl'||e.bytes>=2097152)throw Error('Неверная привязка квартала');
    const raw=await read(e.file),d=new DataView(raw.buffer);
    if(raw.length!==e.bytes||await digest(raw)!==e.sha256||d.getInt32(0,true)!==0x54534449||d.getInt32(4,true)!==10||d.getInt32(72,true)!==e.bytes||d.getInt32(204,true)!==e.parts)throw Error('Повреждена секция квартала');
    return {e,raw};
  }));
  for(const {e,raw} of verified)fs.writeFile(dir+e.file,raw);
  const actors=chosen.map(e=>'hive_actor '+[e.slot,e.id,...e.anchorNative.map(x=>x.toFixed(3)),0,0].join(' '));
  const amber=[239,146,78],blue=[77,165,179],green=[104,186,149];
  const colors={order:[amber,amber],compromise:[amber,blue],residents:[green,blue]}[verdict];
  const lamps=[[-8,3.05,-8.5,...colors[0],214],[8,3.05,-8.5,...colors[1],214],
    [-10,4.2,-21.6,96,139,174,185],[10,4.2,-21.6,96,139,174,185]];
  return {
    draw(command){for(const c of actors)command(c);},
    light(command){lamps.forEach(([x,y,z,...rgb],i)=>command('hive_chapter_light '+[i+4,x*36,-z*36,(y*36).toFixed(2),...rgb].join(' ')));}
  };
}
