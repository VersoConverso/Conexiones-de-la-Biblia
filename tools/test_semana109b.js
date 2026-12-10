const fs=require('fs');
let NOW=0; const RD=Date; global.Date=class extends RD{constructor(...a){super(...(a.length?a:[NOW]))} static now(){return NOW}};
const mzWhen=(d)=>'d'+d, mzStore=()=>{}, TOTAL=1;
eval(fs.readFileSync('/tmp/mzcore.js','utf8').replace(/^const /gm,'var ').replace(/^let /gm,'var '));
// zona UTC en el contenedor; día 20431 = ?
const dayMs=(d)=>d*864e5+12*36e5;
const dow=(d)=>new RD(d*864e5).getUTCDay();
// buscar un martes reciente
let tue=20430; while(dow(tue)!==2) tue++;
const names=['dom','lun','mar','mié','jue','vie','sáb'];
function sim(addDay, okDays){
  NOW=dayMs(addDay); const it={t:NOW,b:0,d:addDay,r:-1,f:-1,n:0};
  const log=[];
  for(let t=addDay;t<addDay+40;t++){ NOW=dayMs(t);
    const due=mzDue(it,t);
    if(due){ mzApply(it, true); log.push(names[dow(t)]+(t-addDay)+':b'+it.b+'→+'+(it.d-t)); }
  }
  return log.join('  ');
}
console.log('martes:',sim(tue));
console.log('domingo:',sim(tue-2));
console.log('sábado:',sim(tue+4));
console.log("jueves:",sim(tue+2));console.log("viernes:",sim(tue+3));
// item viejo con d lejana, agregado este martes, revisado hoy con versión anterior
NOW=dayMs(tue); const old={t:NOW,b:2,d:tue+4,r:tue,f:-1,n:2};
NOW=dayMs(tue+1); console.log('viejo mié due', mzDue(old,tue+1), 'día', mzDay(old,tue+1)-tue);
NOW=dayMs(tue); console.log('viejo mar (ya repasado) día', mzDay(old,tue)-tue);
// falla en la semana
NOW=dayMs(tue); const f={t:NOW,b:0,d:tue,r:-1,f:-1,n:0}; mzApply(f,false); console.log('falla: due hoy', mzDue(f,tue));
// semana siguiente: no diario
NOW=dayMs(tue-7); const prev={t:NOW,b:3,d:tue+3,r:tue-3,f:-1,n:5}; NOW=dayMs(tue); console.log('de la semana pasada due hoy?', mzDue(prev,tue));
