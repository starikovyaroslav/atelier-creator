// Original Blender R33 machine cathedral; this module mounts only exact reviewed native assets.
const voxR33Expected = {"version":1,"world":"hive","zone":"vox","models":[{"id":"vox_r33_stack_l","file":"vox_r33_stack_l.mdl","sha256":"f22742499ee1d3313471cb42d4935bc711f7a49c12d2e4ff677675e532b81d63","bytes":1044312,"triangles":6452,"parts":10,"boundsMeters":[[-3.2055816650390625,-1.7500001192092896,-1.040000081062317],[-0.09441828727722168,1.7500001192092896,11.5600004196167]]},{"id":"vox_r33_stack_r","file":"vox_r33_stack_r.mdl","sha256":"7b3aecdecc784b815af243cd92a53a864e77284e4291fa3716af706bb3612cfe","bytes":1044312,"triangles":6452,"parts":10,"boundsMeters":[[0.09441828727722168,-1.7500001192092896,-1.040000081062317],[3.2055816650390625,1.7500001192092896,11.5600004196167]]},{"id":"vox_r33_arch","file":"vox_r33_arch.mdl","sha256":"14fbac8a025cf75eecd6ff3bf43ca0850e57a4d003759247026d8f61c5c5cc46","bytes":512980,"triangles":2992,"parts":5,"boundsMeters":[[-6.090000152587891,-0.9200000166893005,8.19286060333252],[6.090000152587891,0.9200000166893005,13.069999694824219]]},{"id":"vox_r33_wall","file":"vox_r33_wall.mdl","sha256":"16662f4d500a0ab3ece0a106882711b1caf6c1b3b186d9219d1e57780d4d68fc","bytes":616240,"triangles":2624,"parts":5,"boundsMeters":[[-0.021399997174739838,-2.359999895095825,0.7750000357627869],[0.36500000953674316,2.359999895095825,11.800000190734863]]},{"id":"vox_r33_wall_upper","file":"vox_r33_wall_upper.mdl","sha256":"c9fcf6ab6fa8aeccd05ff68d2f20f34c3c0825538273725513ba82f892352d90","bytes":616240,"triangles":2624,"parts":5,"boundsMeters":[[-4.021399974822998,-2.359999895095825,-3.424999713897705],[-3.634999990463257,2.359999895095825,7.600000381469727]]},{"id":"vox_r33_relay","file":"vox_r33_relay.mdl","sha256":"9b43edccbbbd711ee587d99458bbe19a347e272b1720fe381d0cc9bdb3fc3264","bytes":495956,"triangles":2024,"parts":4,"boundsMeters":[[-1.3799999952316284,3.7200000286102295,-1.0749998092651367],[1.3799999952316284,4.820000171661377,8.859999656677246]]},{"id":"vox_r33_rear","file":"vox_r33_rear.mdl","sha256":"838b535c47316b11dbd5142893fd19f26c3fb2cd1a41ad68021a4d353b670243","bytes":498396,"triangles":2840,"parts":5,"boundsMeters":[[-11.194999694824219,5.757499694824219,2.6499996185302734],[11.194999694824219,6.860000133514404,8.869999885559082]]}],"placements":[{"slot":16,"id":"vox_r33_stack_l","position":[-4.35,1.2,12],"yaw":0},{"slot":17,"id":"vox_r33_stack_r","position":[4.35,1.2,12],"yaw":0},{"slot":18,"id":"vox_r33_arch","position":[0,0,12],"yaw":0},{"slot":19,"id":"vox_r33_stack_l","position":[-4.35,1.2,4],"yaw":0},{"slot":20,"id":"vox_r33_stack_r","position":[4.35,1.2,4],"yaw":0},{"slot":21,"id":"vox_r33_arch","position":[0,0,4],"yaw":0},{"slot":22,"id":"vox_r33_stack_l","position":[-4.35,1.2,-4],"yaw":0},{"slot":23,"id":"vox_r33_stack_r","position":[4.35,1.2,-4],"yaw":0},{"slot":24,"id":"vox_r33_arch","position":[0,0,-4],"yaw":0},{"slot":25,"id":"vox_r33_wall","position":[-20,0,14],"yaw":0},{"slot":26,"id":"vox_r33_wall","position":[20,0,14],"yaw":180},{"slot":27,"id":"vox_r33_wall","position":[-20,0,3],"yaw":0},{"slot":28,"id":"vox_r33_wall","position":[20,0,3],"yaw":180},{"slot":29,"id":"vox_r33_wall","position":[-20,0,-8],"yaw":0},{"slot":30,"id":"vox_r33_wall","position":[20,0,-8],"yaw":180},{"slot":31,"id":"vox_r33_relay","position":[0,4.2,-17.2],"yaw":0},{"slot":32,"id":"vox_r33_wall_upper","position":[-7,4.2,-20],"yaw":-90},{"slot":33,"id":"vox_r33_wall_upper","position":[7,4.2,-20],"yaw":-90},{"slot":34,"id":"vox_r33_rear","position":[0,4.2,-17.2],"yaw":0}]};
const voxR33Url = '/xash/worlds/hive/vox/r33-machine/';
export async function loadVoxR33Kit(fs, fetcher = fetch) {
  const manifestResponse = await fetcher(voxR33Url + 'manifest.json');
  if (!manifestResponse.ok) throw Error('Vox machine kit missing');
  const manifest = await manifestResponse.json();
  if (JSON.stringify(manifest) !== JSON.stringify(voxR33Expected)) throw Error('Vox machine kit manifest mismatch');
  const verified = [];
  for (const model of voxR33Expected.models) {
    const response = await fetcher(voxR33Url + model.file);
    if (!response.ok) throw Error('Vox machine model missing');
    const bytes = new Uint8Array(await response.arrayBuffer());
    const d = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
    const sha = Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', bytes)), n => n.toString(16).padStart(2,'0')).join('');
    if (bytes.length !== model.bytes || bytes.length < 244 || bytes.length > 2097152 ||
        String.fromCharCode(...bytes.slice(0,4)) !== 'IDST' || d.getInt32(4,true) !== 10 || d.getInt32(72,true) !== bytes.length ||
        d.getInt32(204,true) !== model.parts || sha !== model.sha256) throw Error('Vox machine model integrity mismatch');
    for (let j = 0; j < 3; j++) {
      if (Math.abs(d.getFloat32(88+j*4,true)/36-model.boundsMeters[0][j]) > 0.00001 ||
          Math.abs(d.getFloat32(100+j*4,true)/36-model.boundsMeters[1][j]) > 0.00001) throw Error('Vox machine model bounds mismatch');
    }
    verified.push({model,bytes});
  }
  const dir = '/rodir/valve/models/hive';
  fs.mkdirTree(dir);
  for (const entry of verified) fs.writeFile(dir + '/' + entry.model.file,entry.bytes);
  return voxR33Expected.placements;
}
export function activateVoxR33Kit(engine, placements) {
  if (JSON.stringify(placements) !== JSON.stringify(voxR33Expected.placements)) throw Error('Vox machine placement mismatch');
  for (const entry of placements) {
    const [x,y,z] = entry.position;
    engine.em.command('hive_static ' + [entry.slot,entry.id,(x*36).toFixed(3),(-z*36).toFixed(3),(y*36).toFixed(3),entry.yaw,0].join(' '));
  }
  document.body.dataset.voxR33KitCount = String(placements.length);
}
export function syncVoxR33Light(engine, state) {
  if (state.chapter !== 'vox') return;
  const repaired = state.used['repair-vox'] === true;
  // Slots 0–2 unchanged. 3 = repair bay; 4 = relay. Slots 5–7 are
  // new source-local practicals at stack panels / upper gallery receiver.
  const lights = [
    [3,-12,3,-6,...(repaired?[105,194,163,240]:[240,151,83,240])],
    [4,0,5.4,-18,...(repaired?[99,238,213,290]:[99,143,156,190])],
    [5,-4.68,2.65,4,126,180,185,158],
    [6,4.68,2.65,4,219,154,86,158],
    [7,8,7.04,-23.40,...(repaired?[110,231,201,200]:[93,139,145,128])]
  ];
  for (const [slot,x,y,z,r,g,b,rad] of lights) {
    engine.em.command('hive_chapter_light ' + [slot,(x*36).toFixed(2),(-z*36).toFixed(2),(y*36).toFixed(2),r,g,b,rad].join(' '));
  }
  document.body.dataset.voxR33Lighting = repaired ? 'repaired' : 'fault';
  document.body.dataset.chapterLightCount = '8';
}
