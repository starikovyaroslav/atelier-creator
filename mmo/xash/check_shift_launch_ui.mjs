import {test} from 'node:test';
import assert from 'node:assert/strict';
import {shiftLaunchCopy,shiftDiagnostics} from './view/shift-launch-ui.mjs';

test('normal story copy is in-world, exact CTA and real bindings, no dev text',()=>{
 const copy=shiftLaunchCopy({art:true});assert.equal(copy.title,'УЛЕЙ · Смена VII');assert.equal(copy.header,'СЕКТОР VII · РАСПРЕДЕЛЕНИЕ');assert.equal(copy.cta,'Начать смену VII');assert.match(copy.legend,/WASD · движение/);assert.match(copy.legend,/V · камера/);assert.match(copy.legend,/мышь — обзор · Esc — пауза/);assert.doesNotMatch(Object.values(copy).join(' '),/ART PASS|GREYBOX|проверка карты|BSP|runtime|тестовая дверь/i);
 assert.equal(shiftLaunchCopy({saveStatus:'ready'}).cta,'Продолжить смену VII');assert.match(shiftLaunchCopy({saveStatus:'invalid'}).status,/не будут перезаписаны/);assert.match(shiftLaunchCopy({bindings:{camera:'KeyB'}}).legend,/B · камера/);
});
test('diagnostics only explicit debug in normal story, labs keep their controls',()=>{
 assert.deepEqual(shiftDiagnostics({story:true,probe:true,perf:true}),{visible:false,probe:false,perf:false,labKeys:false});assert.deepEqual(shiftDiagnostics({story:true,debug:true,probe:true,perf:true}),{visible:true,probe:true,perf:true,labKeys:true});assert.deepEqual(shiftDiagnostics({story:false,probe:true,perf:true}),{visible:true,probe:true,perf:true,labKeys:true});assert.match(shiftLaunchCopy({debug:true,art:true}).header,/ART PASS/);assert.match(shiftLaunchCopy({debug:true}).title,/GREYBOX/);
});
