import {storyBindingLegend} from './story-bindings.mjs';

// Presentation only: do not infer a new save or alter the selected story route.
export function shiftLaunchCopy({debug=false,art=false,saveStatus='empty',bindings=null}={}){
 const ready=saveStatus==='ready',invalid=saveStatus==='invalid';
 return Object.freeze({
  title:debug?'УЛЕЙ · Смена VII · '+(art?'ART PASS':'GREYBOX'):'УЛЕЙ · Смена VII',
  header:debug?(art?'R3 · СМЕНА VII · ART PASS':'R1 · СМЕНА VII · GREYBOX'):'СЕКТОР VII · РАСПРЕДЕЛЕНИЕ',
  eyebrow:debug?'ВНУТРЕННЯЯ ПРОВЕРКА КАРТЫ':'НИЖНИЙ УЛЕЙ · СЕКТОР VII',
  heading:'Смена VII',
  description:'Получите временный наряд, соберите сведения и решите судьбу записи Иво. Ваши решения сохраняются.',
  cta:ready?'Продолжить смену VII':'Начать смену VII',
  status:invalid?'Сохранение не читается. Данные не будут перезаписаны.':ready?'Последнее сохранение готово':'Смена готова к началу',
  legend:storyBindingLegend(bindings)+' · мышь — обзор · Esc — пауза',
  canvasLabel:'Игровая область: Улей, сектор VII'
 });
}
export function shiftDiagnostics({story=false,debug=false,probe=false,perf=false}={}){
 return Object.freeze({visible:!story||debug,probe:probe&&(!story||debug),perf:perf&&(!story||debug),labKeys:!story||debug});
}
