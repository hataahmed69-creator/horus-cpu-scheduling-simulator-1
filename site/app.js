(() => {
  'use strict';
  const presets = {
    A: [{pid:'P1',arrival:0,burst:6,priority:0},{pid:'P2',arrival:0,burst:8,priority:0},{pid:'P3',arrival:0,burst:7,priority:0},{pid:'P4',arrival:0,burst:3,priority:0}],
    B: [{pid:'P1',arrival:0,burst:7,priority:0},{pid:'P2',arrival:2,burst:4,priority:0},{pid:'P3',arrival:4,burst:1,priority:0},{pid:'P4',arrival:5,burst:4,priority:0}],
    C: [{pid:'P1',arrival:0,burst:10,priority:3},{pid:'P2',arrival:0,burst:1,priority:1},{pid:'P3',arrival:0,burst:2,priority:4},{pid:'P4',arrival:0,burst:1,priority:5},{pid:'P5',arrival:0,burst:5,priority:2}],
    D1:[{pid:'P1',arrival:0,burst:5,priority:3},{pid:'P2',arrival:2,burst:6,priority:1},{pid:'P3',arrival:5,burst:4,priority:2},{pid:'P4',arrival:7,burst:2,priority:5},{pid:'P5',arrival:9,burst:5,priority:4}],
    D2:[{pid:'P1',arrival:0,burst:5,priority:3},{pid:'P2',arrival:2,burst:9,priority:4},{pid:'P3',arrival:3,burst:4,priority:1},{pid:'P4',arrival:5,burst:2,priority:2},{pid:'P5',arrival:6,burst:1,priority:5},{pid:'P6',arrival:8,burst:8,priority:2}],
    E:[{pid:'P1',arrival:0,burst:24,priority:0},{pid:'P2',arrival:0,burst:3,priority:0},{pid:'P3',arrival:0,burst:3,priority:0}]
  };
  const algoNames = {FCFS:'FCFS',SJF:'SJF · غير مقتطعة',SRTF:'SRTF · مقتطعة',PRIO_NP:'Priority · غير مقتطعة',PRIO_P:'Priority · مقتطعة',RR:'Round Robin'};
  const hints = {
    FCFS:'ينفذ العمليات حسب وقت الوصول، من دون مقاطعة العملية الحالية.',
    SJF:'يختار أقصر Burst Time من العمليات الجاهزة، ولا يقطع التنفيذ.',
    SRTF:'يختار أقصر وقت متبقٍ، ويمكنه مقاطعة العملية الحالية.',
    PRIO_NP:'يختار أعلى أولوية بين الجاهزين (الرقم الأصغر)، من دون مقاطعة.',
    PRIO_P:'العملية ذات الأولوية الأعلى (الرقم الأصغر) يمكنها مقاطعة الحالية.',
    RR:'يعطي كل عملية شريحة زمنية ثابتة ثم يعيدها إلى نهاية الطابور.'
  };
  const colors=['#a898ff','#6fc3b2','#e7c98a','#f29a9a','#7fb2e5','#d49bd8','#9bd07a','#f0a66b','#78d0e0','#c4b5a0','#e4a9bb','#9cb8dc'];
  const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
  const cloneRows=arr=>arr.map(p=>({...p}));
  let latest=null;
  function safe(s){return String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}
  function renderInputs(rows){
    $('#process-rows').innerHTML=rows.map((p,i)=>`<tr><td><input class="pid-input" aria-label="اسم العملية ${i+1}" value="${safe(p.pid)}" maxlength="12"></td><td><input aria-label="وقت الوصول للعملية ${safe(p.pid)}" type="number" min="0" step="1" value="${p.arrival}"></td><td><input aria-label="مدة التنفيذ للعملية ${safe(p.pid)}" type="number" min="1" step="1" value="${p.burst}"></td><td class="priority-col"><input aria-label="أولوية العملية ${safe(p.pid)}" type="number" step="1" value="${p.priority??0}"></td><td><button class="delete-row" aria-label="حذف العملية">×</button></td></tr>`).join('');
    syncPriorityColumn();
  }
  function syncPriorityColumn(){document.body.classList.toggle('priority-on',['PRIO_NP','PRIO_P'].includes($('#algorithm').value));}
  function readInputs(){return $$('#process-rows tr').map((tr,i)=>{const inputs=tr.querySelectorAll('input');return {pid:inputs[0].value.trim()||`P${i+1}`,arrival:Number(inputs[1].value),burst:Number(inputs[2].value),priority:Number(inputs[3].value||0),order:i};});}
  function validate(ps){if(ps.length<1)return 'أضف عملية واحدة على الأقل.';if(ps.length>16)return 'الحد الأقصى هو 16 عملية.';const names=new Set();for(const p of ps){if(!p.pid)return 'اسم العملية مطلوب.';if(names.has(p.pid))return `اسم العملية ${p.pid} مكرر.`;names.add(p.pid);if(!Number.isInteger(p.arrival)||p.arrival<0)return `وقت الوصول للعملية ${p.pid} يجب أن يكون عدداً صحيحاً موجباً أو صفراً.`;if(!Number.isInteger(p.burst)||p.burst<1)return `Burst Time للعملية ${p.pid} يجب أن يكون عدداً صحيحاً أكبر من صفر.`;if(!Number.isInteger(p.priority))return `Priority للعملية ${p.pid} يجب أن يكون عدداً صحيحاً.`;}if($('#algorithm').value==='RR'){const q=Number($('#quantum').value);if(!Number.isInteger(q)||q<1)return 'Quantum يجب أن يكون عدداً صحيحاً أكبر من صفر.';}return '';}
  function addSegment(list,pid,start,end,merge=true){if(end<=start)return;const last=list[list.length-1];if(merge&&last&&last.pid===pid&&last.end===start)last.end=end;else list.push({pid,start,end});}
  function compare(a,b,field){return a[field]-b[field]||a.arrival-b.arrival||a.order-b.order;}
  function schedule(input,algo,quantum){
    const ps=input.map(p=>({...p,remaining:p.burst})), segments=[];let time=0;const done=new Set();
    const finishNonPreemptive=(sorter)=>{while(done.size<ps.length){const ready=ps.filter(p=>!done.has(p.pid)&&p.arrival<=time).sort(sorter);if(!ready.length){const next=Math.min(...ps.filter(p=>!done.has(p.pid)).map(p=>p.arrival));addSegment(segments,'IDLE',time,next);time=next;continue;}const p=ready[0];addSegment(segments,p.pid,time,time+p.remaining);time+=p.remaining;p.remaining=0;done.add(p.pid);}};
    if(algo==='FCFS')finishNonPreemptive((a,b)=>compare(a,b,'arrival'));
    else if(algo==='SJF')finishNonPreemptive((a,b)=>compare(a,b,'burst'));
    else if(algo==='PRIO_NP')finishNonPreemptive((a,b)=>compare(a,b,'priority'));
    else if(algo==='RR'){
      const arrivals=[...ps].sort((a,b)=>compare(a,b,'arrival'));let index=0;const queue=[];time=0;
      while(done.size<ps.length){while(index<arrivals.length&&arrivals[index].arrival<=time)queue.push(arrivals[index++]);if(!queue.length){const next=arrivals[index].arrival;addSegment(segments,'IDLE',time,next);time=next;while(index<arrivals.length&&arrivals[index].arrival<=time)queue.push(arrivals[index++]);}
        const p=queue.shift(),used=Math.min(quantum,p.remaining);addSegment(segments,p.pid,time,time+used,false);time+=used;p.remaining-=used;while(index<arrivals.length&&arrivals[index].arrival<=time)queue.push(arrivals[index++]);if(p.remaining>0)queue.push(p);else done.add(p.pid);
      }
    } else {
      let running=null;time=0;
      while(done.size<ps.length){const ready=ps.filter(p=>p.remaining>0&&p.arrival<=time);if(!ready.length){const next=Math.min(...ps.filter(p=>p.remaining>0).map(p=>p.arrival));addSegment(segments,'IDLE',time,next);time=next;running=null;continue;}
        let chosen;
        if(algo==='SRTF'){const best=[...ready].sort((a,b)=>compare(a,b,'remaining'))[0];chosen=running&&ready.includes(running)&&running.remaining<=best.remaining?running:best;}
        else {const bestPriority=Math.min(...ready.map(p=>p.priority));const eligible=ready.filter(p=>p.priority===bestPriority).sort((a,b)=>compare(a,b,'arrival'));const best=eligible[0];chosen=running&&ready.includes(running)&&running.priority<=best.priority?running:best;}
        addSegment(segments,chosen.pid,time,time+1);chosen.remaining--;time++;running=chosen;if(chosen.remaining===0){done.add(chosen.pid);running=null;}
      }
    }
    const rows=ps.map(p=>{const own=segments.filter(s=>s.pid===p.pid);const ct=own[own.length-1].end,first=own[0].start,tat=ct-p.arrival,wt=tat-p.burst;return {...p,ct,tat,wt,rt:first-p.arrival};});
    const totalTime=Math.max(0,...rows.map(r=>r.ct)),busy=rows.reduce((n,p)=>n+p.burst,0),avgWt=rows.reduce((n,p)=>n+p.wt,0)/rows.length,avgTat=rows.reduce((n,p)=>n+p.tat,0)/rows.length;
    return {segments,rows,avgWt,avgTat,util:totalTime?100*busy/totalTime:0,throughput:totalTime?rows.length/totalTime:0,totalTime};
  }
  function fmt(n,d=2){return Number(n).toFixed(d).replace(/\.00$/,'').replace(/(\.\d)0$/,'$1');}
  function showError(text){const box=$('#error-box');box.textContent=text;box.classList.toggle('hidden',!text);}
  function run(){const inputs=readInputs(),err=validate(inputs);showError(err);if(err)return null;const algo=$('#algorithm').value;latest={algo,result:schedule(inputs,algo,Number($('#quantum').value)),inputs:cloneRows(inputs),quantum:Number($('#quantum').value)};renderResult(latest);return latest;}
  function renderResult(state){const {algo,result}=state;$('#avg-wt').textContent=fmt(result.avgWt);$('#avg-tat').textContent=fmt(result.avgTat);$('#gantt-empty').classList.add('hidden');$('#gantt-wrap').classList.remove('hidden');$('#gantt-caption').textContent=`${algoNames[algo]} · ${result.segments.length} جزء تنفيذ`;
    const max=result.totalTime||1;$('#gantt-wrap').innerHTML=`<div class="gantt-track">${result.segments.map(s=>{const i=state.inputs.findIndex(p=>p.pid===s.pid),color=s.pid==='IDLE'?'#303a5e':colors[(i<0?0:i)%colors.length];return `<div class="gantt-block ${s.pid==='IDLE'?'idle':''}" style="--units:${s.end-s.start};background:${color};" title="${safe(s.pid==='IDLE'?'خمول':s.pid)} · ${s.start} → ${s.end}">${safe(s.pid==='IDLE'?'خمول':s.pid)}<small>${s.start}</small><small class="end-time">${s.end}</small></div>`;}).join('')}</div><div class="gantt-caption-line"><span>0</span><span>الزمن الكلي: ${max}</span></div>`;
    $('#result-rows').innerHTML=result.rows.map(r=>`<tr><td>${safe(r.pid)}</td><td>${r.arrival}</td><td>${r.burst}</td><td>${r.priority}</td><td>${r.ct}</td><td>${r.tat}</td><td>${r.wt}</td><td>${r.rt}</td></tr>`).join('');$('#result-foot').innerHTML=`<tr><td colspan="6">المتوسط</td><td>${fmt(result.avgWt)}</td><td>WT</td></tr><tr><td colspan="6">المتوسط</td><td>${fmt(result.avgTat)}</td><td>TAT</td></tr>`;$('#download-csv').disabled=false;}
  function compareAll(){const ps=readInputs(),err=validate(ps);showError(err);if(err){$('.nav-link[data-page="simulator"]').click();return;}const q=Number($('#quantum').value)||4;const algos=['FCFS','SJF','SRTF','PRIO_NP','PRIO_P','RR'];const items=algos.map(algo=>({algo,result:schedule(ps,algo,q)}));const bestWT=Math.min(...items.map(x=>x.result.avgWt)),bestTAT=Math.min(...items.map(x=>x.result.avgTat));$('#compare-rows').innerHTML=items.map(x=>`<tr><td>${algoNames[x.algo]}</td><td class="${Math.abs(x.result.avgWt-bestWT)<1e-9?'best':''}">${fmt(x.result.avgWt)}</td><td class="${Math.abs(x.result.avgTat-bestTAT)<1e-9?'best':''}">${fmt(x.result.avgTat)}</td><td>${fmt(x.result.util)}%</td><td>${fmt(x.result.throughput,3)}</td></tr>`).join('');const scale=Math.max(1,...items.map(x=>x.result.avgWt));$('#compare-bars').innerHTML=items.map(x=>`<div class="bar-row"><span class="bar-name">${algoNames[x.algo]}</span><div class="bar-rail"><div class="bar-fill" style="--pct:${(100*x.result.avgWt/scale).toFixed(2)}%"></div></div><span class="bar-value">${fmt(x.result.avgWt)}</span></div>`).join('');}
  function downloadCsv(){if(!latest)return;const rows=latest.result.rows;const lines=[['PID','AT','BT','Priority','CT','TAT','WT','RT'],...rows.map(r=>[r.pid,r.arrival,r.burst,r.priority,r.ct,r.tat,r.wt,r.rt])];const csv='\ufeff'+lines.map(r=>r.map(x=>`"${String(x).replaceAll('"','""')}"`).join(',')).join('\r\n');const link=document.createElement('a');link.href=URL.createObjectURL(new Blob([csv],{type:'text/csv;charset=utf-8'}));link.download=`horus-${latest.algo.toLowerCase()}-results.csv`;link.click();URL.revokeObjectURL(link.href);}
  function navigate(name){$$('.page').forEach(p=>p.classList.toggle('active',p.id===`page-${name}`));$$('.nav-link').forEach(b=>b.classList.toggle('active',b.dataset.page===name));window.scrollTo({top:0,behavior:'smooth'});if(name==='compare')compareAll();}
  $('#process-rows').addEventListener('click',e=>{if(e.target.matches('.delete-row')){if($$('#process-rows tr').length===1){showError('يجب أن تحتوي المحاكاة على عملية واحدة على الأقل.');return;}e.target.closest('tr').remove();$('#preset-select').value='custom';showError('');}});
  $('#add-process').addEventListener('click',()=>{const rows=readInputs();if(rows.length>=16){showError('وصلت إلى الحد الأقصى: 16 عملية.');return;}rows.push({pid:`P${rows.length+1}`,arrival:0,burst:3,priority:0});renderInputs(rows);$('#preset-select').value='custom';showError('');});
  $('#preset-select').addEventListener('change',e=>{if(presets[e.target.value])renderInputs(cloneRows(presets[e.target.value]));showError('');});
  $('#reset-btn').addEventListener('click',()=>{const key=$('#preset-select').value;renderInputs(cloneRows(presets[key]||presets.B));showError('');});
  $('#algorithm').addEventListener('change',e=>{syncPriorityColumn();$('#quantum-wrap').classList.toggle('hidden',e.target.value!=='RR');$('#algo-hint').textContent=hints[e.target.value];});
  $('#run-btn').addEventListener('click',run);$('#download-csv').addEventListener('click',downloadCsv);$('#compare-btn').addEventListener('click',compareAll);
  $$('[data-page]').forEach(b=>b.addEventListener('click',()=>navigate(b.dataset.page)));$$('[data-go]').forEach(b=>b.addEventListener('click',()=>navigate(b.dataset.go)));
  renderInputs(cloneRows(presets.B));
})();
