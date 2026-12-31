# Reference file: `tool/work_board.dart`

Write the fenced block below to `tool/work_board.dart` in the destination project, exactly as it is: no
reformatting, the same line endings (LF) and one final newline. Before any edit, its SHA-256
must be:

`c3a9a0e21485b25a4ef3c24cd82974e972473985d704c6c47795c73632cbb976`

When to write it and which edits are allowed afterwards: [INDEX.md](INDEX.md).

````dart
// The dashboard page that tool/work.dart fills with data. One self-contained, read-only HTML file: it
// loads nothing from the network, and all project text is rendered as text, never as markup.

const boardPage = r'''
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
<title>Tracked work</title>
<style>
:root {
  --ground: #f3f6fa; --sheet: #ffffff; --ink: #14213d; --quiet: #54617a; --rule: #d5dce8;
  --passed: #1c7556; --passed-soft: #d9efe6; --you: #9a5200; --you-soft: #ffecd1; --agent: #2a56c6;
  --agent-soft: #e0e9ff; --bad: #b3261e; --bad-soft: #fde4e1; --add: #e3f4ec; --del: #fdebe9;
  --s1: 4px; --s2: 8px; --s3: 16px; --s4: 24px; --s5: 40px;
  --text: "Avenir Next", "Segoe UI Variable Text", "Segoe UI", Ubuntu, system-ui, sans-serif;
  --code: ui-monospace, "SF Mono", "Cascadia Code", Consolas, monospace;
}
@media (prefers-color-scheme: dark) {
  :root {
    --ground: #131c30; --sheet: #1b2640; --ink: #e8edf7; --quiet: #a9b5cc; --rule: #33415f;
    --passed: #6fd0aa; --passed-soft: #1d4a3d; --you: #ffc069; --you-soft: #4d3512; --agent: #9db8ff;
    --agent-soft: #263a70; --bad: #ff9d94; --bad-soft: #542723; --add: #17402f; --del: #4a2524;
  }
}
* { box-sizing: border-box; }
body { margin: 0; background: var(--ground); color: var(--ink); font: 16px/1.5 var(--text); }
main, header { max-width: 1200px; margin: 0 auto; padding: 0 var(--s4); }
header { padding-top: var(--s4); padding-bottom: var(--s3); display: flex; flex-wrap: wrap; gap: var(--s1) var(--s4); align-items: baseline; }
header a { color: inherit; text-decoration: none; font-weight: 700; font-size: 20px; }
header p { margin: 0; color: var(--quiet); font-size: 14px; }
h1 { font-size: 30px; line-height: 1.2; margin: 0 0 var(--s2); text-wrap: balance; overflow-wrap: anywhere; }
h2 { font-size: 20px; line-height: 1.3; margin: var(--s5) 0 var(--s3); }
h3 { font-size: 16px; margin: var(--s4) 0 var(--s2); }
p { margin: 0 0 var(--s2); }
a { color: var(--agent); }
:focus-visible { outline: 3px solid var(--agent); outline-offset: 2px; border-radius: 4px; }
code, pre, .mono { font-family: var(--code); font-size: .875em; }
.quiet { color: var(--quiet); }
.small { font-size: 14px; }
.you { color: var(--you); } .agent { color: var(--agent); } .bad { color: var(--bad); } .passed { color: var(--passed); }

.filters { display: flex; flex-wrap: wrap; gap: var(--s3); margin: 0 0 var(--s3); align-items: end; }
.filters label { display: grid; gap: var(--s1); font-size: 14px; color: var(--quiet); }
.filters label:first-child { flex: 1 1 240px; }
input, select { font: inherit; color: var(--ink); background: var(--sheet); border: 1px solid var(--quiet); border-radius: 6px; padding: 0 var(--s2); height: 44px; width: 100%; }

/* The track: every item on one shared axis of stages, with a gate wherever a person signs. */
.tracks { background: var(--sheet); border: 1px solid var(--rule); border-radius: 10px; }
.row, .axis { display: grid; grid-template-columns: minmax(220px, 2fr) minmax(420px, 3fr); gap: var(--s4); padding: var(--s3); align-items: center; }
.axis { font-size: 14px; color: var(--quiet); padding-bottom: var(--s2); border-bottom: 1px solid var(--rule); }
.axis div:last-child, .track { display: grid; grid-template-columns: repeat(6, 1fr); }
.row { color: inherit; text-decoration: none; }
.row + .row { border-top: 1px solid var(--rule); }
.row:hover .name { text-decoration: underline; }
.row > * { min-width: 0; }
.name { font-weight: 600; overflow-wrap: anywhere; }
.track { position: relative; margin: 0; padding: 0; list-style: none; }
.track li { position: relative; height: 14px; background: var(--ground); border-block: 1px solid var(--rule); }
.track li:first-child { border-left: 1px solid var(--rule); border-radius: 7px 0 0 7px; }
.track li:last-child { border-right: 1px solid var(--rule); border-radius: 0 7px 7px 0; }
.track .past { background: var(--passed); border-color: var(--passed); }
.track .now-you { background: var(--you); border-color: var(--you); }
.track .now-agent { background: var(--agent); border-color: var(--agent); }
.track .stopped { background: var(--bad); border-color: var(--bad); }
.track .gate::after { content: ""; position: absolute; right: -2px; top: -6px; width: 4px; height: 24px; border-radius: 2px; background: var(--quiet); z-index: 1; }
.track .signed::after { background: var(--passed); }
.after-track { display: flex; justify-content: space-between; gap: var(--s3); margin-top: var(--s2); font-size: 14px; }
.wide .track li { height: 18px; }
.wide .stage-names { display: grid; grid-template-columns: repeat(6, 1fr); margin-top: var(--s3); font-size: 14px; }
.stage-names span { padding-right: var(--s2); }

.next { padding: var(--s3); border-radius: 10px; margin: var(--s4) 0; font-weight: 600; }
.next.you { background: var(--you-soft); } .next.agent { background: var(--agent-soft); } .next.bad { background: var(--bad-soft); }
.next ul { margin: var(--s2) 0 0; padding-left: 20px; font-weight: 400; }
section > :first-child { margin-top: var(--s4); }
nav.tabs { display: flex; flex-wrap: wrap; gap: 0 var(--s4); border-bottom: 1px solid var(--rule); margin-top: var(--s4); }
nav.tabs a { color: var(--quiet); text-decoration: none; padding: 10px 0; min-height: 44px; border-bottom: 3px solid transparent; }
nav.tabs a[aria-current] { color: var(--ink); font-weight: 600; border-color: var(--ink); }
dl { display: grid; grid-template-columns: max-content 1fr; gap: var(--s2) var(--s4); margin: 0; }
dt { color: var(--quiet); } dd { margin: 0; overflow-wrap: anywhere; min-width: 0; }
.scroll { overflow-x: auto; }
table { border-collapse: collapse; width: 100%; background: var(--sheet); }
th, td { text-align: left; vertical-align: top; padding: var(--s2) var(--s3); border: 1px solid var(--rule); }
th { font-weight: 600; font-size: 14px; }
.doc { max-width: 76ch; margin-top: var(--s4); overflow-wrap: anywhere; }
.doc li { margin-bottom: var(--s1); }
.doc pre, details pre { overflow-x: auto; background: var(--sheet); border: 1px solid var(--rule); border-radius: 6px; padding: var(--s3); margin: var(--s2) 0; }
details { border-top: 1px solid var(--rule); }
summary { padding: 10px 0; min-height: 44px; cursor: pointer; overflow-wrap: anywhere; }
.diff span { display: block; min-height: 1.4em; white-space: pre; }
.diff .a { background: var(--add); } .diff .d { background: var(--del); } .diff .h { color: var(--quiet); }
ol.log { list-style: none; padding: 0; margin: var(--s4) 0 0; }
ol.log li { display: grid; grid-template-columns: 170px 1fr; gap: var(--s1) var(--s4); padding: var(--s2) 0; border-top: 1px solid var(--rule); }
ol.log div { min-width: 0; overflow-wrap: anywhere; }
.empty { padding: var(--s5) var(--s3); text-align: center; }
footer { height: var(--s5); }
@media (max-width: 760px) {
  main, header { padding-left: var(--s3); padding-right: var(--s3); }
  .axis { display: none; }
  .row { grid-template-columns: minmax(0, 1fr); gap: var(--s2); }
  h1 { font-size: 25px; }
  .wide .stage-names { display: none; }
  dl { grid-template-columns: minmax(0, 1fr); gap: 0; } dd { margin-bottom: var(--s3); }
  ol.log li { grid-template-columns: minmax(0, 1fr); }
}
</style>
</head>
<body>
<header><a href="#" id="home"></a><p id="stamp"></p></header>
<main id="main" tabindex="-1"></main>
<footer></footer>
<noscript>This page needs JavaScript to show the work items.</noscript>
<script type="application/json" id="data">{}</script>
<script>
'use strict';
const data = JSON.parse(document.getElementById('data').textContent);
const main = document.getElementById('main');
const stages = ['intent', 'plan', 'build', 'review', 'done', 'released'];
const stageNames = {intent: 'Intent', plan: 'Plan', build: 'Build', review: 'Your review', done: 'Done', released: 'Released', cancelled: 'Cancelled'};
const gateOf = {intent: 'approved-intent', plan: 'approved-plan', review: 'approved-result'};
const eventNames = {
  created: 'Created', 'approved-intent': 'Intent approved', 'approved-plan': 'Plan approved', 'approved-result': 'Result approved',
  stage: 'Stage changed', set: 'Details updated', task: 'Task', fix: 'Fix', change: 'Change requested', test: 'Test run',
  proof: 'Proof', review: 'Architect review', question: 'Question', ticket: 'Ticket', note: 'Note'};
const filters = {text: '', owner: '', lane: ''};

function el(tag, attrs, ...children) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs || {})) if (value !== null && value !== undefined && value !== false) node.setAttribute(key, value);
  node.append(...children.flat(Infinity).filter(c => c !== null && c !== undefined && c !== ''));
  return node;
}
const when = iso => {
  const date = new Date(iso);
  return isNaN(date) ? iso : date.toLocaleString(undefined, {dateStyle: 'medium', timeStyle: 'short'});
};
const web = (url, text) => /^https?:\/\//.test(url || '') ? el('a', {href: url, rel: 'noreferrer', target: '_blank'}, text || url) : (text || url || '');
const plural = (n, word) => n + ' ' + word + (n === 1 ? '' : 's');
const waiting = item => item.next.user && !['released', 'cancelled'].includes(item.stage);

function track(item) {
  const at = stages.indexOf(item.stage);
  const cancelled = item.stage === 'cancelled';
  const label = cancelled ? 'Cancelled' : 'Stage ' + (at + 1) + ' of 6, ' + stageNames[item.stage];
  const cells = stages.map((stage, i) => {
    let state = '';
    if (cancelled) state = '';
    else if (i < at || item.stage === 'released') state = 'past';
    else if (i === at) state = item.blocked ? 'stopped' : item.next.user ? 'now-you' : 'now-agent';
    if (item.lane === 'quick' && stage === 'intent') return el('li', {});
    const signed = gateOf[stage] && i < at;
    return el('li', {class: state + (gateOf[stage] ? ' gate' : '') + (signed ? ' signed' : '')});
  });
  return el('ol', {class: 'track', role: 'img', 'aria-label': label}, cells);
}

function row(item) {
  const who = waiting(item) ? el('span', {class: item.blocked ? 'bad' : 'you'}, item.next.text)
    : el('span', {class: 'quiet'}, item.stage === 'cancelled' ? 'Cancelled' : item.next.text);
  return el('a', {class: 'row', href: '#' + encodeURIComponent(item.id)},
    el('div', {}, el('div', {class: 'name'}, item.title),
      el('div', {class: 'quiet small'}, (item.ticket ? item.ticket + ', ' : '') + item.owner + (item.lane === 'quick' ? ', quick lane' : '') + (item.source ? ', on ' + item.source : ''))),
    el('div', {}, track(item), el('div', {class: 'after-track'}, who, el('span', {class: 'quiet'}, stageNames[item.stage]))));
}

function group(title, items, axis) {
  if (!items.length) return null;
  return el('section', {}, el('h2', {}, title + ' (' + items.length + ')'),
    el('div', {class: 'tracks'}, axis ? el('div', {class: 'axis', 'aria-hidden': 'true'}, el('div', {}, 'Work item'),
      el('div', {}, stages.map(s => el('span', {}, stageNames[s])))) : null, items.map(row)));
}

function home() {
  document.title = 'Tracked work: ' + data.project;
  const list = el('div', {'aria-live': 'polite'});
  const owners = [...new Set(data.items.map(i => i.owner))].sort();
  const draw = () => {
    const words = filters.text.toLowerCase().split(/\s+/).filter(Boolean);
    const shown = data.items.filter(item => (!filters.owner || item.owner === filters.owner) && (!filters.lane || item.lane === filters.lane) &&
      words.every(w => [item.id, item.title, item.ticket, item.owner, item.branch, item.intent, item.plan].join(' ').toLowerCase().includes(w)));
    const you = shown.filter(waiting);
    const closed = shown.filter(i => ['done', 'released', 'cancelled'].includes(i.stage) && !you.includes(i));
    const moving = shown.filter(i => !you.includes(i) && !closed.includes(i));
    list.replaceChildren(...[group(owners.length > 1 ? 'Waiting on someone' : 'Waiting on you', you, true), group('In progress', moving, true), group('Finished', closed, true)].filter(Boolean));
    if (!shown.length) list.append(el('div', {class: 'tracks empty'}, data.items.length
      ? el('p', {}, 'No work items match these filters. Clear the search to see all ' + data.items.length + '.')
      : el('p', {}, 'No work items yet. Ask your coding agent to start one, for example "work: add task search", then run ', el('code', {}, 'dart tool/work.dart board'), ' again.')));
  };
  const field = (label, control) => el('label', {}, label, control);
  const pick = (key, all, options) => {
    const select = el('select', {}, el('option', {value: ''}, all), options.map(([v, t]) => el('option', {value: v}, t)));
    select.value = filters[key];
    select.addEventListener('change', () => { filters[key] = select.value; draw(); });
    return select;
  };
  const search = el('input', {type: 'search', value: filters.text});
  search.addEventListener('input', () => { filters.text = search.value; draw(); });
  main.replaceChildren(el('h1', {}, 'Work items'), problems(), data.items.length ? el('div', {class: 'filters'},
    field('Search titles, tickets and documents', search), field('Owner', pick('owner', 'Everyone', owners.map(o => [o, o]))),
    field('Lane', pick('lane', 'Both lanes', [['full', 'Full'], ['quick', 'Quick']]))) : '', list);
  draw();
}

function problems() {
  if (!data.problems.length) return '';
  return el('div', {class: 'next bad'}, 'Some work files could not be read. Fix them, then rebuild this page.',
    el('ul', {}, data.problems.map(p => el('li', {}, p))));
}

/* Enough Markdown for the work files. Builds nodes, so project text can never become markup. */
function inline(text) {
  const out = [];
  let rest = text;
  const token = /`([^`]+)`|\*\*([^*]+)\*\*|\[([^\]]+)\]\(([^)\s]+)\)|(https?:\/\/[^\s<>)]+)/;
  for (let m; (m = token.exec(rest)); rest = rest.slice(m.index + m[0].length)) {
    out.push(rest.slice(0, m.index));
    if (m[1]) out.push(el('code', {}, m[1]));
    else if (m[2]) out.push(el('strong', {}, m[2]));
    else if (m[3]) out.push(web(m[4], m[3]));
    else out.push(web(m[5]));
  }
  out.push(rest);
  return out;
}
function markdown(text) {
  const root = el('div', {class: 'doc'});
  const lines = text.split('\n');
  const cells = line => line.trim().replace(/^\||\|$/g, '').split('|').map(c => c.trim());
  for (let i = 0; i < lines.length;) {
    const line = lines[i];
    let m;
    if (!line.trim()) { i++; }
    else if ((m = /^(`{3,}|~{3,})/.exec(line))) {
      const body = [];
      for (i++; i < lines.length && !lines[i].startsWith(m[1]); i++) body.push(lines[i]);
      i++;
      root.append(el('pre', {}, body.join('\n')));
    } else if ((m = /^(#{1,6})\s+(.*)/.exec(line))) {
      root.append(el(m[1].length < 3 ? 'h2' : 'h3', {}, inline(m[2])));
      i++;
    } else if (/^\s*([-*]|\d+\.)\s/.test(line)) {
      const list = el(/^\s*\d/.test(line) ? 'ol' : 'ul', {});
      while (i < lines.length && lines[i].trim() && !/^#/.test(lines[i])) {
        const entry = /^\s*(?:[-*]|\d+\.)\s+(.*)/.exec(lines[i]);
        if (entry) list.append(el('li', {}, inline(entry[1])));
        else list.lastChild.append(el('br'), ...inline(lines[i].trim()));
        i++;
      }
      root.append(list);
    } else if (/^\s*\|/.test(line) && /^\s*\|?[\s:|-]+$/.test(lines[i + 1] || '')) {
      const table = el('table', {}, el('tr', {}, cells(line).map(c => el('th', {}, inline(c)))));
      for (i += 2; i < lines.length && /^\s*\|/.test(lines[i]); i++) table.append(el('tr', {}, cells(lines[i]).map(c => el('td', {}, inline(c)))));
      root.append(el('div', {class: 'scroll'}, table));
    } else {
      const body = [];
      do { body.push(lines[i++]); } while (i < lines.length && lines[i].trim() && !/^(#|\s*[-*]\s|\s*\d+\.\s|`{3}|\s*\|)/.test(lines[i]));
      root.append(el('p', {}, inline(body.join(' '))));
    }
  }
  return root;
}

function table(heads, rows) {
  return el('div', {class: 'scroll'}, el('table', {}, el('thead', {}, el('tr', {}, heads.map(h => el('th', {scope: 'col'}, h)))),
    el('tbody', {}, rows.map(r => el('tr', {}, r.map(c => el('td', {}, c)))))));
}
const states = {waiting: 'Not started', started: 'In progress', done: 'Done', failed: 'Failed', reopened: 'Reopened'};

const views = {
  summary: ['Summary', item => {
    const facts = el('dl', {});
    const fact = (name, value) => { if (value) facts.append(el('dt', {}, name), el('dd', {}, value)); };
    fact('Owner', item.owner);
    fact('Lane', item.lane === 'quick' ? 'Quick: one file, one approval' : 'Full: intent and plan approved separately');
    fact('Ticket', item['ticket-url'] ? web(item['ticket-url'], item.ticket || item['ticket-url']) : item.ticket);
    fact('Branch', item.branch && el('span', {class: 'mono'}, item.branch));
    fact('Started from', item.base && el('span', {class: 'mono'}, item.base.slice(0, 12)));
    fact('Pull request', item.pr && web(item.pr));
    fact('Branch decision', item.delivery);
    fact('Merged as', item.merge && el('span', {class: 'mono'}, item.merge));
    fact('Release', item.release);
    fact('Work files read from', item.source || 'this folder');
    for (const type of ['approved-intent', 'approved-plan', 'approved-result']) {
      const last = item.events.filter(e => e.type === type).pop();
      if (last) fact(eventNames[type], last.by + ', ' + when(last.at) + ': ' + last.text.replace(/^version=.*?; /, ''));
    }
    const proof = r => r.result === 'pass' ? el('span', {class: 'passed'}, 'Passed: ' + r.evidence)
      : r.result === 'fail' ? el('span', {class: 'bad'}, 'Failed: ' + r.evidence) : el('span', {class: 'quiet'}, 'Not proven yet. Planned: ' + r.proof);
    const answer = q => q.answer ? q.answer : q.blocking ? el('span', {class: 'you'}, 'Needs your answer') : el('span', {class: 'quiet'}, (item.events.some(e => e.type === (item.lane === 'quick' ? 'approved-plan' : 'approved-intent')) ? 'Accepted default: ' : 'Suggested: ') + q.default);
    return [
      item.requirements.length ? [el('h2', {}, 'Requirements and proof'), table(['Requirement', 'Built by', 'Proof'],
        item.requirements.map(r => [r.id + ': ' + r.text, r.tasks.join(', ') || 'No task yet', proof(r)]))] : '',
      item.questions.length ? [el('h2', {}, 'Questions and answers'), table(['Question', 'Answer'], item.questions.map(q => [q.id + ': ' + q.text, answer(q)]))] : '',
      el('h2', {}, 'Details'), facts];
  }],
  intent: ['Intent', item => item.intent ? markdown(item.intent) : el('p', {class: 'empty'}, 'The quick lane keeps its requirements in the plan.')],
  plan: ['Plan', item => [
    item.tasks.length ? [el('h2', {}, 'Tasks'), table(['Task', 'State', 'Model level', 'Waits for', 'Files', 'Tests'],
      item.tasks.map(t => [t.id + ': ' + t.title, el('span', {class: t.state === 'done' ? 'passed' : t.state === 'failed' ? 'bad' : ''}, states[t.state]), t.level, t.after.join(', ') || 'Nothing', t.files, t.tests]))] : '',
    item.plan ? markdown(item.plan) : el('p', {class: 'empty'}, 'No plan has been written yet.')]],
  changes: ['Changes', item => {
    if (!item.commits.length && !item.files.length) return el('p', {class: 'empty'}, item.branch
      ? 'No committed changes were found for ' + item.branch + '. ' + (item.uncommitted ? plural(item.uncommitted, 'file') + ' changed but not committed.' : 'If the branch was deleted, fetch it or record the merge commit.')
      : 'Changes appear here once building starts on a branch.');
    const lines = text => el('pre', {class: 'diff'}, text.split('\n').map(l => el('span', {class: /^(\+\+\+|---|diff|index|@@)/.test(l) ? 'h' : l[0] === '+' ? 'a' : l[0] === '-' ? 'd' : null}, l || ' ')));
    return [
      item.uncommitted ? el('p', {class: 'next you'}, plural(item.uncommitted, 'file') + ' changed but not committed, so not shown below.') : '',
      el('h2', {}, plural(item.commits.length, 'commit')),
      table(['Commit', 'What changed', 'Author', 'When'], item.commits.map(c => [el('span', {class: 'mono'}, c.sha.slice(0, 10)), c.subject, c.author, when(c.at)])),
      el('h2', {}, plural(item.files.length, 'file') + ' changed'),
      item.files.map(f => {
        const box = el('details', {}, el('summary', {}, el('span', {class: 'mono'}, f.path), ' ', f.added === '-' ? el('span', {class: 'quiet'}, 'binary')
          : [el('span', {class: 'passed'}, '+' + f.added), ' ', el('span', {class: 'bad'}, '-' + f.removed)]));
        box.addEventListener('toggle', () => { if (box.open && box.children.length === 1) box.append(lines(f.diff)); });
        return box;
      })];
  }],
  history: ['History', item => el('ol', {class: 'log'}, item.events.slice().reverse().map(e => el('li', {},
    el('div', {class: 'quiet small'}, when(e.at), el('br'), e.by), el('div', {}, el('strong', {}, eventNames[e.type] || e.type), el('br'), e.text.replace(/^version=.*?; /, '')))))],
};

function detail(item, view) {
  document.title = item.title + ': tracked work';
  const names = el('div', {class: 'stage-names', 'aria-hidden': 'true'}, stages.map(s => {
    const gate = gateOf[s] && item.events.filter(e => e.type === gateOf[s]).pop();
    return el('span', {}, el('strong', {}, stageNames[s]), gate ? [el('br'), el('span', {class: 'quiet'}, gate.by + (item.approvals[gateOf[s].replace('approved-', '')] ? ' approved an earlier version' : ' approved'))] : '');
  }));
  const tone = item.blocked || (item.problems.length && item.stage !== 'cancelled') ? 'bad' : waiting(item) ? 'you' : 'agent';
  main.replaceChildren(...[
    el('p', {class: 'small'}, el('a', {href: '#'}, 'All work items')),
    el('h1', {}, item.title), el('p', {class: 'quiet mono'}, item.id),
    el('div', {class: 'wide'}, track(item), names),
    el('div', {class: 'next ' + tone}, (waiting(item) ? 'Waiting on ' + (data.items.some(i => i.owner !== item.owner) ? 'a person: ' : 'you: ') : item.stage === 'cancelled' ? 'Cancelled. ' : 'Next: ') + (item.stage === 'cancelled' ? '' : item.next.text),
      item.problems.length ? el('ul', {}, item.problems.map(p => el('li', {}, p))) : ''),
    el('nav', {class: 'tabs', 'aria-label': 'Item sections'}, Object.entries(views).map(([key, [name]]) =>
      el('a', {href: '#' + encodeURIComponent(item.id) + '/' + key, 'aria-current': key === view ? 'page' : null}, name))),
    el('section', {'aria-label': views[view][0]}, views[view][1](item))]);
}

let shownItem = null;
function route() {
  const [id, view] = location.hash.slice(1).split('/');
  const item = data.items.find(i => i.id === decodeURIComponent(id));
  if (item) detail(item, views[view] ? view : 'summary'); else home();
  const now = item ? item.id : '';
  if (shownItem !== null && shownItem !== now) { scrollTo(0, 0); main.focus({preventScroll: true}); }
  shownItem = now;
}
document.getElementById('home').textContent = data.project;
document.getElementById('stamp').textContent = 'Read-only. Updated ' + when(data.generated) + (data.branch ? ' on ' + data.branch : '') + '.';
addEventListener('hashchange', route);
route();
</script>
</body>
</html>
''';
````
