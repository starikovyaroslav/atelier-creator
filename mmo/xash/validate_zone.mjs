// Build entry point: reject a bad layout before CSG or WASM asset export.
import {readFile} from 'node:fs/promises';
import {validateZone} from './view/zone-contract.mjs';
const path=process.argv[2];if(!path)throw Error('Pass a layout file');
const l=validateZone(JSON.parse(await readFile(path,'utf8')));
console.log('Zone contract valid:',l.worldId,l.zoneId,l.decks.length,'decks',l.interactions.length,'interactions',l.actors.length,'actors');
