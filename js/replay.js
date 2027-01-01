// The crash and the repair of a damaged car, played on the 3D view. A place in data/fitted.js with `replay` or `repair` has them.
const $ = id => document.getElementById(id);

// `load(then)`: gets the model files it needs first. `begin`: before the first picture, `end`: after it was left
export function replayer({ replayCfg, repairCfg, view, load, begin, end }) {
  let replayRaf = 0, replayT = 1, replayKind = 'impact', replaySpeed = 0.5, replayActive = false;
  const speeds = [0.5, 0.25, 1];
  const stopReplay = clear => { if (replayRaf) { cancelAnimationFrame(replayRaf); replayRaf = 0; } if ($('playReplay')) $('playReplay').textContent = '▶ ' + (replayCfg?.label || 'Impact'); if ($('playRepair')) $('playRepair').textContent = '▶ ' + (repairCfg?.label || 'Repair'); if (clear) { replayActive = false; view()?.setReplay(null); if ($('replayNote')) $('replayNote').textContent = ''; if ($('exitReplay')) $('exitReplay').hidden = true; } };
  const setReplayAt = (t, kind = replayKind) => { if (!replayActive) begin(); replayActive = true; replayKind = kind; replayT = Math.max(0, Math.min(1, t)); if ($('scrub')) $('scrub').value = String(Math.round(replayT * 100)); if ($('exitReplay')) $('exitReplay').hidden = false; const msg = kind === 'repair' ? view()?.setRepair(replayT, repairCfg) : view()?.setReplay(replayT, replayCfg); if ($('replayNote')) $('replayNote').textContent = msg || ''; };
  const stepStage = dir => {
    stopReplay(false);
    const cfg = replayKind === 'repair' ? repairCfg : replayCfg, st = cfg?.stages;
    if (!st?.length) return;
    const stops = [0, ...st.map(s => (s[0] + s[1]) / 2), 1];
    let idx = stops.findIndex(v => v >= replayT - 0.005);
    if (idx < 0) idx = stops.length - 1;
    const next = dir > 0 ? Math.min(stops.length - 1, Math.abs(stops[idx] - replayT) < 0.01 ? idx + 1 : idx) : Math.max(0, idx - 1);
    load(() => setReplayAt(stops[next], replayKind));
  };
  const runSim = (kind, baseMs) => {
    if (replayRaf && replayKind === kind) return stopReplay(false);
    stopReplay(false);
    load(() => {
      let last = performance.now();
      if (replayKind !== kind || replayT >= .99) replayT = 0;
      replayKind = kind;
      const btn = $(kind === 'repair' ? 'playRepair' : 'playReplay');
      if (btn) btn.textContent = '❚❚ Pause';
      const tick = now => { const dt = Math.min(100, now - last); last = now; const t = Math.min(1, replayT + (dt * replaySpeed) / baseMs); setReplayAt(t, kind); if (t < 1) replayRaf = requestAnimationFrame(tick); else stopReplay(false); };
      replayRaf = requestAnimationFrame(tick);
    });
  };

  if ($('playReplay')) $('playReplay').onclick = () => runSim('impact', 4500);
  if ($('playRepair')) $('playRepair').onclick = () => runSim('repair', 20000);
  if ($('prevStage')) $('prevStage').onclick = () => stepStage(-1);
  if ($('nextStage')) $('nextStage').onclick = () => stepStage(1);
  if ($('speedBtn')) $('speedBtn').onclick = () => { replaySpeed = speeds[(speeds.indexOf(replaySpeed) + 1) % speeds.length]; $('speedBtn').textContent = replaySpeed + '×'; };
  if ($('exitReplay')) $('exitReplay').onclick = () => { stopReplay(true); view()?.refresh(); end(); };
  if ($('scrub')) $('scrub').oninput = e => { stopReplay(false); const v = +e.target.value / 100; load(() => setReplayAt(v, replayKind)); };
  return { stop: stopReplay, running: () => !!replayRaf, active: () => replayActive };
}
