(() => {
  'use strict';
  const { validate: validateProcesses, schedule } = window.HorusScheduler;
  const presets = {
    A: [{pid:'P1',arrival:0,burst:6,priority:null},{pid:'P2',arrival:0,burst:8,priority:null},{pid:'P3',arrival:0,burst:7,priority:null},{pid:'P4',arrival:0,burst:3,priority:null}],
    B: [{pid:'P1',arrival:0,burst:7,priority:null},{pid:'P2',arrival:2,burst:4,priority:null},{pid:'P3',arrival:4,burst:1,priority:null},{pid:'P4',arrival:5,burst:4,priority:null}],
    C: [{pid:'P1',arrival:0,burst:10,priority:3},{pid:'P2',arrival:0,burst:1,priority:1},{pid:'P3',arrival:0,burst:2,priority:4},{pid:'P4',arrival:0,burst:1,priority:5},{pid:'P5',arrival:0,burst:5,priority:2}],
    D1:[{pid:'P1',arrival:0,burst:5,priority:3},{pid:'P2',arrival:2,burst:6,priority:1},{pid:'P3',arrival:5,burst:4,priority:2},{pid:'P4',arrival:7,burst:2,priority:5},{pid:'P5',arrival:9,burst:5,priority:4}],
    D2:[{pid:'P1',arrival:0,burst:5,priority:3},{pid:'P2',arrival:2,burst:9,priority:4},{pid:'P3',arrival:3,burst:4,priority:1},{pid:'P4',arrival:5,burst:2,priority:2},{pid:'P5',arrival:6,burst:1,priority:5},{pid:'P6',arrival:8,burst:8,priority:2}],
    E:[{pid:'P1',arrival:0,burst:24,priority:null},{pid:'P2',arrival:0,burst:3,priority:null},{pid:'P3',arrival:0,burst:3,priority:null}]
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
    $('#process-rows').innerHTML=rows.map((p,i)=>`<tr><td><input class="pid-input" aria-label="اسم العملية ${i+1}" value="${safe(p.pid)}" maxlength="12"></td><td><input aria-label="وقت الوصول للعملية ${safe(p.pid)}" type="number" min="0" step="1" value="${p.arrival}"></td><td><input aria-label="مدة التنفيذ للعملية ${safe(p.pid)}" type="number" min="1" step="1" value="${p.burst}"></td><td class="priority-col"><input aria-label="أولوية العملية ${safe(p.pid)}" type="number" step="1" value="${p.priority??''}" placeholder="—"></td><td><button class="delete-row" aria-label="حذف العملية">×</button></td></tr>`).join('');
    syncPriorityColumn();
  }
  function syncPriorityColumn(){document.body.classList.toggle('priority-on',['PRIO_NP','PRIO_P'].includes($('#algorithm').value));}
  function readInputs(){return $$('#process-rows tr').map((tr,i)=>{const inputs=tr.querySelectorAll('input');return {pid:inputs[0].value.trim()||`P${i+1}`,arrival:inputs[1].value.trim()===''?NaN:Number(inputs[1].value),burst:inputs[2].value.trim()===''?NaN:Number(inputs[2].value),priority:inputs[3].value.trim()===''?null:Number(inputs[3].value),order:i};});}
  function gcd(a,b){return b?gcd(b,a%b):Math.abs(a);}
  function exactText(sum,n){const g=gcd(sum,n)||1,num=sum/g,den=n/g;return den===1?'':` · = ${num}/${den}`;}
  function fmt(n,d=2){return Number(n).toFixed(d).replace(/\.00$/,'').replace(/(\.\d)0$/,'$1');}
  function showError(text){const box=$('#error-box');box.textContent=text;box.classList.toggle('hidden',!text);}
  function currentQuantum(){const raw=$('#quantum').value.trim();return raw===''?NaN:Number(raw);}
  function run(){const inputs=readInputs(),algo=$('#algorithm').value,quantum=currentQuantum(),err=validateProcesses(inputs,algo,quantum);showError(err);if(err)return null;latest={algo,result:schedule(inputs,algo,quantum),inputs:cloneRows(inputs),quantum};renderResult(latest);scheduleRefresh();return latest;}
  function renderResult(state){const {algo,result}=state;$('#avg-wt').textContent=fmt(result.avgWt);$('#avg-tat').textContent=fmt(result.avgTat);$('#avg-wt').nextElementSibling.textContent='وحدات زمنية'+exactText(result.sumWt,result.n);$('#avg-tat').nextElementSibling.textContent='وحدات زمنية'+exactText(result.sumTat,result.n);$('#gantt-empty').classList.add('hidden');$('#gantt-wrap').classList.remove('hidden');$('#gantt-caption').textContent=`${algoNames[algo]} · ${result.segments.length} جزء تنفيذ`;
    const max=result.totalTime||1;$('#gantt-wrap').innerHTML=`<div class="gantt-track">${result.segments.map(s=>{const i=state.inputs.findIndex(p=>p.pid===s.pid),color=s.pid==='IDLE'?'#303a5e':colors[(i<0?0:i)%colors.length];return `<div class="gantt-block ${s.pid==='IDLE'?'idle':''}" style="--units:${s.end-s.start};background:${color};" title="${safe(s.pid==='IDLE'?'خمول':s.pid)} · ${s.start} → ${s.end}">${safe(s.pid==='IDLE'?'خمول':s.pid)}<small>${s.start}</small><small class="end-time">${s.end}</small></div>`;}).join('')}</div><div class="gantt-caption-line"><span>0</span><span>الزمن الكلي: ${max}</span></div>`;
    $('#result-rows').innerHTML=result.rows.map(r=>`<tr><td>${safe(r.pid)}</td><td>${r.arrival}</td><td>${r.burst}</td><td>${r.priority===null?'—':r.priority}</td><td>${r.ct}</td><td>${r.tat}</td><td>${r.wt}</td><td>${r.rt}</td></tr>`).join('');$('#result-foot').innerHTML=`<tr><td colspan="6">المتوسط</td><td>${fmt(result.avgWt)}</td><td>WT</td></tr><tr><td colspan="6">المتوسط</td><td>${fmt(result.avgTat)}</td><td>TAT</td></tr>`;$('#download-csv').disabled=false;}
  const chartLines = {FCFS:['FCFS'],SJF:['SJF/SJN'],SRTF:['SRTF'],PRIO_NP:['Priority','NP'],PRIO_P:['Priority','P']};
  function algoLabel(algo,q){return algo==='RR'?`Round Robin (q=${q})`:algoNames[algo];}
  function exactFraction(sum,n){const g=gcd(sum,n)||1;return n/g===1?String(sum/g):`${sum/g}/${n/g}`;}
  function renderComparison(ps,q){
    const hasPriorities=ps.every(p=>p.priority!==null&&p.priority!==undefined);
    const algos=['FCFS','SJF','SRTF',...(hasPriorities?['PRIO_NP','PRIO_P']:[]),'RR'];
    $('#compare-note').textContent=(hasPriorities?'':'تم تخطي خوارزميات Priority لأن بعض العمليات بلا Priority. أدخل أولوية لكل عملية لإظهارها. ')+`Round Robin بكوانتم ${q}.`;
    const items=algos.map(algo=>({algo,result:schedule(ps,algo,q)}));   // the same results feed the table and both charts
    const bestWT=Math.min(...items.map(x=>x.result.avgWt)),bestTAT=Math.min(...items.map(x=>x.result.avgTat));
    $('#compare-rows').innerHTML=items.map(x=>`<tr><td>${safe(algoLabel(x.algo,q))}</td><td class="${Math.abs(x.result.avgWt-bestWT)<1e-9?'best':''}">${fmt(x.result.avgWt)}</td><td class="${Math.abs(x.result.avgTat-bestTAT)<1e-9?'best':''}">${fmt(x.result.avgTat)}</td><td>${fmt(x.result.util)}%</td><td>${fmt(x.result.throughput,3)}</td></tr>`).join('');
    const point=(x,metric)=>({algo:x.algo,label:algoLabel(x.algo,q),lines:x.algo==='RR'?['RR',`(q=${q})`]:chartLines[x.algo],
      value:metric==='WT'?x.result.avgWt:x.result.avgTat,exact:exactFraction(metric==='WT'?x.result.sumWt:x.result.sumTat,x.result.n)});
    $('#chart-wt').innerHTML=HorusCharts.barChartSvg(items.map(x=>point(x,'WT')),{metric:'WT',title:'متوسط زمن الانتظار لكل خوارزمية'});
    $('#chart-tat').innerHTML=HorusCharts.barChartSvg(items.map(x=>point(x,'TAT')),{metric:'TAT',title:'متوسط زمن الدوران لكل خوارزمية'});
  }
  function clearComparison(){
    $('#compare-note').textContent='أدخل عمليات صحيحة وكوانتم لا يقل عن 1 لتظهر المقارنة.';
    $('#compare-rows').innerHTML='<tr><td colspan="5" class="empty-row">لا توجد بيانات صالحة للمقارنة بعد.</td></tr>';
    const msg=HorusCharts.emptyHtml('لا توجد بيانات صالحة بعد. صحّح المدخلات في صفحة المحاكي لتظهر الرسوم.');
    $('#chart-wt').innerHTML=msg;$('#chart-tat').innerHTML=msg;
  }
  /* silent=true: refresh quietly after any input change (no error box, no page jump). */
  function compareAll(opts={}){
    const ps=readInputs(),q=currentQuantum(),err=validateProcesses(ps,'RR',q);
    if(err){
      if(opts.silent){clearComparison();return;}
      if(/Quantum/.test(err))$('#quantum-wrap').classList.remove('hidden');
      showError(err);$('.nav-link[data-page="simulator"]').click();return;
    }
    renderComparison(ps,q);
  }
  let refreshTimer=null;
  function scheduleRefresh(){clearTimeout(refreshTimer);refreshTimer=setTimeout(()=>compareAll({silent:true}),120);}
  function downloadCsv(){if(!latest)return;const rows=latest.result.rows;const lines=[['PID','AT','BT','Priority','CT','TAT','WT','RT'],...rows.map(r=>[r.pid,r.arrival,r.burst,r.priority,r.ct,r.tat,r.wt,r.rt])];const csv='\ufeff'+lines.map(r=>r.map(x=>`"${String(x).replaceAll('"','""')}"`).join(',')).join('\r\n');const link=document.createElement('a');link.href=URL.createObjectURL(new Blob([csv],{type:'text/csv;charset=utf-8'}));link.download=`horus-${latest.algo.toLowerCase()}-results.csv`;link.click();URL.revokeObjectURL(link.href);}
  function navigate(name){$$('.page').forEach(p=>p.classList.toggle('active',p.id===`page-${name}`));$$('.nav-link').forEach(b=>b.classList.toggle('active',b.dataset.page===name));window.scrollTo({top:0,behavior:'smooth'});if(name==='compare')compareAll();}
  $('#process-rows').addEventListener('click',e=>{if(e.target.matches('.delete-row')){if($$('#process-rows tr').length===1){showError('يجب أن تحتوي المحاكاة على عملية واحدة على الأقل.');return;}e.target.closest('tr').remove();$('#preset-select').value='custom';showError('');}});
  $('#add-process').addEventListener('click',()=>{const rows=readInputs();if(rows.length>=16){showError('وصلت إلى الحد الأقصى: 16 عملية.');return;}rows.push({pid:`P${rows.length+1}`,arrival:0,burst:3,priority:null});renderInputs(rows);$('#preset-select').value='custom';showError('');});
  $('#preset-select').addEventListener('change',e=>{if(presets[e.target.value])renderInputs(cloneRows(presets[e.target.value]));showError('');});
  $('#reset-btn').addEventListener('click',()=>{const key=$('#preset-select').value;renderInputs(cloneRows(presets[key]||presets.B));showError('');});
  $('#algorithm').addEventListener('change',e=>{syncPriorityColumn();$('#quantum-wrap').classList.toggle('hidden',e.target.value!=='RR');$('#algo-hint').textContent=hints[e.target.value];});
  $('#run-btn').addEventListener('click',run);$('#download-csv').addEventListener('click',downloadCsv);$('#compare-btn').addEventListener('click',compareAll);
  $('.brand').addEventListener('click',e=>{e.preventDefault();navigate('home');});
  $$('[data-page]').forEach(b=>b.addEventListener('click',()=>navigate(b.dataset.page)));$$('[data-go]').forEach(b=>b.addEventListener('click',()=>navigate(b.dataset.go)));
  ['input','change'].forEach(ev=>{$('#process-rows').addEventListener(ev,scheduleRefresh);$('#quantum').addEventListener(ev,scheduleRefresh);});
  ['#preset-select','#add-process','#reset-btn'].forEach(sel=>$(sel).addEventListener(sel==='#preset-select'?'change':'click',scheduleRefresh));
  $('#process-rows').addEventListener('click',e=>{if(e.target.matches('.delete-row'))scheduleRefresh();});
  renderInputs(cloneRows(presets.B));
  compareAll({silent:true});
})();
