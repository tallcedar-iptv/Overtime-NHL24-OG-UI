// Setup's notes as popups behind a "?", in headless Edge against the made-up app of tools/screenshot_app.py.
// Run by test_setting_popups.py. argv: <debug port> <app url>.
const [, , dbg, url] = process.argv;
const page = (await (await fetch(`http://127.0.0.1:${dbg}/json`)).json()).filter((x) => x.type === 'page')[0];
const ws = new WebSocket(page.webSocketDebuggerUrl);
await new Promise((r) => { ws.onopen = r; });
let n = 0, bad = 0;
const waiting = new Map();
ws.addEventListener('message', (e) => {
  const m = JSON.parse(e.data);
  if (m.id) { waiting.get(m.id)?.(m.result || m.error); waiting.delete(m.id); }
  if (m.method === 'Runtime.exceptionThrown') { bad++; console.log('PAGE ERROR', m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text); }
});
const send = (method, params = {}) => new Promise((r) => { const id = ++n; waiting.set(id, r); ws.send(JSON.stringify({ id, method, params })); });
const js = async (e) => {
  const r = await send('Runtime.evaluate', { expression: e, awaitPromise: true, returnByValue: true });
  if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text);
  return r.result?.value;
};
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const failures = [];
const check = (ok, why) => { if (!ok) failures.push(why); };
const until = async (expr) => {
  for (let i = 0; i < 150; i++) { if (await js(expr)) return; await wait(150); }
  throw new Error('Timed out: ' + expr);
};

await send('Page.enable');
await send('Runtime.enable');
await send('Emulation.setDeviceMetricsOverride', { width: 1440, height: 900, deviceScaleFactor: 1, mobile: false });
await send('Emulation.setFocusEmulationEnabled', { enabled: true });
await send('Page.navigate', { url });
await until('!!document.querySelector(".tabset [role=tab]")');
await js(`[...document.querySelectorAll('.tabset [role=tab]')].find((x) => x.textContent.trim() === 'Setup').click(); 1`);
await until('!!window.OT?.state.slices.setup?.card && !!document.querySelector(".su-boost")');
await wait(800);

// a card with every note on it, one of them about a problem
const NOTES = {
  'Frame rate': 'NHL 24 is made for 60: a higher limit gives rougher dips.',
  'Cutscenes and menus': 'At your limit of 90, these run at 45.',
  'Render resolution': '1080p, the size the game draws at by itself.',
  'Experimental frame generation': 'Once off, it cannot be switched on again. Missing beside nhl24.exe: sl.common.dll.',
};
const put = (on) => js(`(() => { const s = window.OT.state.slices.setup;
  const card = { ...s.card, fps: 90, rates: [{ value: 60, label: '60 FPS' }, { value: 90, label: '90 FPS' }],
    fps_note: ${JSON.stringify(NOTES['Frame rate'])}, cutscenes: true,
    cutscene_choices: [{ value: true, label: 'Full speed' }, { value: false, label: 'Half the limit (45)' }],
    cutscene_note: ${JSON.stringify(NOTES['Cutscenes and menus'])} };
  delete card.frame_gen;
  if (${on}) Object.assign(card, { frame_gen: true, frame_gen_why: 'Missing beside nhl24.exe: sl.common.dll',
    frame_gen_note: ${JSON.stringify(NOTES['Experimental frame generation'])} });
  const render = { value: 'auto', drawn: '1920 x 1080', weaker: false, note: ${JSON.stringify(NOTES['Render resolution'])},
    options: [{ value: 'auto', label: 'Automatic' }, { value: '1920x1080', label: '1080p' }] };
  window.OT.receive({ slices: { setup: { ...s, card, render, running: false, busy: false } } }); return 1; })()`);
await js(`(() => {
  window.__norm = (s) => String(s || '').replace(/\\s+/g, ' ').trim();
  window.__row = (label) => [...document.querySelectorAll('.su-boost .su-res')].find((r) =>
    window.__norm(r.querySelector('.su-st')?.firstChild?.textContent) === label);
  window.__tip = () => window.__norm(document.querySelector('[role=tooltip]')?.textContent);
  return 1; })()`);

await put(false);
await wait(400);
check(await js(`!window.__row('Experimental frame generation')`), 'frame generation shows while it is off');
await put(true);
await wait(400);

for (const [label, note] of Object.entries(NOTES)) {
  const dot = `window.__row(${JSON.stringify(label)})?.querySelector('.info-dot')`;
  check(await js(`!!(${dot})`), `${label}: no "?"`);
  if (!(await js(`!!(${dot})`))) continue;
  check(!(await js(`window.__norm(document.querySelector('.su-boost').innerText)`)).includes(note), `${label}: the note is on the page`);
  const warn = label === 'Experimental frame generation';
  check((await js(`(${dot}).querySelector('.info-mark')?.textContent || ''`)) === (warn ? '!' : ''), `${label}: the "!" mark is wrong`);
  // keyboard
  await js(`(${dot}).focus(); 1`);
  await wait(250);
  check((await js('window.__tip()')).includes(note), `${label}: the keyboard does not open its note`);
  await js(`(${dot}).blur(); 1`);
  await wait(400);
  check((await js('window.__tip()')) === '', `${label}: the note stays open`);
  // mouse
  const at = await js(`(() => { const d = ${dot}; d.scrollIntoView({ block: 'center' }); const r = d.getBoundingClientRect();
    return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; })()`);
  await wait(200);
  await send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: at.x, y: at.y });
  await wait(300);
  check((await js('window.__tip()')).includes(note), `${label}: the mouse does not open its note`);
  await send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: 3, y: 3 });
  await wait(500);
}
const cuts = await js(`[...(window.__row('Cutscenes and menus')?.querySelectorAll('.seg button') || [])].map((b) => b.textContent.trim())`);
check(cuts.join() === 'Full speed,Half the limit (45)', `cutscene choices: ${cuts}`);
check(await js(`!window.__row('Experimental frame generation').querySelector('input, button.switch, [role=switch]')?.disabled`), 'frame generation cannot be switched off');
// the card's own "?" says nothing of the size that is gone
await js(`document.querySelector('.su-boost .card-head .info-dot').focus(); 1`);
await wait(300);
const help = await js('window.__tip()');
check(help.includes('Cutscenes and menus') && !help.includes('720p'), `the card's help: ${help.slice(0, 300)}`);
check(!bad, 'the page raised errors');
console.log(failures.length ? 'FAILED\n' + failures.join('\n') : 'POPUPS OK');
ws.close();
process.exit(failures.length ? 1 : 0);
