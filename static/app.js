(() => {
const view = document.getElementById('view');
const nav = document.getElementById('nav');
const warn = document.getElementById('warn');
const GAPS = [1, 3, 7, 21];          // dias até rever, por cada acerto seguido
const LANG = { dax: 'DAX', m: 'Power Query M' };
let commands = [], byQ = {}, state = { answers: [], tests: [] };
let quiz = null;
const ui = { lang: 'dax', search: '', testLang: 'all', testN: 20 };

const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const day = (d = new Date()) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
const addDays = (s, n) => { const [y, m, d] = s.split('-').map(Number); return day(new Date(y, m - 1, d + n)); };
const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 10);
const shuffle = a => { a = [...a]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const pct = (a, b) => b ? Math.round(100 * a / b) : 0;

/* ---------- gravação com fila, para não perder respostas sem rede ---------- */
const QKEY = 'estudo-fila';
const readQueue = () => { try { return JSON.parse(localStorage.getItem(QKEY)) || []; } catch { return []; } };
const writeQueue = q => { try { localStorage.setItem(QKEY, JSON.stringify(q)); } catch {} };
let memQueue = readQueue(), flushing = false;
async function flush() {
  if (flushing) return;
  flushing = true;
  while (memQueue.length) {
    const { url, data } = memQueue[0];
    let r;
    try { r = await fetch(window.BASE + url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data) }); }
    catch { break; }
    if (!r.ok && r.status !== 400) break;
    memQueue.shift(); writeQueue(memQueue);
  }
  flushing = false;
  warn.hidden = !memQueue.length;
  warn.textContent = 'Sem ligação. As respostas ficam guardadas e são enviadas depois.';
}
function save(url, data) { memQueue.push({ url, data }); writeQueue(memQueue); flush(); }
window.addEventListener('online', flush);

/* ---------- cálculo do progresso ---------- */
function progress() {
  const p = {};
  for (const a of state.answers) {
    const s = p[a.qid] || (p[a.qid] = { box: 0, last: false, due: a.day });
    s.last = !!a.correct;
    if (!a.correct) { s.box = 0; s.due = a.day; }
    else if (s.box === 0 || a.day >= s.due) {   // repetir no mesmo dia não adianta o nível
      s.box = Math.min(s.box + 1, GAPS.length); s.due = addDays(a.day, GAPS[s.box - 1]);
    }
  }
  return p;
}
const mastery = (cmds, p) => { const qs = cmds.flatMap(c => c.questions); return pct(qs.filter(q => p[q.id]?.last).length, qs.length); };
const wrong = p => Object.keys(p).filter(id => !p[id].last && byQ[id]);
function streak() {
  const days = new Set(state.answers.map(a => a.day));
  let d = day(), n = 0;
  if (!days.has(d)) d = addDays(d, -1);
  while (days.has(d)) { n++; d = addDays(d, -1); }
  return n;
}
function dailyQuestions() {
  const p = progress(), today = day(), all = Object.values(byQ);
  const errors = shuffle(wrong(p)).slice(0, 4).map(id => byQ[id]);
  const review = shuffle(all.filter(x => p[x.q.id]?.last && p[x.q.id].due <= today)).slice(0, 2);
  const picked = [...errors, ...review];
  // matéria nova: comandos menos vistos primeiro, a alternar DAX e M
  const seen = c => c.questions.filter(q => p[q.id]).length;
  const queues = ['dax', 'm'].map(l => shuffle(commands.filter(c => c.lang === l))
    .sort((a, b) => seen(a) - seen(b))
    .map(c => c.questions.filter(q => !p[q.id])).filter(a => a.length));
  for (let i = 0; picked.length < 8 && queues.some(x => x.length); i++) {
    const q = queues[i % 2].shift();
    if (q) picked.push(byQ[shuffle(q)[0].id]);
  }
  const have = new Set(picked.map(x => x.q.id));
  for (const x of shuffle(all)) { if (picked.length >= 8) break; if (!have.has(x.q.id)) picked.push(x); }
  return shuffle(picked);
}
function mixedQuestions(lang, n) {
  // no máximo uma pergunta por comando em cada volta, para variar
  const groups = shuffle(commands.filter(c => lang === 'all' || c.lang === lang)).map(c => shuffle(c.questions));
  const out = [];
  for (let i = 0; out.length < n && groups.some(g => g[i]); i++)
    for (const g of groups) if (g[i] && out.length < n) out.push(byQ[g[i].id]);
  return shuffle(out);
}

/* ---------- ecrãs ---------- */
const bar = v => `<div class="bar"><b style="width:${v}%"></b></div>`;
const meter = (label, v, href) => `<a class="row" href="${href}"><div class="sp"><b>${esc(label)}</b><span class="mut">${v}%</span></div>${bar(v)}</a>`;
const seg = (key, options) => `<div class="seg">${options.map(([v, t]) => `<button data-set="${key}" data-val="${v}" class="${String(ui[key]) === String(v) ? 'on' : ''}">${t}</button>`).join('')}</div>`;
const code = s => s ? `<pre>${esc(s)}</pre>` : '';
const table = t => t?.cols?.length ? `<div class="scroll"><table><tr>${t.cols.map(c => `<th>${esc(c)}</th>`).join('')}</tr>${t.rows.map(r => `<tr>${r.map(v => `<td>${esc(v === null ? 'null' : typeof v === 'number' ? v.toLocaleString('pt-PT') : v)}</td>`).join('')}</tr>`).join('')}</table></div>` : '';

function home() {
  const p = progress(), n = streak(), errs = wrong(p).length;
  const fresh = !state.tests.some(t => t.kind === 'diagnostico');
  const done = state.tests.some(t => t.kind === 'treino' && t.day === day());
  view.innerHTML = `<div class="sp"><h1>Olá, Paulo</h1>${n ? `<span class="streak"><i class="ph-fill ph-fire"></i> ${n} ${n === 1 ? 'dia' : 'dias'}</span>` : ''}</div>
  <div class="box"><div class="big">Treino de hoje</div><div class="mut">${done ? 'Já fizeste o treino de hoje. Podes repetir.' : '8 perguntas, cerca de 6 min'}</div><button class="btn" data-start="treino">Começar</button></div>
  ${fresh ? `<div class="box"><b>Teste de diagnóstico</b><div class="mut">20 perguntas para saberes de onde partes.</div><button class="btn alt" data-start="diagnostico">Fazer diagnóstico</button></div>` : ''}
  <div style="margin-top:12px">${meter('DAX', mastery(commands.filter(c => c.lang === 'dax'), p), '#/fichas/dax')}${meter('Power Query M', mastery(commands.filter(c => c.lang === 'm'), p), '#/fichas/m')}</div>
  ${errs ? `<button class="btn alt" data-start="erros">Rever os meus erros (${errs})</button>` : ''}
  <a class="btn alt" href="#/fichas">Procurar comando</a>`;
}

function cards() {
  view.innerHTML = `<h1>Fichas</h1>${seg('lang', [['dax', 'DAX'], ['m', 'Power Query M']])}
  <input type="search" id="search" placeholder="Procurar comando ou tema" aria-label="Procurar" value="${esc(ui.search)}"><div id="list"></div>`;
  cardList();
}
function cardList() {
  const p = progress(), s = ui.search.trim().toLowerCase();
  // com pesquisa, procura nas duas linguagens
  const found = commands.filter(c => s ? `${c.name} ${c.theme} ${c.summary}`.toLowerCase().includes(s) : c.lang === ui.lang);
  const themes = [...new Set(found.map(c => c.theme))];
  document.getElementById('list').innerHTML = themes.map(t => `<h3>${esc(t)}</h3>` +
    found.filter(c => c.theme === t).map(c => `<a class="row" href="#/ficha/${esc(c.id)}"><div class="sp"><b>${esc(c.name)}</b><span class="mut">${mastery([c], p)}%</span></div><div class="mut">${esc(c.summary)}</div></a>`).join('')).join('') || '<p class="mut" style="margin-top:20px">Nenhum comando encontrado.</p>';
}

function card(id) {
  const c = commands.find(x => x.id === id);
  if (!c) { location.hash = '#/fichas'; return; }
  view.innerHTML = `<a class="back" href="#/fichas" aria-label="Voltar"><i class="ph ph-arrow-left"></i></a>
  <h1>${esc(c.name)}</h1><div class="mut">${LANG[c.lang]}, ${esc(c.theme)}</div><p style="margin-top:8px">${esc(c.summary)}</p>
  <h3>Sintaxe</h3>${code(c.syntax)}<h3>Exemplo</h3>${code(c.example)}
  <h3>Dados</h3>${table(c.input)}<h3>Resultado</h3>${table(c.result)}
  <h3>Quando usar</h3><p>${esc(c.use)}</p><h3>Erro típico</h3><p>${esc(c.pitfall)}</p>
  <button class="btn" data-start="comando" data-id="${esc(c.id)}">Testar este comando</button>`;
}

function tests() {
  const last = state.tests.slice(-5).reverse();
  view.innerHTML = `<h1>Teste misto</h1><div class="mut">Perguntas de todos os comandos, baralhadas.</div>
  <h3>Linguagem</h3>${seg('testLang', [['dax', 'DAX'], ['m', 'M'], ['all', 'Ambas']])}
  <h3>Perguntas</h3>${seg('testN', [[10, '10'], [20, '20'], [30, '30']])}
  <button class="btn" data-start="misto">Começar teste</button>
  <h3>Últimos resultados</h3>${last.map(resultRow).join('') || '<p class="mut">Ainda não fizeste nenhum teste.</p>'}`;
}
const KIND = { treino: 'Treino', misto: 'Teste misto', comando: 'Teste de comando', diagnostico: 'Diagnóstico' };
const resultRow = t => `<div class="row sp"><span>${KIND[t.kind]}<br><span class="mut">${t.day.split('-').reverse().join('/')}, ${t.correct} de ${t.total}</span></span><b>${pct(t.correct, t.total)}%</b></div>`;

function stats() {
  const p = progress(), answered = state.answers.length, right = state.answers.filter(a => a.correct).length;
  view.innerHTML = `<h1>Progresso</h1>
  <p class="mut">${answered} respostas, ${pct(right, answered)}% certas. Domínio é a parte das perguntas cuja última resposta acertaste.</p>
  ${['dax', 'm'].map(l => `<h2>${LANG[l]}: ${mastery(commands.filter(c => c.lang === l), p)}%</h2>` +
    commands.filter(c => c.lang === l).map(c => meter(c.name, mastery([c], p), `#/ficha/${esc(c.id)}`)).join('')).join('')}
  <h3>Histórico de testes</h3>${state.tests.slice(-20).reverse().map(resultRow).join('') || '<p class="mut">Sem testes ainda.</p>'}`;
}

/* ---------- testes ---------- */
function start(kind, id) {
  let items, label = kind;
  if (kind === 'treino') items = dailyQuestions();
  else if (kind === 'misto') items = mixedQuestions(ui.testLang, ui.testN);
  else if (kind === 'diagnostico') items = shuffle([...mixedQuestions('dax', 10), ...mixedQuestions('m', 10)]);
  else if (kind === 'erros') { items = shuffle(wrong(progress())).slice(0, 10).map(i => byQ[i]); label = 'treino'; }
  else items = shuffle(commands.find(c => c.id === id).questions).map(q => byQ[q.id]);
  if (!items.length) return;
  quiz = {
    kind: kind === 'erros' ? null : label, i: 0, log: [], from: location.hash || '#/',
    items: items.map(x => ({ ...x, order: shuffle(x.q.options.map((_, i) => i)), picked: null })),
  };
  if (location.hash === '#/teste') route(); else location.hash = '#/teste';
}
function question() {
  if (!quiz) { location.hash = '#/testes'; return; }
  if (quiz.i >= quiz.items.length) return result();
  const it = quiz.items[quiz.i], { q, c } = it, done = it.picked !== null;
  const n = quiz.items.length;
  view.innerHTML = `<div class="sp"><a class="back" href="${esc(quiz.from)}" aria-label="Sair do teste"><i class="ph ph-x"></i></a><b class="mut">${quiz.i + 1} de ${n}</b></div>
  ${bar(pct(quiz.i + (done ? 1 : 0), n))}
  <div class="mut" style="margin-top:14px">${LANG[c.lang]}</div><h2 style="margin-top:2px">${esc(q.q)}</h2>${code(q.code)}
  ${it.order.map(i => {
    const cls = done && i === q.answer ? 'ok' : done && i === it.picked ? 'no' : '';
    const icon = cls === 'ok' ? '<i class="ph-fill ph-check-circle"></i>' : cls === 'no' ? '<i class="ph-fill ph-x-circle"></i>' : '';
    return `<button class="opt ${cls}" data-pick="${i}" ${done ? 'disabled' : ''}><span>${esc(q.options[i])}</span>${icon}</button>`;
  }).join('')}
  ${done ? `<div class="box" role="status"><b>${it.picked === q.answer ? 'Certo.' : 'Errado.'}</b> ${esc(q.why)}<br><a class="mut" style="text-decoration:underline" href="#/ficha/${esc(c.id)}">Ver ficha de ${esc(c.name)}</a></div>
  <button class="btn" data-next>${quiz.i + 1 === n ? 'Ver resultado' : 'Seguinte'}</button>` : ''}`;
}
function pick(i) {
  const it = quiz.items[quiz.i];
  if (it.picked !== null) return;
  it.picked = i;
  const a = { uid: uid(), qid: it.q.id, correct: i === it.q.answer, day: day(), ts: Date.now() };
  state.answers.push(a); save('/api/answers', a);
  question();
  document.querySelector('[data-next]').scrollIntoView({ block: 'nearest' });
}
function result() {
  const n = quiz.items.length, ok = quiz.items.filter(x => x.picked === x.q.answer).length;
  if (!quiz.saved && quiz.kind) {
    const t = { uid: uid(), kind: quiz.kind, total: n, correct: ok, day: day(), ts: Date.now() };
    state.tests.push(t); save('/api/tests', t);
  }
  quiz.saved = true;
  const themes = {};
  for (const { c, q, picked } of quiz.items) {
    const t = themes[`${LANG[c.lang]}: ${c.theme}`] ||= { n: 0, ok: 0 };
    t.n++; if (picked === q.answer) t.ok++;
  }
  const review = [...new Map(quiz.items.filter(x => x.picked !== x.q.answer).map(x => [x.c.id, x.c])).values()];
  view.innerHTML = `<h1>${pct(ok, n)}%</h1><p class="mut">${ok} certas em ${n}</p>
  <h3>Por tema</h3>${Object.entries(themes).map(([k, v]) => `<div class="row"><div class="sp"><b>${esc(k)}</b><span class="mut">${v.ok} de ${v.n}</span></div>${bar(pct(v.ok, v.n))}</div>`).join('')}
  ${review.length ? `<h3>A rever</h3>${review.map(c => `<a class="row sp" href="#/ficha/${esc(c.id)}"><b>${esc(c.name)}</b><i class="ph ph-caret-right"></i></a>`).join('')}` : ''}
  <a class="btn" href="#/">Voltar ao início</a>`;
}

/* ---------- navegação ---------- */
const TABS = [['', 'house', 'Início'], ['fichas', 'book-open', 'Fichas'], ['testes', 'exam', 'Testes'], ['progresso', 'chart-bar', 'Progresso']];
function route() {
  const [name = '', arg] = location.hash.replace(/^#\//, '').split('/');
  if (name === 'fichas' && LANG[arg]) { ui.lang = arg; ui.search = ''; }
  const tab = name === 'ficha' ? 'fichas' : name === 'teste' ? 'testes' : name;
  nav.hidden = name === 'teste';
  nav.innerHTML = TABS.map(([h, icon, t]) => `<a href="#/${h}" class="${tab === h ? 'on' : ''}"><i class="${tab === h ? 'ph-fill' : 'ph'} ph-${icon}"></i>${t}</a>`).join('');
  ({ '': home, fichas: cards, ficha: () => card(arg), testes: tests, teste: question, progresso: stats }[name] || home)();
}
view.addEventListener('click', e => {
  const el = e.target.closest('[data-start],[data-set],[data-pick],[data-next]');
  if (!el) return;
  const d = el.dataset;
  if (d.start) start(d.start, d.id);
  else if (d.set) { ui[d.set] = d.set === 'testN' ? +d.val : d.val; if (d.set === 'lang') ui.search = ''; route(); }
  else if (d.pick !== undefined) pick(+d.pick);
  else { quiz.i++; question(); window.scrollTo(0, 0); }
});
view.addEventListener('input', e => { if (e.target.id === 'search') { ui.search = e.target.value; cardList(); } });
window.addEventListener('hashchange', () => { route(); window.scrollTo(0, 0); });

async function load() {
  try {
    const get = async u => { const r = await fetch(window.BASE + u, { cache: 'no-store' }); if (!r.ok) throw new Error(r.status); return r.json(); };
    await flush();
    [commands, state] = await Promise.all([get('/api/content'), get('/api/state')]);
    for (const a of memQueue) if (a.url === '/api/answers' && !state.answers.some(x => x.uid === a.data.uid)) state.answers.push(a.data);
    for (const c of commands) for (const q of c.questions) byQ[q.id] = { q, c };
    route();
  } catch {
    view.innerHTML = '<p>Não consegui carregar a app.</p><button class="btn" onclick="location.reload()">Tentar de novo</button>';
  }
}
load();
})();
