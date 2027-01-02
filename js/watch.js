// Plays a whole job on the 3D view: each step that moves something, one after the other, on its own.
// `steps`: of the job, `show(i)`: opens step i, `end()`: after the last one.
const LASTS = { pull: 4.3, turn: 3.7, fit: 3.3, swing: 3.2, slide: 3.2 };         // seconds until a step has shown what it does
const shows = s => !!(s.motion || s.pose);
export const canWatch = steps => steps.filter(shows).length > 2;
export function watcher() {
  let timer = 0;
  const stop = () => { clearTimeout(timer); timer = 0; };
  const following = (steps, at) => steps.findIndex((s, i) => i > at && shows(s));
  return {
    stop, first: steps => steps.findIndex(shows),
    // the step is on screen: go on when its motion is done
    after(steps, at, show, end) { stop(); timer = setTimeout(() => { const to = following(steps, at); if (to < 0) end(); else show(to); }, 1000 * (.5 + (LASTS[steps[at].motion?.kind] || 3))); },
    skip(steps, at, show, end) { stop(); const to = following(steps, at); if (to < 0) end(); else show(to); },
  };
}
