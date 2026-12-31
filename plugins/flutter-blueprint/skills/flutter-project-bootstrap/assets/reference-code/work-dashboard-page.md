# Reference file: `tool/work_board.dart`

Write the fenced block below to `tool/work_board.dart` in the destination project, exactly as it is: no
reformatting, the same line endings (LF) and one final newline. Before any edit, its SHA-256
must be:

`431454174e1ed164e09124191feba737717288aede3ca27bc9a38b1bb937bf90`

When to write it and which edits are allowed afterwards: [INDEX.md](INDEX.md).

````dart
// The dashboard page that tool/work.dart fills with data. One self-contained, read-only HTML file: it
// loads nothing from the network, and all project text is rendered as text, never as markup.
//
// Design: the stage track is a route line with a station wherever a person signs. The project's logo and
// color belong to the header, tabs and buttons only; states keep their own colors in every project.
// Effects are optional and each has a job: the light rests over the stage that needs a person, and glass
// keeps the content behind the top bar in view. Without them every surface is solid.

const boardPage = r'''
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
<title>Tracked work</title>
<style>
:root {
  --ground: #f1f4f8; --sheet: #ffffff; --ink: #14213d; --quiet: #54617a; --rule: #d5dce8;
  --passed: #1c7556; --you: #9a5200; --you-soft: #ffecd1; --agent: #2a56c6; --agent-soft: #e0e9ff;
  --bad: #b3261e; --bad-soft: #fde4e1; --add: #e3f4ec; --del: #fdebe9;
  --brand: #24405f; --on-brand: #ffffff; --deep: #152639; --glow: #34608f; --side: #3f3f8c; --glass: #152639; --glass-part: 80%; --orb: #34608f; --frost: .1; --accent: var(--accent-light, #24405f); --on-accent: #ffffff;
  --lift: 0 1px 2px rgb(20 33 61 / .06), 0 16px 40px -24px rgb(20 33 61 / .35);
  --arrow: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%2314213d' stroke-width='2.5' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='m6 9 6 6 6-6'/%3E%3C/svg%3E");
  --s1: 4px; --s2: 8px; --s3: 16px; --s4: 24px; --s5: 32px; --s6: 48px;
  --sign: "DIN Alternate", Bahnschrift, "Roboto Condensed", "Ubuntu Condensed", "Avenir Next", "Segoe UI", sans-serif;
  --text: "Avenir Next", "Segoe UI Variable Text", "Segoe UI", Ubuntu, system-ui, sans-serif;
  --code: ui-monospace, "SF Mono", "Cascadia Code", Consolas, monospace;
}
@media (prefers-color-scheme: dark) {
  :root {
    --ground: #131c30; --sheet: #1b2640; --ink: #e8edf7; --quiet: #a9b5cc; --rule: #33415f;
    --passed: #6fd0aa; --you: #ffc069; --you-soft: #4d3512; --agent: #9db8ff; --agent-soft: #263a70;
    --bad: #ff9d94; --bad-soft: #542723; --add: #17402f; --del: #4a2524;
    --lift: 0 16px 40px -24px rgb(0 0 0 / .8);
    --arrow: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23e8edf7' stroke-width='2.5' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='m6 9 6 6 6-6'/%3E%3C/svg%3E");
    --accent: var(--accent-dark, #a8c4e4); --on-accent: #14213d;
  }
}
@property --at { syntax: '<number>'; inherits: true; initial-value: 0; }
*, ::before, ::after { box-sizing: border-box; }
html { scroll-padding-top: 96px; }
body { margin: 0; background: var(--ground); color: var(--ink); font: 16px/1.5 var(--text); }
.in, main { max-width: 1200px; margin: 0 auto; padding: 0 var(--s4); }
h1, h2, h3, .axis, .stage-names strong { font-family: var(--sign); }
h1 { font-size: clamp(34px, 5.2vw, 60px); line-height: 1.04; letter-spacing: -.01em; margin: 0; text-wrap: balance; overflow-wrap: anywhere; }
h2 { font-size: 22px; line-height: 1.25; margin: var(--s5) 0 var(--s3); }
h3 { font-size: 18px; line-height: 1.3; margin: var(--s4) 0 var(--s2); }
p { margin: 0 0 var(--s2); }
a { color: inherit; text-decoration-color: var(--accent); text-underline-offset: 3px; }
:focus-visible { outline: 3px solid var(--ink); outline-offset: 2px; border-radius: 4px; }
#main:focus { outline: none; }
code, pre, .mono { font-family: var(--code); font-size: .875em; }
.quiet { color: var(--quiet); }
.small { font-size: 14px; }
.you { color: var(--you); } .bad { color: var(--bad); } .passed { color: var(--passed); }

/* The header carries the project's own look; nothing below it depends on the brand color. */
.bar { position: sticky; top: 0; z-index: 5; background: var(--brand); color: var(--on-brand); }
.bar .in { display: flex; align-items: center; gap: var(--s3); min-height: 80px; }
.bar button { margin-left: auto; flex: none; }
#home { display: flex; align-items: center; gap: var(--s3); min-height: 48px; font: 700 22px/1.2 var(--sign); text-decoration: none; overflow-wrap: anywhere; min-width: 0; }
header { background: var(--brand); color: var(--on-brand); padding: var(--s5) 0 var(--s6); transition: --at .8s cubic-bezier(.2, .7, .2, 1); }
.bar :focus-visible, header :focus-visible { outline-color: var(--on-brand); }
header a { text-decoration-color: currentColor; }

/* How many items are at each stage. Each stage is also a filter. */
.stages { display: grid; grid-template-columns: repeat(6, 1fr); margin-top: var(--s5); padding: var(--s2); border-radius: 20px; border: 1px solid color-mix(in srgb, var(--on-brand) 28%, transparent); }
.stages button { position: relative; display: grid; align-content: start; justify-items: start; text-align: left; gap: 2px; min-width: 0; padding: var(--s3) var(--s3) 28px; border: 0; border-radius: 14px; background: none; color: inherit; font: 14px/1.3 var(--text); }
.stages button:hover, .stages button[aria-pressed=true] { background: color-mix(in srgb, var(--on-brand) 14%, transparent); }
.stages button[aria-pressed=true] { box-shadow: inset 0 0 0 2px var(--on-brand); }
.stages b { font: 700 44px/1 var(--sign); }
.stages .none { opacity: .75; }
.stages .label { font: 700 17px/1.2 var(--sign); }
.stages i { position: absolute; left: 0; right: 0; bottom: 12px; height: 4px; background: color-mix(in srgb, var(--on-brand) 32%, transparent); }
.stages button:first-child i { left: var(--s3); border-radius: 2px 0 0 2px; } .stages button:last-child i { right: var(--s3); border-radius: 0 2px 2px 0; }
.stages .lit i { background: var(--on-brand); height: 6px; bottom: 11px; }
.stages .gate i::after { content: ""; position: absolute; right: -7px; top: 50%; width: 14px; height: 14px; margin-top: -7px; border-radius: 50%; border: 3px solid var(--on-brand); background: var(--brand); z-index: 1; }

[data-effects=on] header {
  --x: calc(50% + var(--at) * (min(1200px, 100vw) - 48px));
  background:
    radial-gradient(circle 130px at var(--x) calc(100% - 190px), var(--orb) 99%, transparent),
    radial-gradient(620px 380px at var(--x) calc(100% - 170px), var(--glow), transparent 75%),
    radial-gradient(900px 420px at 8% -10%, var(--side), transparent 70%),
    var(--deep);
  margin-top: -80px; padding-top: calc(80px + var(--s5));
}
[data-effects=on] .bar { background: color-mix(in srgb, var(--glass) var(--glass-part), transparent); -webkit-backdrop-filter: blur(18px) saturate(1.5); backdrop-filter: blur(18px) saturate(1.5); border-bottom: 1px solid color-mix(in srgb, var(--on-brand) 18%, transparent); }
[data-effects=on] .stages { background: rgb(255 255 255 / var(--frost)); border-color: rgb(255 255 255 / .32); -webkit-backdrop-filter: blur(22px) saturate(1.3); backdrop-filter: blur(22px) saturate(1.3); box-shadow: inset 0 1px 0 rgb(255 255 255 / .55), inset 1px 0 0 rgb(255 255 255 / .2), 0 28px 56px -28px rgb(0 0 0 / .55); }
[data-effects=on] .route { background: color-mix(in srgb, var(--sheet) 90%, transparent); -webkit-backdrop-filter: blur(20px) saturate(1.4); backdrop-filter: blur(20px) saturate(1.4); }
[data-effects=on] dialog::backdrop { -webkit-backdrop-filter: blur(6px); backdrop-filter: blur(6px); }
@keyframes arrive { from { transform: scaleX(0); } }
[data-effects=on] .arriving i { transform-origin: left; animation: arrive .22s linear backwards; animation-delay: calc(var(--n) * .12s + .1s); }
@media (prefers-reduced-motion: reduce) { header { transition: none; } [data-effects=on] .arriving i { animation: none; } }
@media (prefers-reduced-transparency: reduce) {
  [data-effects=on] .bar, [data-effects=on] .stages { background: var(--glass); -webkit-backdrop-filter: none; backdrop-filter: none; }
  [data-effects=on] .route { background: var(--sheet); -webkit-backdrop-filter: none; backdrop-filter: none; }
}
.logo { display: grid; place-items: center; flex: none; height: 48px; min-width: 48px; border-radius: 10px; overflow: hidden; background: var(--logo-ground, #ffffff); color: #14213d; font: 700 26px/1 var(--sign); box-shadow: 0 0 0 2px var(--logo-ground, #ffffff); }
.logo img { display: block; height: 48px; max-width: 200px; object-fit: contain; }
.logo:has(.wide) + span { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); }
.logo img.wide { height: 32px; margin: 8px 10px; }
#stamp { margin: var(--s1) 0 0; font-size: 14px; }
.lead { margin: var(--s2) 0 0; font-size: 18px; }
.crumb { margin: 0 0 var(--s2); }
.crumb a { display: inline-block; padding: var(--s2) 0; }

button { font: 600 16px/1.2 var(--text); min-height: 44px; padding: 0 20px; border-radius: 10px; cursor: pointer; border: 1px solid var(--accent); background: var(--accent); color: var(--on-accent); }
button.plain { background: none; color: inherit; border-color: currentColor; }
input, select { font: inherit; color: var(--ink); background: var(--sheet); border: 1px solid var(--quiet); border-radius: 10px; padding: 0 var(--s3); height: 48px; width: 100%; }
select { appearance: none; -webkit-appearance: none; padding-right: 48px; min-width: 150px; background-image: var(--arrow); background-repeat: no-repeat; background-position: right 14px center; background-size: 22px; cursor: pointer; }
input:hover, select:hover { border-color: var(--ink); }
.filters { display: flex; flex-wrap: wrap; gap: var(--s3); margin: var(--s4) 0 0; align-items: end; }
.filters label, dialog label { display: grid; gap: var(--s1); font-size: 14px; color: var(--quiet); }
.filters label:first-child { flex: 1 1 280px; }
kbd { font: 600 13px var(--text); border: 1px solid var(--quiet); border-radius: 4px; padding: 0 6px; }

/* The route: every item runs on one shared axis, with a station wherever a person signs. */
.tracks { background: var(--sheet); border: 1px solid var(--rule); border-radius: 16px; overflow: clip; box-shadow: var(--lift); }
.row, .axis { display: grid; grid-template-columns: minmax(260px, 1fr) minmax(400px, 1fr); gap: var(--s5); padding: var(--s3) var(--s4); align-items: center; }
.axis { font-size: 15px; color: var(--quiet); padding-bottom: var(--s2); }
.axis span { padding-right: var(--s1); }
.axis div:last-child, .track { display: grid; grid-template-columns: repeat(6, 1fr); }
.row { text-decoration: none; min-height: 88px; border-top: 1px solid var(--rule); }
.row:first-child { border-top: 0; }
.row:hover { background: var(--ground); } .row:focus-visible { outline-offset: -3px; }
.row:hover .name { text-decoration: underline; text-decoration-color: var(--accent); }
.row > * { min-width: 0; }
.name { font-weight: 600; font-size: 18px; line-height: 1.35; overflow-wrap: anywhere; }
.action { font-weight: 600; overflow-wrap: anywhere; }
.track { margin: 0; padding: 0; list-style: none; height: 24px; align-items: center; }
.track li { position: relative; height: 6px; background: var(--rule); }
.track li:first-child { border-radius: 3px 0 0 3px; } .track li:last-child { border-radius: 0 3px 3px 0; }
.track .past { background: var(--passed); }
.track .now-you { background: var(--you); } .track .now-agent { background: var(--agent); } .track .stopped { background: var(--bad); }
.track .skip { background: repeating-linear-gradient(90deg, var(--rule) 0 6px, transparent 6px 12px); }
.track .gate::after { content: ""; position: absolute; right: -10px; top: -7px; width: 20px; height: 20px; border-radius: 50%; border: 3px solid var(--quiet); background: var(--sheet); z-index: 1; }
.track .now-you.gate::after { border-color: var(--you); }
.track .signed::after { border-color: var(--passed); background: var(--passed); }
.track .signed::before { content: ""; position: absolute; right: -3px; top: -3px; width: 5px; height: 9px; border: solid var(--sheet); border-width: 0 2px 2px 0; transform: rotate(45deg); z-index: 2; }
.where { display: none; }
.stage-names { display: grid; grid-template-columns: repeat(6, 1fr); margin-top: var(--s2); font-size: 14px; }
.stage-names strong { font-size: 17px; } .stage-names span { padding-right: var(--s2); }
.stage-names .here { text-decoration: underline; text-decoration-thickness: 3px; text-underline-offset: 5px; }
.route { position: relative; background: var(--sheet); border: 1px solid var(--rule); border-radius: 16px; padding: var(--s4); margin-top: -40px; box-shadow: var(--lift); }
header.item { padding-bottom: 72px; }

.next { padding: var(--s3) var(--s4); border-radius: 12px; margin: var(--s4) 0 0; background: var(--agent-soft); overflow-wrap: anywhere; }
.next.you { background: var(--you-soft); color: inherit; } .next.bad { background: var(--bad-soft); color: inherit; }
.next strong { font-size: 18px; }
.next ul { margin: var(--s2) 0 0; padding-left: 20px; }
.reply { display: flex; flex-wrap: wrap; align-items: center; gap: var(--s2) var(--s3); margin-top: var(--s2); }
.reply code { background: var(--sheet); border-radius: 6px; padding: 6px 10px; }
nav.tabs { display: flex; flex-wrap: wrap; gap: 0 var(--s4); border-bottom: 1px solid var(--rule); margin-top: var(--s4); }
nav.tabs a { color: var(--quiet); text-decoration: none; padding: 10px 0; min-height: 48px; border-bottom: 4px solid transparent; }
nav.tabs a[aria-current] { color: var(--ink); font-weight: 600; border-color: var(--accent); }
nav.tabs a:hover { color: var(--ink); }
.split { display: grid; grid-template-columns: minmax(0, 1fr) 300px; gap: 0 var(--s6); align-items: start; }
dl { margin: 0; } dt { color: var(--quiet); font-size: 14px; } dd { margin: 0 0 var(--s3); overflow-wrap: anywhere; }
.scroll { overflow-x: auto; background: var(--sheet); border: 1px solid var(--rule); border-radius: 12px; }
table { border-collapse: collapse; width: 100%; }
th, td { text-align: left; vertical-align: top; padding: 12px var(--s3); border-top: 1px solid var(--rule); overflow-wrap: break-word; }
tr:first-child th, tbody:first-child tr:first-child td { border-top: 0; }
th { font-weight: 600; font-size: 14px; color: var(--quiet); }
.doc { max-width: 76ch; overflow-wrap: anywhere; }
.doc li { margin-bottom: var(--s1); }
.doc pre, details pre { overflow-x: auto; background: var(--sheet); border: 1px solid var(--rule); border-radius: 8px; padding: var(--s3); margin: 0 0 var(--s3); }
details.file { border-top: 1px solid var(--rule); }
summary { padding: 10px 0; min-height: 44px; cursor: pointer; overflow-wrap: anywhere; }
.fold { margin-top: var(--s5); } .fold summary h2 { display: inline; margin: 0; }
.fold .tracks { margin-top: var(--s2); }
.diff span { display: block; min-height: 1.4em; white-space: pre; }
.diff .a { background: var(--add); } .diff .d { background: var(--del); } .diff .h { color: var(--quiet); }
ol.log { list-style: none; padding: 0; margin: var(--s4) 0 0; }
ol.log li { display: grid; grid-template-columns: 200px minmax(0, 76ch); gap: var(--s1) var(--s4); padding: 12px 0; border-top: 1px solid var(--rule); }
ol.log li:first-child { border-top: 0; }
ol.log div { min-width: 0; overflow-wrap: anywhere; }
.empty { padding: var(--s5) var(--s4); margin-top: var(--s4); }
footer { height: var(--s6); }

dialog { width: min(560px, calc(100vw - 32px)); max-height: calc(100vh - 32px); border: 0; border-radius: 20px; padding: var(--s4); background: var(--sheet); color: var(--ink); }
dialog label.switch { display: flex; align-items: center; gap: 12px; min-height: 44px; font-size: 16px; color: var(--ink); cursor: pointer; }
.switch input { width: 24px; height: 24px; padding: 0; flex: none; accent-color: var(--accent); }
dialog::backdrop { background: rgb(10 18 36 / .5); }
dialog h2 { margin-top: 0; }
dialog form { display: grid; gap: var(--s3); }
dialog input[type=color] { padding: 4px; width: 88px; } dialog input[type=file] { padding: 5px; height: 48px; }
::file-selector-button { font: 600 14px var(--text); height: 36px; margin-right: 12px; padding: 0 14px; border: 0; border-radius: 7px; background: var(--ground); color: var(--ink); cursor: pointer; }
dialog pre { white-space: pre-wrap; overflow-wrap: anywhere; background: var(--ground); border-radius: 8px; padding: var(--s3); margin: 0; }
dialog .ends { display: flex; flex-wrap: wrap; gap: var(--s2); }
@media (max-width: 860px) {
  .in, main { padding-left: var(--s3); padding-right: var(--s3); }
  .stages { padding: var(--s1); } .stages button { padding: 12px 6px 28px; justify-items: center; text-align: center; font-size: 12px; }
  .stages .waits { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); }
  .stages b { font-size: 30px; } .stages .label { font-size: 13px; }
  .stages button:first-child i { left: 8px; } .stages button:last-child i { right: 8px; }
  .axis { display: none; }
  .row { grid-template-columns: minmax(0, 1fr); gap: var(--s2); padding: var(--s3); }
  .where { display: block; } .key { display: none; }
  .route { padding: var(--s3); } .stage-names { display: none; }
  .split, ol.log li { grid-template-columns: minmax(0, 1fr); }
}
</style>
</head>
<body>
<div class="bar"><div class="in"><a href="#" id="home"></a><button type="button" class="plain" id="customize">Customize</button></div></div>
<header><div class="in" id="title"></div></header>
<main id="main" tabindex="-1"></main>
<footer></footer>
<dialog id="look" aria-labelledby="look-title"></dialog>
<noscript>This page needs JavaScript to show the work items.</noscript>
<script type="application/json" id="data">{}</script>
<script>
'use strict';
const data = JSON.parse(document.getElementById('data').textContent);
const main = document.getElementById('main');
const title = document.getElementById('title');
const stages = ['intent', 'plan', 'build', 'review', 'done', 'released'];
const stageNames = {intent: 'Intent', plan: 'Plan', build: 'Build', review: 'Your review', done: 'Done', released: 'Released', cancelled: 'Cancelled'};
const gateOf = {intent: 'approved-intent', plan: 'approved-plan', review: 'approved-result'};
const eventNames = {
  created: 'Created', 'approved-intent': 'Intent approved', 'approved-plan': 'Plan approved', 'approved-result': 'Result approved',
  stage: 'Stage changed', set: 'Details updated', task: 'Task', fix: 'Fix', change: 'Change requested', test: 'Test run',
  proof: 'Proof', review: 'Architect review', question: 'Question', ticket: 'Ticket', note: 'Note'};
const filters = {text: '', owner: '', lane: '', stage: ''};

function el(tag, attrs, ...children) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs || {})) if (value !== null && value !== undefined && value !== false) node.setAttribute(key, value);
  node.append(...children.flat(Infinity).filter(c => c !== null && c !== undefined && c !== '' && c !== false));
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
    if (item.lane === 'quick' && stage === 'intent') return el('li', {class: 'skip'});
    const signed = gateOf[stage] && i < at;
    return el('li', {class: state + (gateOf[stage] ? ' gate' : '') + (signed ? ' signed' : '')});
  });
  return [el('ol', {class: 'track', role: 'img', 'aria-label': label}, cells), el('div', {class: 'where small quiet', 'aria-hidden': 'true'}, label)];
}

const alone = new Set(data.items.map(i => i.owner)).size < 2;
const needs = n => plural(n, 'item') + (n === 1 ? ' needs ' : ' need ') + (alone ? 'you' : 'attention');

function row(item) {
  const action = item.stage === 'cancelled' ? 'Cancelled' : item.next.text;
  return el('a', {class: 'row', href: '#' + encodeURIComponent(item.id)},
    el('div', {}, el('div', {class: 'name'}, item.title),
      el('div', {class: waiting(item) ? 'action ' + (item.blocked ? 'bad' : 'you') : ''}, action),
      el('div', {class: 'quiet small'}, (item.ticket ? item.ticket + ', ' : '') + item.owner + (item.lane === 'quick' ? ', quick lane' : '') + (item.source ? ', on ' + item.source : ''))),
    el('div', {}, track(item)));
}

const rows = (items, axis) => el('div', {class: 'tracks'}, axis && el('div', {class: 'axis', 'aria-hidden': 'true'}, el('div', {}),
  el('div', {}, stages.map(s => el('span', {}, stageNames[s])))), items.map(row));

let arrived = false;
/** Rests the header's light over a stage. */
const aim = n => title.parentNode.style.setProperty('--at', (n + .5) / 6 - .5);
const stamp = () => el('p', {id: 'stamp'}, 'Updated ' + when(data.generated) + (data.branch ? ' on ' + data.branch : '') + '.');

function home() {
  document.title = 'Tracked work: ' + look.name;
  const all = data.items;
  const over = i => ['done', 'released', 'cancelled'].includes(i.stage) && !waiting(i);
  const count = {you: all.filter(waiting).length, done: all.filter(over).length};
  const waits = stages.map(s => all.filter(i => i.stage === s && waiting(i)).length);
  // On a tie the light rests on the stage closest to done.
  aim(count.you ? waits.lastIndexOf(Math.max(...waits)) : 2);
  const route = el('div', {class: 'stages' + (arrived ? '' : ' arriving'), role: 'group', 'aria-label': 'Filter by stage'}, stages.map((s, n) => {
    const here = all.filter(i => i.stage === s).length;
    const button = el('button', {type: 'button', style: '--n: ' + n, 'aria-pressed': String(filters.stage === s), class: (waits[n] ? 'lit ' : '') + (gateOf[s] ? 'gate' : '')},
      el('b', {class: here ? null : 'none'}, String(here)), el('span', {class: 'label'}, stageNames[s]), el('span', {class: 'waits'}, waits[n] ? waits[n] + ' waiting' : ''), el('i', {}));
    button.addEventListener('click', () => {
      filters.stage = filters.stage === s ? '' : s;
      [...route.children].forEach((b, k) => b.setAttribute('aria-pressed', String(filters.stage === stages[k])));
      draw();
    });
    return button;
  }));
  arrived = true;
  title.parentNode.classList.remove('item');
  title.replaceChildren(
    el('h1', {}, !all.length ? 'No work items yet' : count.you ? needs(count.you) : 'Nothing needs ' + (alone ? 'you' : 'attention') + ' right now'),
    all.length ? el('p', {class: 'lead'}, (all.length - count.you - count.done) + ' in progress, ' + count.done + ' finished') : '', stamp(), all.length ? route : '');
  const list = el('div', {});
  const said = el('p', {class: 'small quiet', role: 'status'});
  let open = false;
  const draw = () => {
    const words = filters.text.toLowerCase().split(/\s+/).filter(Boolean);
    const filtered = words.length || filters.owner || filters.lane || filters.stage;
    const shown = all.filter(item => (!filters.owner || item.owner === filters.owner) && (!filters.lane || item.lane === filters.lane) &&
      (!filters.stage || item.stage === filters.stage) &&
      words.every(w => [item.id, item.title, item.ticket, item.owner, item.branch, item.intent, item.plan].join(' ').toLowerCase().includes(w)));
    const you = shown.filter(waiting), closed = shown.filter(over);
    const moving = shown.filter(i => !you.includes(i) && !closed.includes(i));
    const part = (name, items) => items.length ? el('section', {}, el('h2', {}, name), rows(items, !list.children.length)) : '';
    list.replaceChildren();
    list.append(part(alone ? 'Needs you' : 'Needs attention', you));
    list.append(part('In progress', moving));
    if (closed.length) {
      // Finished work stays folded until it is what the reader is looking for.
      const fold = el('details', {class: 'fold', open: open || filtered || shown.length === closed.length ? '' : null},
        el('summary', {}, el('h2', {}, 'Finished (' + closed.length + ')')), rows(closed, shown.length === closed.length));
      fold.firstChild.addEventListener('click', () => { open = !fold.open; });
      list.append(fold);
    }
    said.textContent = filtered ? 'Showing ' + shown.length + ' of ' + plural(all.length, 'item') : '';
    if (all.length && !shown.length) {
      const clear = el('button', {type: 'button'}, 'Clear filters');
      clear.addEventListener('click', () => { filters.text = filters.owner = filters.lane = filters.stage = ''; home(); document.getElementById('search').focus(); });
      list.append(el('div', {class: 'tracks empty'}, el('p', {}, 'No work items match.'), clear));
    }
  };
  const field = (label, control) => el('label', {}, el('span', {}, label), control);
  const pick = (key, every, options) => {
    const select = el('select', {}, el('option', {value: ''}, every), options.map(([v, t]) => el('option', {value: v}, t)));
    select.value = filters[key];
    select.addEventListener('change', () => { filters[key] = select.value; draw(); });
    return select;
  };
  const search = el('input', {type: 'search', id: 'search', value: filters.text, 'aria-keyshortcuts': '/'});
  search.addEventListener('input', () => { filters.text = search.value; draw(); });
  const find = field('', search);
  find.firstChild.append('Search titles, tickets and documents', el('span', {class: 'key'}, ' (press ', el('kbd', {}, '/'), ')'));
  const owners = [...new Set(all.map(i => i.owner))].sort();
  main.replaceChildren(problems(), all.length ? el('div', {class: 'filters'}, find,
    alone ? '' : field('Owner', pick('owner', 'Everyone', owners.map(o => [o, o]))),
    field('Lane', pick('lane', 'Both lanes', [['full', 'Full'], ['quick', 'Quick']])))
    : el('div', {class: 'tracks empty'}, el('p', {}, 'Ask your coding agent to start one, for example "work: add task search".'),
      el('p', {}, 'Then run ', el('code', {}, 'dart tool/work.dart board'), ' and refresh this page.')), said, list);
  draw();
}

function problems() {
  if (!data.problems.length) return '';
  return el('div', {class: 'next bad'}, el('strong', {}, 'Some project files need fixing. Fix them, then rebuild this page.'),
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
  return el('div', {class: 'scroll', tabindex: '0', role: 'region', 'aria-label': heads[0] + ' table'}, el('table', {}, el('thead', {}, el('tr', {}, heads.map(h => el('th', {scope: 'col'}, h)))),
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
    return el('div', {class: 'split'}, el('div', {},
      item.requirements.length ? [el('h2', {}, 'Requirements and proof'), table(['Requirement', 'Built by', 'Proof'],
        item.requirements.map(r => [r.id + ': ' + r.text, r.tasks.join(', ') || 'No task yet', proof(r)]))] : '',
      item.questions.length ? [el('h2', {}, 'Questions and answers'), table(['Question', 'Answer'], item.questions.map(q => [q.id + ': ' + q.text, answer(q)]))] : ''),
      el('div', {}, el('h2', {}, 'Details'), facts));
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
        const box = el('details', {class: 'file'}, el('summary', {}, el('span', {class: 'mono'}, f.path), ' ', f.added === '-' ? el('span', {class: 'quiet'}, 'binary')
          : [el('span', {class: 'passed'}, '+' + f.added), ' ', el('span', {class: 'bad'}, '-' + f.removed)]));
        box.addEventListener('toggle', () => { if (box.open && box.children.length === 1) box.append(lines(f.diff)); });
        return box;
      })];
  }],
  history: ['History', item => el('ol', {class: 'log'}, item.events.slice().reverse().map(e => el('li', {},
    el('div', {class: 'quiet small'}, when(e.at), el('br'), e.by), el('div', {}, el('strong', {}, eventNames[e.type] || e.type), el('br'), e.text.replace(/^version=.*?; /, '')))))],
};

/** Copies text and says so on the button; without clipboard access it selects the text instead. */
function copier(label, source) {
  const button = el('button', {type: 'button', 'aria-live': 'polite'}, label);
  button.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(source.textContent);
      button.textContent = 'Copied';
    } catch {
      getSelection().selectAllChildren(source);
      button.textContent = 'Selected. Press Ctrl+C or Command+C';
    }
    setTimeout(() => { button.textContent = label; }, 2500);
  });
  return button;
}

function detail(item, view) {
  document.title = item.title + ': ' + look.name;
  arrived = true;
  aim(Math.max(0, stages.indexOf(item.stage)));
  title.parentNode.classList.add('item');
  title.replaceChildren(el('p', {class: 'crumb'}, el('a', {href: '#'}, 'All work items')), el('h1', {}, item.title), el('p', {class: 'lead mono'}, item.id));
  const names = el('div', {class: 'stage-names'}, stages.map(s => {
    const gate = gateOf[s] && item.events.filter(e => e.type === gateOf[s]).pop();
    return el('span', {}, el('strong', {class: s === item.stage ? 'here' : null}, stageNames[s]), gate ? [el('br'), el('span', {class: 'quiet'}, gate.by + (item.approvals[gateOf[s].replace('approved-', '')] ? ' approved an earlier version' : ' approved'))] : '');
  }));
  const tone = item.blocked || (item.problems.length && item.stage !== 'cancelled') ? 'bad' : waiting(item) ? 'you' : 'agent';
  const start = el('code', {}, 'work ' + item.id + ': ');
  const counts = {changes: item.files.length, history: item.events.length};
  main.replaceChildren(...[
    el('div', {class: 'route'}, track(item), names),
    el('div', {class: 'next ' + tone}, el('strong', {}, (waiting(item) ? (alone ? 'Needs you: ' : 'Needs attention: ') : item.stage === 'cancelled' ? 'Cancelled' : 'Next: ') + (item.stage === 'cancelled' ? '' : item.next.text)),
      item.problems.length ? el('ul', {}, item.problems.map(p => el('li', {}, p))) : '',
      waiting(item) ? el('div', {class: 'reply'}, el('span', {}, 'Answer your coding agent, starting with'), start, copier('Copy', start)) : ''),
    el('nav', {class: 'tabs', 'aria-label': 'Item sections'}, Object.entries(views).map(([key, [name]]) =>
      el('a', {href: '#' + encodeURIComponent(item.id) + '/' + key, 'aria-current': key === view ? 'page' : null}, name + (counts[key] ? ' (' + counts[key] + ')' : '')))),
    el('section', {'aria-label': views[view][0]}, views[view][1](item))]);
}

/* ---- The project's look ---- */
const look = {...data.brand};
const rgb = hex => [1, 3, 5].map(i => parseInt(hex.slice(i, i + 2), 16));
const hex = parts => '#' + parts.map(p => Math.round(p).toString(16).padStart(2, '0')).join('');
const light = color => rgb(color).map(p => (p /= 255) <= .04045 ? p / 12.92 : ((p + .055) / 1.055) ** 2.4).reduce((sum, p, i) => sum + p * [.2126, .7152, .0722][i], 0);
const contrast = (a, b) => { const [hi, lo] = [light(a), light(b)].sort((x, y) => y - x); return (hi + .05) / (lo + .05); };
/** The nearest shade of a color, moving toward another, that is readable against a ground. */
function readable(color, ground, toward, least = 4.5) {
  let out = color;
  for (let step = 1; step <= 20 && contrast(out, ground) < least; step++) out = hex(rgb(color).map((p, i) => p + (rgb(toward)[i] - p) * step / 20));
  return out;
}
const blend = (from, to, part) => hex(rgb(from).map((p, i) => p + (rgb(to)[i] - p) * part));
/** The same color with its hue turned by some degrees, for a second, related light. */
function turn(color, degrees) {
  const [r, g, b] = rgb(color), a = degrees * Math.PI / 180, c = Math.cos(a), k = (1 - c) / 3, w = Math.sqrt(1 / 3) * Math.sin(a);
  return hex([r * (c + k) + g * (k - w) + b * (k + w), r * (k + w) + g * (c + k) + b * (k - w), r * (k - w) + g * (k + w) + b * (c + k)].map(p => Math.min(255, Math.max(0, p))));
}
function paint(color) {
  const root = document.documentElement.style;
  const dark = contrast(color, '#ffffff') < 4.5 && contrast(color, '#14213d') >= 4.5;
  root.setProperty('--brand', dark ? color : readable(color, '#ffffff', '#000000'));
  const on = dark ? '#14213d' : '#ffffff', away = dark ? '#ffffff' : '#000000';
  root.setProperty('--on-brand', on);
  const base = dark ? color : readable(color, '#ffffff', '#000000');
  // Every light behind header text is a shade the text is readable on.
  root.setProperty('--deep', dark ? base : blend(base, '#000000', .5));
  const orb = readable(dark ? blend(base, '#ffffff', .62) : blend(base, '#ffffff', .1), on, away, 5.8);
  root.setProperty('--orb', orb);
  root.setProperty('--glow', dark ? blend(base, '#ffffff', .3) : blend(orb, base, .45));
  root.setProperty('--side', readable(turn(base, -30), on, away, 5.8));
  // Frost is white over the brightest light, so it is only as strong as the text on it allows.
  let frost = dark ? .34 : .16;
  while (frost > 0 && contrast(on, blend(orb, '#ffffff', frost)) < 4.5) frost -= .01;
  root.setProperty('--frost', Math.max(0, frost).toFixed(2));
  // The glass is as clear as the text allows when the worst color, white or ink, scrolls behind it.
  const glass = dark ? blend(base, '#ffffff', .35) : blend(base, '#000000', .45), worst = dark ? '#14213d' : '#ffffff';
  let part = .7;
  while (part < 1 && contrast(on, blend(worst, glass, part)) < 4.5) part += .02;
  root.setProperty('--glass', glass);
  root.setProperty('--glass-part', Math.min(100, Math.round(part * 100)) + '%');
  root.setProperty('--accent-light', readable(color, '#ffffff', '#000000'));
  root.setProperty('--accent-dark', readable(color, '#1b2640', '#ffffff'));
}
/** The strongest color in a logo, or nothing for a black, white or gray one. */
function mainColor(image) {
  const canvas = el('canvas', {width: 48, height: 48});
  const context = canvas.getContext('2d', {willReadFrequently: true});
  context.drawImage(image, 0, 0, 48, 48);
  const pixels = context.getImageData(0, 0, 48, 48).data;
  const hues = Array.from({length: 24}, () => [0, 0, 0, 0]);
  for (let i = 0; i < pixels.length; i += 4) {
    const [r, g, b, a] = pixels.slice(i, i + 4);
    const max = Math.max(r, g, b), range = max - Math.min(r, g, b);
    if (a < 128 || range < 48) continue;
    const hue = max === r ? ((g - b) / range + 6) % 6 : max === g ? (b - r) / range + 2 : (r - g) / range + 4;
    const slot = hues[Math.floor(hue * 4) % 24], weight = range / 255;
    [r, g, b].forEach((p, k) => { slot[k] += p * weight; });
    slot[3] += weight;
  }
  const best = hues.reduce((a, b) => b[3] > a[3] ? b : a);
  return best[3] > 20 ? hex(best.slice(0, 3).map(p => p / best[3])) : '';
}
function wear() {
  const root = document.documentElement.style;
  for (const name of ['--brand', '--on-brand', '--deep', '--glow', '--orb', '--frost', '--side', '--glass', '--glass-part', '--accent-light', '--accent-dark', '--logo-ground']) root.removeProperty(name);
  document.documentElement.dataset.effects = look.effects ? 'on' : 'off';
  paint(look.color || '#24405f');
  if (look.logoBackground) root.setProperty('--logo-ground', look.logoBackground);
  const box = el('span', {class: 'logo'});
  if (look.logo) {
    const image = el('img', {alt: look.name + ' logo'});
    image.addEventListener('load', () => {
      image.classList.toggle('wide', image.naturalWidth > image.naturalHeight * 1.2);
      const found = look.color ? '' : mainColor(image);
      if (found) paint(found);
    });
    image.addEventListener('error', () => box.replaceChildren(look.name.slice(0, 1).toUpperCase()));
    image.src = look.logo;
    box.append(image);
  } else box.append(look.name.slice(0, 1).toUpperCase());
  document.getElementById('home').replaceChildren(box, el('span', {}, look.name));
}

/* Previews a look on this page and writes the command that saves it; the page itself saves nothing. */
function customize() {
  const dialog = document.getElementById('look');
  const command = el('code', {});
  const change = {};
  const quote = text => '"' + text.replace(/["$`\\]/g, '') + '"';
  const show = () => {
    command.textContent = 'dart tool/work.dart customize' + Object.entries(change).map(([k, v]) => ' --' + k + ' ' + quote(v)).join('');
    save.hidden = !Object.keys(change).length;
    wear();
  };
  const name = el('input', {value: look.name});
  name.addEventListener('input', () => { look.name = name.value.trim() || data.brand.name; change.name = name.value.trim(); show(); });
  const color = el('input', {type: 'color', value: getComputedStyle(document.documentElement).getPropertyValue('--brand').trim()});
  color.addEventListener('input', () => { look.color = change.color = color.value; show(); });
  const auto = el('button', {type: 'button', class: 'plain'}, 'Take the color from the logo');
  auto.addEventListener('click', () => { look.color = ''; change.color = 'auto'; show(); });
  const file = el('input', {type: 'file', accept: 'image/png,image/jpeg,image/webp,image/gif,image/svg+xml'});
  file.addEventListener('change', () => {
    if (!file.files.length) return;
    const reader = new FileReader();
    reader.addEventListener('load', () => { look.logo = reader.result; change.logo = 'assets/' + file.files[0].name; show(); });
    reader.readAsDataURL(file.files[0]);
  });
  const effects = el('input', {type: 'checkbox', checked: look.effects ? '' : null});
  effects.addEventListener('change', () => { look.effects = effects.checked; change.effects = effects.checked ? 'on' : 'off'; show(); });
  const save = el('div', {hidden: ''}, el('p', {}, 'This is a preview. To keep it for everyone on the project, run this in the project folder or give it to your coding agent:'),
    el('pre', {}, command), el('p', {class: 'small quiet'}, 'For a new logo, first put the image in the project and correct its path if it isn\'t in assets. To go back to your app icon, use --logo app.'), copier('Copy command', command));
  const reset = el('button', {type: 'button', class: 'plain'}, 'Undo preview');
  reset.addEventListener('click', () => { Object.assign(look, data.brand); wear(); dialog.close(); });
  const close = el('button', {type: 'button', class: 'plain'}, 'Close');
  close.addEventListener('click', () => dialog.close());
  dialog.replaceChildren(el('h2', {id: 'look-title'}, 'Customize this dashboard'), el('form', {method: 'dialog'},
    el('label', {}, 'Name', name), el('label', {}, 'Logo (PNG, SVG, JPEG, WebP or GIF, up to 1 MB)', file),
    el('div', {class: 'ends', style: 'align-items: end'}, el('label', {}, 'Header color', color), auto),
    el('label', {class: 'switch'}, effects, 'Glass, ambient light and motion'), save, el('div', {class: 'ends'}, close, reset)));
  dialog.showModal();
}
document.getElementById('customize').addEventListener('click', customize);
addEventListener('keydown', e => {
  if (e.key !== '/' || e.ctrlKey || e.metaKey || e.altKey || /^(INPUT|SELECT|TEXTAREA)$/.test(e.target.tagName) || document.querySelector('dialog[open]')) return;
  const search = document.getElementById('search');
  if (search) { e.preventDefault(); search.focus(); }
});

let shownItem = null;
function route() {
  const [id, view] = location.hash.slice(1).split('/');
  const item = data.items.find(i => i.id === decodeURIComponent(id));
  if (item) detail(item, views[view] ? view : 'summary'); else home();
  const now = item ? item.id : '';
  if (shownItem !== null && shownItem !== now) { scrollTo(0, 0); main.focus({preventScroll: true}); }
  shownItem = now;
}
wear();
addEventListener('hashchange', route);
route();
</script>
</body>
</html>
''';
````
