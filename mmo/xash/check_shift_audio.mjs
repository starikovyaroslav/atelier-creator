import {test} from 'node:test';import assert from 'node:assert/strict';import {createShiftAudio,validateShiftAudioManifest} from './view/shift-audio.mjs';
const verified={id:'vent-hum',category:'ambience',file:'vent-hum.ogg',bytes:32,sha256:'a'.repeat(64),provenance:'sound-plugin'};
test('empty authored inventory remains silent and never makes network requests',async()=>{
 let calls=0;const mixer=createShiftAudio({volume:.5,muted:false},{fetcher:()=>{calls++;throw Error('unexpected');}});
 assert.equal(mixer.available,false);assert.equal(await mixer.init(),false);assert.equal(await mixer.play('vent-hum'),null);assert.equal(calls,0);
});
test('asset inventory rejects external path, unverifiable origin and duplicate',()=>{
 assert.equal(validateShiftAudioManifest({version:1,assets:[verified]}).length,1);
 for(const assets of [[{...verified,file:'https://example.org/vent.ogg'}],[{...verified,provenance:'unverified'}],[verified,verified],[{...verified,sha256:'wrong'}]])assert.throws(()=>validateShiftAudioManifest({version:1,assets}));
});
