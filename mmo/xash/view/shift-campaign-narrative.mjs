// R34 authored bridge text, source-specific and non-mutating. Existing later
// chapter actions, challenges, geometry and final variants are unchanged.
const shiftOutcome={legal:'Личный наряд подтверждён; Иво не получил общего допуска по этому делу.',witness:'Дело Иво подтверждено; допуск получили оба.'};
const titheOutcome={report:'A-17 оставлена под официальным учётом до проверки.',redistribute:'Подтверждённая провизия A-17 выделена жителям.',negotiated:'Дублированная строка A-17 исправлена; партия под совместным учётом.'};
const voxOutcome={official:'Передан официальный доклад.',truth:'Доклад дополнен показаниями о задержке ремонта.'};
const finalOutcome={order:'Распределение осталось под ведомственным контролем.',compromise:'Ведомость открыта обеим сторонам.',residents:'Свободный запас передан под контроль жителей.'};
export function r34StoryRecords(state){
 if(state?.lineage!=='shift-tithe')return [];
 const d=state.decisions,up=state.upstream,rows=[];
 if(shiftOutcome[d.shift])rows.push({id:'shift',title:'Наряд I · Смена VII',text:shiftOutcome[d.shift]});
 if(up.rationAllocation)rows.push({id:'ration',title:'Личный паёк',text:up.rationAllocation.transferredToIvo===.5?'Половина личного пайка передана Иво.':'Весь личный паёк оставлен себе.'});
 if(up.witnessCopyCustody)rows.push({id:'custody',title:'Копия свидетеля',text:up.witnessCopyCustody.returned===1?'Копия возвращена; поданное свидетельство осталось в деле.':'Копия оставлена у вас; поданное свидетельство осталось в деле.'});
 if(titheOutcome[d.tithe]&&up.stock?.b04?.destination==='filters-reserved')rows.push({id:'tithe',title:'Наряд II · Десятина',text:titheOutcome[d.tithe]+' Б-04 — отдельная партия фильтров, зарезервирована.'});
 if(voxOutcome[d.vox])rows.push({id:'vox',title:'Наряд III · Голоса в статике',text:voxOutcome[d.vox]});
 if(finalOutcome[d.verdict])rows.push({id:'verdict',title:'Наряд IV · Цена порядка',text:finalOutcome[d.verdict]});
 return rows;
}
export function r34ChapterDialogue(zone,id,state){
 if(state?.lineage!=='shift-tithe')return null;
 const d=state.decisions,rows=r34StoryRecords(state),summary=rows.map(r=>r.title+': '+r.text).join(' ');
 if(zone==='vox'&&id==='sigma')return{title:'Сигма · техник',text:'«Складской наряд закрыт. '+titheOutcome[d.tithe]+' Связь между ярусами пропала; проверь журнал, резерв и контрольный ответ на верхнем ярусе. Б-04 остаётся складским резервом; здесь есть отдельный защитный фильтр». '};
 if(zone==='vox'&&id==='report')return{title:'Дежурный префект',text:'«Решение по А-17 уже внесено в дело. Теперь нужен отдельный доклад о неисправности связи. Сведения о задержке ремонтных работ вы можете включить или оставить за рамками отчёта». '};
 if(zone==='verdict'&&id==='docket')return{title:'Личное дело жителя сектора',text:'Подняты реальные документы нарядов. '+summary};
 if(zone==='verdict'&&id==='raven')return{title:'Равен · префект',text:'«'+titheOutcome[d.tithe]+' '+(voxOutcome[d.vox]??'')+' Теперь нужно решить, как учесть свободный запас. Нужен порядок, который можно проверить». '};
 if(zone==='verdict'&&id==='ivo')return{title:'Иво · рабочий',text:d.shift==='witness'?'«Ты подтвердил моё дело. Сейчас важно, чтобы жители видели, что подписано от их имени. '+titheOutcome[d.tithe]+'»':'«Тогда ты получил личный допуск, моё дело осталось без общего допуска. Сейчас важно, чтобы жители видели, что подписано от их имени. '+titheOutcome[d.tithe]+'»'};
 if(zone==='epilogue'&&finalOutcome[d.verdict]){
  if(id==='square')return{title:'Доска жилого квартала',text:[finalOutcome[d.verdict],rows.some(r=>r.id==='tithe')?titheOutcome[d.tithe]:null,voxOutcome[d.vox]].filter(Boolean).join(' ')};
  if(id==='ivo'){
   const recall={legal:'Помнишь проходную? Печать тогда поставили только тебе.',witness:'Помнишь проходную? После твоих показаний нас пропустили обоих.'}[d.shift];
   const reaction={order:'Здесь за каждую строку по-прежнему отвечает ведомство.',compromise:'Погляди-ка. Теперь мы с тобой видим те же строки, что и чиновник.',residents:'За свободный запас отвечаем мы сами. Придётся смотреть соседям в глаза, когда будем делить.'}[d.verdict];
   return{title:'Иво · рабочий',text:'«'+[recall,reaction].filter(Boolean).join(' ')+'»'};
  }
 }
 return null;
}
