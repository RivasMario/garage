import jacking from './jacking/checks.js';
import spare from './spare/checks.js';
import pedals from './pedals/checks.js';
import speakers from './speakers/checks.js';
import conlock from './conlock/checks.js';
import vents from './vents/checks.js';
import dash from './dash/checks.js';
import mirrors from './mirrors/checks.js';
import locks from './locks/checks.js';
import windows from './windows/checks.js';
// Jobs that start with checks: one question at a time, and each answer leads to the next check or to an end.
// steps: a check { part, do, specs, stuck, view, seeThrough, ask, answers: [[text, id]] }, or work on the way { run: procedure, to: id }.
// ends: a cause with its fix { name, why, part, parts, procedures, after: { ask, no } or then: id }, a good end { ok: true }, and `none`.
// undo: which procedure puts back what a `run` took off.
import mods from './mods.js';
export default {
  ...windows,
  ...locks,
  ...mirrors,
  ...mods('checks'),
  ...dash,
  ...vents,
  ...conlock,
  ...speakers,
  ...pedals,
  ...jacking,
  ...spare,
};
