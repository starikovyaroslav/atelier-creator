// R4.01: short character-specific narrative keyed to actual known facts and
// available native actions. Pure presentation; never mutates the save.
const facts=s=>new Set(s.facts??[]);
export function shiftNarrative(target,state,{refusal=false,actions=[]}={}){
 const used=state.used??{},known=facts(state),allowed=new Set(actions);
 if(target==='clerk'){
  if(!used.accept)return{title:'Регистратор',text:'Следующий. Ваш временный наряд будет действовать до конца смены. Без подтверждённой отметки пайка не выдадут.'};
  if(state.decision==='legal')return{title:'Регистратор',text:'Ваш наряд принят. Иво останется в списке ожидания. Следуйте к выдаче.'};
  if(state.decision==='witness')return{title:'Регистратор',text:'Исключение внесено в реестр. Вы и Иво допущены. Сохраните документы до выдачи.'};
  if(allowed.has('legal')&&allowed.has('witness'))return{title:'Регистратор',text:'Свою запись вы можете закрыть без исключений. Подпишете подтверждение Иво — пройдёте оба, но оно останется под вашим именем.'};
  if(allowed.has('witness'))return{title:'Регистратор',text:'Теперь имя Иво можно восстановить. Подтверждение останется под вашим именем. Вы готовы за него отвечать?'};
  if(allowed.has('legal'))return{title:'Регистратор',text:'Сверка подтверждена. Ваш наряд можно закрыть. По делу Иво пока нет всех нужных сведений.'};
  return{title:'Регистратор',text:'Наряд у вас. В реестре пустая строка. Следы остаются у людей, на счётчике и в открытом архиве. Найдите подтверждение.'};
 }
 if(target==='worker'){
  if(state.decision==='witness')return{title:'Иво',text:'Моё имя снова в списке. Думал, придётся ночевать у окна выдачи.'};
  if(state.decision==='legal'){
   if(allowed.has('share-personal-ration')&&allowed.has('keep-personal-ration'))return{title:'Иво',text:'Ваш паёк уже выдали. Меня так и не пропустили. Можно разделить ваш личный паёк пополам — но тогда вам самим останется только половина. Я не прошу менять ведомость.'};
   return{title:'Иво',text:'Ваш наряд закрыли. Мой так и остался пустым. Я подожду следующую сверку.'};
  }
  return{title:'Иво',text:used.listen?'Вот моя копия. На ней отметка начала смены. Я хочу, чтобы она вернулась в реестр.':'Я пришёл до сигнала. Отработал. Три смены без пайка — а в реестре будто меня не было.'};
 }
 if(target==='engineer')return{title:'Рем',text:known.has('panelRecordedSignal')?'Показание зафиксировано. Теперь нужна бумажная копия — не полагайтесь на память прибора.':used['service-access']?'Панель за углом. Сверьте канал и множитель; распечатка должна совпасть с контрольной записью.':'Я отвечаю за счётчик, не за списки. Хотите проверить показание — оформлю доступ к узлу.'};
 if(target==='queue-witness'&&allowed.has('return-witness-copy')&&allowed.has('retain-witness-copy'))return{title:'Свидетель',text:'Выдачу закрыли, но моя копия всё ещё у вас. Верните её, если готовы: она нужна мне, если вызовут на сверку. Или оставьте для собственной защиты. Подпись уже в реестре — возврат бумаги её не отменит. Решайте сами.'};
 if(target==='queue-witness'&&state.witnessCopyCustody)return{title:'Свидетель',text:state.witnessCopyCustody.returned?'Копия снова у меня. Проверю запись по опубликованному регламенту.':'Оставьте копию у себя. Если вызовут, я скажу только то, что видел.'};
 if(target==='queue-witness')return{title:'Свидетель',text:refusal?'Сначала поговорите с Иво. Принесите его копию; я не подпишу чужую бумагу вслепую.':'Я видел, когда он пришёл. Здесь моя копия — сверяйте время, не моё слово.'};
 return null;
}
