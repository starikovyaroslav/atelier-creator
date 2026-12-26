from pathlib import Path
r=Path(__file__).parent;root=r/'work/mmo/xash'
def edit(path,pairs):
 p=root/path; s=p.read_text()
 for a,b in pairs:
  assert s.count(a)==1,(path,a,s.count(a));s=s.replace(a,b)
 p.unlink();p.write_text(s)
ret='return-witness-copy';keep='retain-witness-copy'
edit('design/shift-vii-contract.mjs', [(" action('exit','exit','depart'", """ // The copy is physically borrowed; returning it does not erase any filed evidence.
 action('return-witness-copy','queue-witness','return-borrowed-copy',['rationReceipt','witnessCounterCopy'],[],{optional:true,afterDecision:'witness',exclusive:'witness-copy-custody'}),
 action('retain-witness-copy','queue-witness','retain-borrowed-copy',['rationReceipt','witnessCounterCopy'],[],{optional:true,afterDecision:'witness',exclusive:'witness-copy-custody'}),
 action('exit','exit','depart'""")])
edit('view/shift-vii-domain.mjs',[
 (" legal:'Подать личный наряд'"," 'return-witness-copy':'Вернуть копию свидетелю','retain-witness-copy':'Сохранить копию у себя',\n legal:'Подать личный наряд'"),
 ("&&(!a.skill||state.skills.includes(a.skill))).map", "&&(!a.skill||state.skills.includes(a.skill))&&(a.exclusive!=='witness-copy-custody'||state.used['confirm-witness']&&state.items.witnessCounterCopy===1)).map"),
 (" st.used[a.id]=true;", """ if(a.exclusive==='witness-copy-custody'){
  // A completed witness outcome is historical; only the carried copy changes hands.
  if(!st.used['confirm-witness']||st.items.witnessCounterCopy!==1||!e.observation?.gateOpen||!e.observation.witnesses.some(w=>w.id==='queue-witness'))return false;
  const returned=a.id==='return-witness-copy';st.witnessCopyCustody={issued:1,retained:returned?0:1,returned:returned?1:0};
  if(returned)delete st.items.witnessCounterCopy;
 }
 st.used[a.id]=true;""")])
edit('view/shift-playable-domain.mjs', [("'keep-personal-ration','exit'","'keep-personal-ration','return-witness-copy','retain-witness-copy','exit'")])
edit('view/shift-narrative.mjs', [(" if(target==='queue-witness')return{title:'Свидетель',text:refusal?", """ if(target==='queue-witness'&&allowed.has('return-witness-copy')&&allowed.has('retain-witness-copy'))return{title:'Свидетель',text:'Выдачу закрыли, но моя копия всё ещё у вас. Верните её, если готовы: она нужна мне, если вызовут на сверку. Или оставьте для собственной защиты. Подпись уже в реестре — возврат бумаги её не отменит. Решайте сами.'};
 if(target==='queue-witness'&&state.witnessCopyCustody)return{title:'Свидетель',text:state.witnessCopyCustody.returned?'Копия снова у меня. Проверю запись по опубликованному регламенту.':'Оставьте копию у себя. Если вызовут, я скажу только то, что видел.'};
 if(target==='queue-witness')return{title:'Свидетель',text:refusal?""")])
edit('view/shift-quick-talk.mjs',[
 (" const reaction=memoryReaction(memory,id)"," if(id==='queue-witness'&&memory[id]?.events?.some(e=>e.action==='return-witness-copy'))return 'Копия снова у меня. Спасибо. Сверюсь с регламентом — подпись в деле остаётся.';\n if(id==='queue-witness'&&memory[id]?.events?.some(e=>e.action==='retain-witness-copy'))return 'Оставьте копию у себя. Подпись уже в деле. Если спросят, я повторю то, что видел.';\n const reaction=memoryReaction(memory,id)"),
 (" // Finite presentation may", """ startWitnessCopyReply(memory,now){if(!Number.isFinite(now)||this.active)return null;this.until.set('queue-witness',now+this.cooldown);return this.active={id:'queue-witness',line:quickTalkLine('queue-witness',memory),end:now+12000};}
 // Finite presentation may""")])
edit('view/shift-npc-brain.mjs',[
 ("setSocial(memory,rationGranted=false,rationAllocation=null){","setSocial(memory,rationGranted=false,rationAllocation=null,witnessCopyCustody=null){"),
 ("this.personalRationShared=rationAllocation?.transferredToIvo===.5;","this.personalRationShared=rationAllocation?.transferredToIvo===.5;this.witnessCopyReturned=witnessCopyCustody?.returned===1;"),
 ("if(a.id==='guard'&&this.gateOpen)return","if(a.id==='queue-witness'&&this.gateOpen&&this.decision==='witness'&&this.rationGranted&&this.witnessCopyReturned)return{node:'regulation',state:'inspect'};if(a.id==='guard'&&this.gateOpen)return")])
edit('view/shift-ui.mjs',[
 ("':'Пройдите к выходу из сектора.'):gateNative?", "':ids.has('return-witness-copy')?'Выход открыт. Можно вернуться к свидетелю и решить, у кого останется его копия.':'Пройдите к выходу из сектора.'):gateNative?")])
edit('view/shift-evidence-ui.mjs',[
 ("el('p','',r.record));list.append(card);","el('p','',r.record));if(r.id==='witness'&&state.witnessCopyCustody)card.append(el('p','shift-evidence-status',state.witnessCopyCustody.returned?'Историческая запись сохранена; бумажная копия возвращена свидетелю.':'Историческая запись сохранена; бумажная копия у вас.'));list.append(card);")])
edit('view/shift-vii-runtime.mjs',[
 ("const allocationChoice=['share-personal-ration','keep-personal-ration'].includes(id);if(allocationChoice", "const allocationChoice=['share-personal-ration','keep-personal-ration'].includes(id),copyChoice=['return-witness-copy','retain-witness-copy'].includes(id);if(copyChoice&&(!observation?.gateOpen||!observation.witnesses.some(w=>w.id==='queue-witness'))){text.textContent='Свидетель должен быть рядом. Закройте разговор и обратитесь к нему ещё раз.';return false;}if(allocationChoice"),
 ("if(done&&brain&&allocationChoice){speechPresentation.reset('worker');const speech=quickTalk.startRationReply(chapter.state.memory,performance.now());if(speech){frozenNpc='worker';frozenAt=performance.now();brain.freeze('worker',true,anchor);", "if(done&&brain&&(allocationChoice||copyChoice)){const role=copyChoice?'queue-witness':'worker';speechPresentation.reset(role);const speech=copyChoice?quickTalk.startWitnessCopyReply(chapter.state.memory,performance.now()):quickTalk.startRationReply(chapter.state.memory,performance.now());if(speech){frozenNpc=role;frozenAt=performance.now();brain.freeze(role,true,anchor);"),
 ("'):'Собранные материалы и источник каждого наблюдения.';renderJournal();", "'):chapter.state.witnessCopyCustody?(chapter.state.witnessCopyCustody.returned?'Копия свидетеля возвращена. Подтверждённая запись и подпись остались в деле.':'Копия свидетеля у вас. Подтверждённая запись и подпись остались в деле.'):'Собранные материалы и источник каждого наблюдения.';renderJournal();"),
 ("chapter.state.used.ration,chapter.state.rationAllocation);","chapter.state.used.ration,chapter.state.rationAllocation,chapter.state.witnessCopyCustody);"),
 ("a.id==='worker'&&chapter.state.rationAllocation)","a.id==='worker'&&chapter.state.rationAllocation||a.id==='queue-witness'&&chapter.state.witnessCopyCustody)")
])
