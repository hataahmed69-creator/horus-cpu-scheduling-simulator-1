/* CPU scheduling engine used by the standalone GitHub Pages site. */
(function (root) {
  'use strict';

  const IDLE = 'IDLE';
  const PRIORITY_ALGOS = new Set(['PRIO_NP', 'PRIO_P']);

  function validate(processes, algo, quantum) {
    if (!Array.isArray(processes) || processes.length === 0) return 'أضف عملية واحدة على الأقل.';
    if (processes.length > 16) return 'الحد الأقصى هو 16 عملية.';
    const seen = new Set();
    for (const [i, p] of processes.entries()) {
      const pid = String(p.pid ?? '').trim();
      if (!pid) return `أدخل اسم العملية رقم ${i + 1}.`;
      if (seen.has(pid)) return `اسم العملية ${pid} مكرر؛ استخدم أسماء مختلفة.`;
      seen.add(pid);
      if (!Number.isSafeInteger(p.arrival) || p.arrival < 0) return `${pid}: وقت الوصول يجب أن يكون عدداً صحيحاً لا يقل عن صفر.`;
      if (!Number.isSafeInteger(p.burst) || p.burst < 1) return `${pid}: مدة التنفيذ يجب أن تكون عدداً صحيحاً موجباً.`;
      if (p.priority !== null && p.priority !== undefined && !Number.isSafeInteger(p.priority)) return `${pid}: الأولوية يجب أن تكون عدداً صحيحاً أو تتركها فارغة.`;
    }
    if (!['FCFS', 'SJF', 'SRTF', 'PRIO_NP', 'PRIO_P', 'RR'].includes(algo)) return 'اختر خوارزمية صحيحة.';
    if (PRIORITY_ALGOS.has(algo) && processes.some(p => p.priority === null || p.priority === undefined)) {
      return 'أدخل قيمة Priority لكل عملية؛ الرقم الأصغر يعني أولوية أعلى.';
    }
    if (algo === 'RR' && (!Number.isSafeInteger(quantum) || quantum < 1)) return 'أدخل قيمة Quantum صحيحة لا تقل عن 1.';
    return '';
  }

  function processOrder(processes) {
    return processes.map((p, i) => ({ ...p, order: Number.isInteger(p.order) ? p.order : i }));
  }

  function compareBy(...keys) {
    return (a, b) => {
      for (const key of keys) {
        const av = typeof key === 'function' ? key(a) : a[key];
        const bv = typeof key === 'function' ? key(b) : b[key];
        if (av < bv) return -1;
        if (av > bv) return 1;
      }
      return 0;
    };
  }

  function append(segments, pid, start, end, sliceNo) {
    const previous = segments[segments.length - 1];
    if (sliceNo === undefined && previous && previous.pid === pid && previous.end === start) {
      previous.end = end;
    } else {
      const segment = { pid, start, end };
      if (sliceNo !== undefined) segment.sliceNo = sliceNo;
      segments.push(segment);
    }
  }

  function nonPreemptive(processes, compare) {
    const pending = [...processes];
    const segments = [];
    let time = 0;
    while (pending.length) {
      const ready = pending.filter(p => p.arrival <= time);
      if (!ready.length) {
        const next = Math.min(...pending.map(p => p.arrival));
        append(segments, IDLE, time, next);
        time = next;
        continue;
      }
      ready.sort(compare);
      const p = ready[0];
      append(segments, p.pid, time, time + p.burst);
      time += p.burst;
      pending.splice(pending.indexOf(p), 1);
    }
    return segments;
  }

  function preemptive(processes, metric) {
    const remaining = new Map(processes.map(p => [p.pid, p.burst]));
    const value = p => metric === 'remaining' ? remaining.get(p.pid) : p.priority;
    const compare = (a, b) => value(a) - value(b) || a.arrival - b.arrival || a.order - b.order;
    const segments = [];
    let time = 0, finished = 0, running = null;
    while (finished < processes.length) {
      const ready = processes.filter(p => p.arrival <= time && remaining.get(p.pid) > 0);
      if (!ready.length) {
        const next = Math.min(...processes.filter(p => remaining.get(p.pid) > 0).map(p => p.arrival));
        append(segments, IDLE, time, next);
        time = next;
        running = null;
        continue;
      }
      ready.sort(compare);
      const best = ready[0];
      if (!running || remaining.get(running.pid) === 0) running = best;
      else if (value(best) < value(running)) running = best; // equal values keep the running process
      append(segments, running.pid, time, time + 1);
      remaining.set(running.pid, remaining.get(running.pid) - 1);
      time += 1;
      if (remaining.get(running.pid) === 0) finished += 1;
    }
    return segments;
  }

  function roundRobin(processes, quantum) {
    const arrivals = [...processes].sort(compareBy('arrival', 'order'));
    const remaining = new Map(processes.map(p => [p.pid, p.burst]));
    const slices = new Map(processes.map(p => [p.pid, 0]));
    const queue = [], segments = [];
    let nextIndex = 0, time = 0, finished = 0;
    function admit(until) {
      while (nextIndex < arrivals.length && arrivals[nextIndex].arrival <= until) queue.push(arrivals[nextIndex++]);
    }
    admit(time);
    while (finished < processes.length) {
      if (!queue.length) {
        const next = arrivals[nextIndex].arrival;
        append(segments, IDLE, time, next);
        time = next;
        admit(time);
        continue;
      }
      const p = queue.shift();
      const duration = Math.min(quantum, remaining.get(p.pid));
      const sliceNo = slices.get(p.pid) + 1;
      slices.set(p.pid, sliceNo);
      append(segments, p.pid, time, time + duration, sliceNo);
      time += duration;
      remaining.set(p.pid, remaining.get(p.pid) - duration);
      admit(time); // newly arrived processes join before the expired process is re-queued
      if (remaining.get(p.pid) > 0) queue.push(p);
      else finished += 1;
    }
    return segments;
  }

  function schedule(input, algo, quantum) {
    const processes = processOrder(input);
    const error = validate(processes, algo, quantum);
    if (error) throw new Error(error);
    let segments;
    if (algo === 'FCFS') segments = nonPreemptive(processes, compareBy('arrival', 'order'));
    else if (algo === 'SJF') segments = nonPreemptive(processes, compareBy('burst', 'arrival', 'order'));
    else if (algo === 'PRIO_NP') segments = nonPreemptive(processes, compareBy('priority', 'arrival', 'order'));
    else if (algo === 'SRTF') segments = preemptive(processes, 'remaining');
    else if (algo === 'PRIO_P') segments = preemptive(processes, 'priority');
    else segments = roundRobin(processes, quantum);

    const firstStart = new Map(), completion = new Map();
    for (const s of segments) {
      if (s.pid === IDLE) continue;
      if (!firstStart.has(s.pid)) firstStart.set(s.pid, s.start);
      completion.set(s.pid, s.end);
    }
    const rows = processes.map(p => {
      const ct = completion.get(p.pid);
      const tat = ct - p.arrival;
      return { pid: p.pid, arrival: p.arrival, burst: p.burst, priority: p.priority ?? null,
        ct, tat, wt: tat - p.burst, rt: firstStart.get(p.pid) - p.arrival };
    });
    const sumWt = rows.reduce((sum, r) => sum + r.wt, 0);
    const sumTat = rows.reduce((sum, r) => sum + r.tat, 0);
    const totalTime = Math.max(...completion.values());
    const busyTime = processes.reduce((sum, p) => sum + p.burst, 0);
    return { segments, rows, n: rows.length, sumWt, sumTat,
      avgWt: sumWt / rows.length, avgTat: sumTat / rows.length,
      totalTime, util: busyTime / totalTime * 100, throughput: rows.length / totalTime };
  }

  const api = { validate, schedule };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.HorusScheduler = api;
})(typeof window !== 'undefined' ? window : globalThis);
