# Reference file: `tool/work.dart`

Write the fenced block below to `tool/work.dart` in the destination project, exactly as it is: no
reformatting, the same line endings (LF) and one final newline. Before any edit, its SHA-256
must be:

`b51cdaa1890ea803f32e522e6927586ef9143356d17dc70e35e911370f4d1cf2`

When to write it and which edits are allowed afterwards: [INDEX.md](INDEX.md).

````dart
// Tracked work: gates, checks and the dashboard for .project/work/. Rules: docs/WORKFLOW.md.
// Needs only the Dart SDK and Git. Run from the project: dart tool/work.dart help
//
// An approval is a record of what a person said, made by whoever runs this tool. The tool proves that
// the approved text has not changed since; it cannot prove who typed the command.
import 'dart:convert';
import 'dart:io';
import 'dart:typed_data';

import 'work_board.dart';

const _usage = '''
Tracked work (docs/WORKFLOW.md)

  new "<title>" [--ticket KEY] [--url URL] [--lane full|quick] [--by NAME]
  status [ID]                         what is happening and who acts next
  approve ID intent|plan|result --by NAME --quote "<their words>"
  move ID intent|plan|build|review|done|released|cancelled [--from BASE_BRANCH]
  log ID task|fix|change|test|proof|review|question|ticket|note "<text>" [--by NAME]
  set ID owner|lane|title|ticket|ticket-url|branch|base|pr|merge|delivery|release|blocked "<value>"
  check [ID]                          fail when an item skipped an approval or a required record
  check ID --ready                    problems to fix before asking for approval
  board [--open]                      write .project/work/board.html
  customize [--name TEXT] [--logo app|none|IMAGE] [--color auto|#RRGGBB] [--logo-background #RRGGBB] [--effects on|off]
                                      how the dashboard looks, for everyone on the project
  help                                show this text

Records the gates read:
  log ID task "T1 done; level=mid; model=<name>"     also: started, failed, reopened
  log ID proof "R1 pass: <test or manual check>"     also: fail
  log ID review "APPROVE; reviewMode: independent"   or: CHANGES REQUIRED
''';

const _stages = ['intent', 'plan', 'build', 'review', 'done', 'released'];
const _logTypes = {'task', 'fix', 'change', 'test', 'proof', 'review', 'question', 'ticket', 'note'};
const _settable = {
  'owner',
  'lane',
  'title',
  'ticket',
  'ticket-url',
  'branch',
  'base',
  'pr',
  'merge',
  'delivery',
  'release',
  'blocked', //
};
const _workDir = '.project/work';
const _placeholder = 'TODO(work)';
const _maxFileDiff = 40000;
const _maxItemDiff = 400000;

late final Directory _root;

void main(List<String> args) {
  try {
    _root = _findRoot();
    _run(args);
  } on _Problem catch (e) {
    stderr.writeln('work: ${e.message}');
    exitCode = 1;
  }
}

class _Problem implements Exception {
  const _Problem(this.message);
  final String message;
}

void _run(List<String> args) {
  final options = <String, String>{};
  final words = <String>[];
  for (var i = 0; i < args.length; i++) {
    if (args[i] == '--open' || args[i] == '--ready') {
      options[args[i].substring(2)] = 'yes';
    } else if (args[i].startsWith('--')) {
      if (i + 1 >= args.length) throw _Problem('${args[i]} needs a value');
      options[args[i].substring(2)] = args[++i];
    } else {
      words.add(args[i]);
    }
  }
  String word(int i, String name) => i < words.length ? words[i] : throw _Problem('missing $name (see: help)');
  switch (words.isEmpty ? 'help' : words.first) {
    case 'help':
      stdout.write(_usage);
    case 'new':
      _new(word(1, 'title'), options);
    case 'status':
      _status(words.length > 1 ? words[1] : null);
    case 'approve':
      _approve(_load(word(1, 'ID')), word(2, 'intent, plan or result'), options);
    case 'move':
      _move(_load(word(1, 'ID')), word(2, 'stage'), options);
    case 'log':
      final type = word(2, 'type');
      if (!_logTypes.contains(type)) throw _Problem('log type must be one of ${_logTypes.join(', ')}');
      final item = _load(word(1, 'ID'))..record(type, word(3, 'text'), options['by']);
      item.save();
      stdout.writeln('${item.id}: logged $type');
    case 'set':
      _set(_load(word(1, 'ID')), word(2, 'field'), word(3, 'value'), options);
    case 'check':
      options.containsKey('ready') ? _checkReady(_load(word(1, 'ID'))) : _check(words.length > 1 ? words[1] : null);
    case 'customize':
      _customize(options);
    case 'board':
      _board(open: options.containsKey('open'));
    default:
      throw _Problem('unknown command "${words.first}" (see: help)');
  }
}

// ---- Commands ---------------------------------------------------------------------------------

void _new(String title, Map<String, String> options) {
  final lane = options['lane'] ?? 'full';
  _requireLane(lane);
  final ticket = options['ticket'] ?? '';
  if (ticket.isNotEmpty && !RegExp(r'^[A-Za-z0-9][A-Za-z0-9_-]{0,39}$').hasMatch(ticket)) {
    throw const _Problem('--ticket must be a key such as APP-12 (letters, digits, - and _)');
  }
  _requireUrl(options['url'] ?? '');
  final cleanTitle = _oneLine(title);
  if (cleanTitle.isEmpty) throw const _Problem('the title is empty');
  final words = cleanTitle.toLowerCase().replaceAll(RegExp('[^a-z0-9]+'), '-');
  final cut = words.length > 40 ? words.lastIndexOf('-', 40) : words.length;
  var slug = words.substring(0, cut > 0 ? cut : 40);
  slug = slug.replaceAll(RegExp(r'^-+|-+$'), '');
  final id = '${ticket.isEmpty ? _now().substring(0, 10) : ticket}-${slug.isEmpty ? 'item' : slug}';
  final dir = Directory('${_root.path}/$_workDir/$id');
  if (dir.existsSync()) throw _Problem('$_workDir/$id already exists; continue it or choose another title');
  dir.createSync(recursive: true);
  _writeDefaults();
  final by = options['by'] ?? _gitUser();
  final item = _Item(id, {
    'title': cleanTitle,
    'lane': lane,
    'stage': lane == 'quick' ? 'plan' : 'intent',
    'owner': _name(by),
    'ticket': ticket,
    'ticket-url': options['url'] ?? '',
    for (final key in ['branch', 'base', 'head', 'pr', 'merge', 'release', 'blocked']) key: '',
  }, []);
  item.createDocs();
  item.record('created', '$lane lane', null);
  item.save();
  stdout.writeln('Created $_workDir/$id (${item.lane} lane). Next: ${item.next.text}');
}

void _approve(_Item item, String what, Map<String, String> options) {
  if (!const {'intent', 'plan', 'result'}.contains(what)) throw const _Problem('approve intent, plan or result');
  if (what == 'intent' && item.quick) throw const _Problem('the quick lane has no intent file; approve the plan');
  final by = _name(options['by'] ?? '');
  final quote = _oneLine(options['quote'] ?? '');
  if (by.isEmpty || quote.isEmpty) {
    throw const _Problem('an approval needs --by and --quote with the words the person used');
  }
  final problems = [
    if (what == 'plan') ...item.gates('plan'),
    if (what == 'result') ...[if (item.stage != 'review') 'the item is not in review', ...item.gates('review')],
    ...item.docProblems(what),
    if (!item.quick && _settings()['secondApprover'] == true && by.toLowerCase() == item.owner.toLowerCase())
      'the full lane needs approval from someone other than the owner, ${item.owner}',
  ];
  _stop('$what cannot be approved', problems);
  item.record('approved-$what', 'version=${item.version(what)}; "$quote"', by);
  item.save();
  stdout.writeln('${item.id}: $what approved by $by. Next: ${item.next.text}');
}

void _move(_Item item, String target, Map<String, String> options) {
  if (target != 'cancelled' && !_stages.contains(target)) {
    throw _Problem('stage must be one of ${[..._stages, 'cancelled'].join(', ')}');
  }
  if (item.quick && target == 'intent') {
    throw const _Problem('the quick lane starts at plan; set the lane to full first');
  }
  final forward = target != 'cancelled' && _stages.indexOf(target) > _stages.indexOf(item.stage);
  if (forward) {
    if (item.blocked.isNotEmpty) throw _Problem('${item.id} is blocked: ${item.blocked}');
    if (target == 'build') _useBranch(item, options['from']);
    if (target == 'done') item.fields['head'] = _git(['rev-parse', '--verify', '-q', item.tip ?? 'HEAD']) ?? '';
    _stop('cannot move to $target', item.gates(target));
  }
  final from = item.stage;
  item.fields['stage'] = target;
  item.record('stage', '$from to $target', options['by']);
  item.save();
  stdout.writeln('${item.id}: $from to $target. Next: ${item.next.text}');
}

void _useBranch(_Item item, String? from) {
  final current = _git(['branch', '--show-current']) ?? '';
  final main = _mainBranch();
  if (current.isEmpty || current == 'main' || current == 'master' || current == main?.replaceFirst('origin/', '')) {
    throw const _Problem('create and switch to a work branch before building');
  }
  if (item.fields['branch'] == current && item.fields['base']!.isNotEmpty) return;
  final start = from ?? main;
  final base = start == null ? null : _git(['merge-base', 'HEAD', start]);
  if (base == null) throw const _Problem('cannot find where this branch started; pass --from <branch>');
  item.fields['branch'] = current;
  item.fields['base'] = base;
}

void _set(_Item item, String field, String value, Map<String, String> options) {
  if (!_settable.contains(field)) throw _Problem('field must be one of ${_settable.join(', ')}');
  if (value.contains(RegExp(r'[\r\n]'))) throw const _Problem('a field is a single line');
  final clean = value.trim();
  if (field == 'lane') _requireLane(clean);
  if (field == 'ticket-url' || field == 'pr') _requireUrl(clean);
  if ((field == 'title' || field == 'owner') && clean.isEmpty) throw _Problem('$field cannot be empty');
  if (const {'branch', 'base', 'merge'}.contains(field) && clean.startsWith('-')) throw _Problem('invalid $field');
  item.fields[field] = field == 'owner' ? _name(clean) : clean;
  if (field == 'lane') {
    item.fields['stage'] = item.quick ? 'plan' : 'intent';
    item.createDocs();
  }
  item.record('set', '$field = ${clean.isEmpty ? '(empty)' : clean}', options['by']);
  item.save();
  stdout.writeln('${item.id}: $field updated. Next: ${item.next.text}');
}

void _status(String? id) {
  final items = id == null ? _localItems(stdout.writeln) : [_load(id)];
  if (id == null) items.removeWhere((i) => const {'released', 'cancelled'}.contains(i.stage));
  if (items.isEmpty) stdout.writeln('No open work items.');
  for (final item in items) {
    final who = item.next.user ? 'WAITING ON YOU' : 'next';
    stdout.writeln('${item.id} [${item.stage}, ${item.lane}] $who: ${item.next.text}');
    if (id == null) continue;
    stdout.writeln('title: ${item.title}');
    for (final task in item.tasks) {
      stdout.writeln('${task.id} ${item.taskState(task.id)} (${task.level}): ${task.title}');
    }
    for (final event in item.events.reversed.take(5)) {
      stdout.writeln(event.line);
    }
  }
}

/// Problems to fix before asking a person to approve, so the file they read is the one approved.
void _checkReady(_Item item) {
  final what = item.stage == 'intent' ? 'intent' : 'plan';
  _stop('$what is not ready for approval', item.docProblems(what));
  stdout.writeln('${item.id}: $what is ready to be approved');
}

void _check(String? id) {
  var failed = false;
  void fail(String message) {
    failed = true;
    stdout.writeln('FAIL $message');
  }

  final items = id == null ? _localItems(fail) : [_load(id)];
  for (final item in items) {
    if (item.stage == 'cancelled') continue;
    for (final problem in item.gates(item.stage)) {
      fail('${item.id}: $problem');
    }
  }
  if (failed) {
    exitCode = 1;
  } else {
    stdout.writeln('Work items checked: ${items.length}, no problems');
  }
}

// ---- Items ------------------------------------------------------------------------------------

typedef _Next = ({bool user, String text});

class _Event {
  _Event(this.at, this.type, this.by, this.text);
  final String at, type, by, text;
  static final pattern = RegExp(r'^- (\S+) \| ([a-z-]+) \| ([^|]*) \| (.*)$');
  String get line => '- $at | $type | $by | $text';
  Map<String, Object?> toJson() => {'at': at, 'type': type, 'by': by, 'text': text};
}

class _Requirement {
  _Requirement(this.id, this.text);
  final String id, text;
  String proof = '';
}

class _Question {
  _Question(this.id, this.text, {required this.blocking});
  final String id, text;
  final bool blocking;
  String answer = '', fallback = '';
}

class _Task {
  _Task(this.id, this.title);
  final String id, title;
  final Map<String, String> fields = {};
  String field(String name) => fields[name] ?? '';
  List<String> ids(String name, String prefix) =>
      RegExp('\\b$prefix\\d+\\b').allMatches(field(name)).map((m) => m.group(0)!).toList();
  String get level => field('Level').toLowerCase();
}

class _Item {
  _Item(this.id, this.fields, this.events, {this.intent = '', this.plan = '', this.source = ''});

  factory _Item.parse(String id, String log, String intent, String plan, {String source = ''}) {
    final lines = const LineSplitter().convert(log);
    final end = lines.length > 1 && lines.first.trim() == '---' ? lines.indexOf('---', 1) : -1;
    if (end < 0) throw _Problem('$id: log.md has no --- header');
    final fields = <String, String>{};
    for (final line in lines.sublist(1, end)) {
      final colon = line.indexOf(':');
      if (colon > 0) fields[line.substring(0, colon).trim()] = line.substring(colon + 1).trim();
    }
    for (final key in ['title', 'lane', 'stage', 'owner']) {
      if ((fields[key] ?? '').isEmpty) throw _Problem('$id: log.md header lacks $key');
    }
    if (fields['stage'] != 'cancelled' && !_stages.contains(fields['stage'])) {
      throw _Problem('$id: unknown stage "${fields['stage']}"');
    }
    if (!const {'full', 'quick'}.contains(fields['lane'])) throw _Problem('$id: unknown lane "${fields['lane']}"');
    final events = [
      for (final line in lines.skip(end + 1))
        if (_Event.pattern.firstMatch(line) case final m?)
          _Event(m.group(1)!, m.group(2)!, m.group(3)!.trim(), m.group(4)!),
    ];
    return _Item(id, fields, events, intent: _lf(intent), plan: _lf(plan), source: source);
  }

  final String id, source;
  final Map<String, String> fields;
  final List<_Event> events;
  String intent, plan;

  String get title => fields['title']!;
  String get lane => fields['lane']!;
  String get stage => fields['stage']!;
  String get owner => fields['owner']!;
  String get blocked => fields['blocked'] ?? '';
  bool get quick => lane == 'quick';
  String get updated => events.isEmpty ? '' : events.last.at;
  String get _dir => '${_root.path}/$_workDir/$id';

  late final List<_Requirement> requirements = _parseRequirements(quick ? plan : intent);
  late final List<_Question> questions = _parseQuestions(quick ? plan : intent);
  late final List<_Task> tasks = _parseTasks(plan);

  void createDocs() {
    void create(String name, String text) {
      final file = File('$_dir/$name');
      if (!file.existsSync()) file.writeAsStringSync(text);
    }

    if (quick) {
      create('plan.md', _quickTemplate(title));
    } else {
      create('intent.md', _intentTemplate(title));
      create('plan.md', _planTemplate(title));
    }
    intent = _read('$_dir/intent.md');
    plan = _read('$_dir/plan.md');
  }

  void record(String type, String text, String? by) =>
      events.add(_Event(_now(), type, _name(by ?? _actor()), _oneLine(text)));

  void save() {
    final header = [for (final MapEntry(:key, :value) in fields.entries) '$key: $value'.trimRight()];
    final text = ['---', ...header, '---', '', '# Log: $title', '', for (final e in events) e.line, ''].join('\n');
    final file = File('$_dir/log.md');
    // Keep anything a person added that is not an event, so a save never drops their notes.
    final kept = file.existsSync() ? _extraNotes(_lf(file.readAsStringSync())) : '';
    file.writeAsStringSync(kept.isEmpty ? text : '$text\n$kept\n');
  }

  String version(String what) => what == 'result' ? 'intent and plan' : _hash(what == 'intent' ? intent : plan);

  int lastIndex(Set<String> types) => events.lastIndexWhere((e) => types.contains(e.type));

  String taskState(String task) {
    for (final event in events.reversed) {
      if (event.type != 'task') continue;
      final match = RegExp(r'^(T\d+) (started|done|failed|reopened)\b').firstMatch(event.text);
      if (match?.group(1) == task) return match!.group(2)!;
    }
    return 'waiting';
  }

  /// The latest recorded proof for a requirement: pass, fail or empty.
  (String, String) proof(String requirement) {
    for (final event in events.reversed) {
      if (event.type != 'proof') continue;
      final match = RegExp(r'^(R\d+) (pass|fail)\b:?\s*(.*)$').firstMatch(event.text);
      if (match?.group(1) == requirement) return (match!.group(2)!, match.group(3)!);
    }
    return ('', '');
  }

  String? approvalProblem(String what) {
    final index = lastIndex({'approved-$what'});
    if (index < 0) return '$what is not approved';
    if (what == 'result') {
      return index < lastIndex(const {'task', 'fix', 'change', 'approved-plan'})
          ? 'result is not approved since the last change'
          : null;
    }
    if (!events[index].text.startsWith('version=${version(what)};')) return '$what changed after approval';
    if (what == 'plan' && !quick && index < lastIndex(const {'approved-intent'})) {
      return 'plan was approved before the current intent; approve it again';
    }
    return null;
  }

  /// What the document itself still lacks before anyone can approve it.
  List<String> docProblems(String what) {
    if (what == 'result') {
      return [
        for (final r in requirements)
          if (proof(r.id).$1 != 'pass') '${r.id} has no passing proof',
      ];
    }
    final text = what == 'intent' ? intent : plan;
    return [
      if (text.isEmpty) '$what.md is missing',
      if (text.contains(_placeholder)) '$what.md still has $_placeholder parts',
      if (what == 'intent' || quick) ...[
        if (requirements.isEmpty) 'no requirements (write them as "- R1: ...")',
        ..._duplicates(requirements.map((r) => r.id)),
        for (final r in requirements)
          if (r.proof.isEmpty) '${r.id} does not say how it is proven (Proof: ...)',
        for (final q in questions)
          if (q.blocking && q.answer.isEmpty)
            '${q.id} needs an answer: ${q.text}'
          else if (q.answer.isEmpty && q.fallback.isEmpty)
            '${q.id} needs a suggested default or an answer',
      ],
      if (what == 'plan') ..._planProblems(),
    ];
  }

  List<String> _planProblems() {
    final known = {for (final t in tasks) t.id};
    final covered = {for (final t in tasks) ...t.ids('Requirements', 'R')};
    final wanted = {for (final r in requirements) r.id};
    return [
      if (tasks.isEmpty) 'no tasks (write them as "### T1: ...")',
      ..._duplicates(tasks.map((t) => t.id)),
      for (final r in wanted.difference(covered)) '$r is not covered by any task',
      for (final r in covered.difference(wanted)) '$r is used by a task but is not a requirement',
      for (final t in tasks) ...[
        if (!const {'low', 'mid', 'high'}.contains(t.level)) '${t.id}: level "${t.level}" must be low, mid or high',
        if (t.ids('Requirements', 'R').isEmpty) '${t.id}: names no requirement',
        if (t.field('Files').isEmpty) '${t.id}: names no files',
        if (t.field('Tests').isEmpty) '${t.id}: names no tests (or "none: reason")',
        for (final after in t.ids('After', 'T'))
          if (!known.contains(after)) '${t.id}: waits for unknown task $after',
      ],
      if (_hasCycle()) 'tasks wait for each other in a cycle',
    ];
  }

  bool _hasCycle() {
    final open = {for (final t in tasks) t.id: t.ids('After', 'T').toSet()};
    open.updateAll((_, after) => after.intersection(open.keys.toSet()));
    while (open.isNotEmpty) {
      final ready = open.keys.where((t) => open[t]!.isEmpty).toSet();
      if (ready.isEmpty) return true;
      open.removeWhere((t, _) => ready.contains(t));
      open.updateAll((_, after) => after.difference(ready));
    }
    return false;
  }

  /// Everything that must hold for the item to be in [target], including all earlier stages.
  List<String> gates(String target) {
    final reached = _stages.indexOf(target);
    bool at(String stage) => reached >= _stages.indexOf(stage);
    final review = events.lastIndexWhere((e) => e.type == 'review');
    return [
      if (at('plan') && !quick) ?approvalProblem('intent'),
      if (at('build')) ...[
        ?approvalProblem('plan'),
        if ((fields['branch'] ?? '').isEmpty) 'no work branch is recorded',
      ],
      if (at('review')) ...[
        for (final t in tasks)
          if (taskState(t.id) != 'done') '${t.id} is not done',
        if (review < 0 || !events[review].text.startsWith('APPROVE'))
          'no architect review with APPROVE'
        else if (review < lastIndex(const {'task', 'fix', 'change'}))
          'no architect review since the last change',
      ],
      if (at('done')) ...[...docProblems('result'), ?approvalProblem('result')],
      if (at('released') && (fields['release'] ?? '').isEmpty)
        'no release version is recorded (set ID release X.Y.Z+N)',
    ];
  }

  _Next get next {
    if (blocked.isNotEmpty) return (user: true, text: 'Blocked: $blocked');
    switch (stage) {
      case 'intent':
        final open = questions.where((q) => q.blocking && q.answer.isEmpty).length;
        if (open > 0) return (user: true, text: 'Answer $open question${open == 1 ? '' : 's'}');
        if (docProblems('intent').isNotEmpty) return (user: false, text: 'Finish the intent');
        if (approvalProblem('intent') != null) return (user: true, text: 'Approve the intent');
        return (user: false, text: 'Write the plan');
      case 'plan':
        if (!quick && approvalProblem('intent') != null) return (user: true, text: 'Approve the changed intent');
        final open = quick ? questions.where((q) => q.blocking && q.answer.isEmpty).length : 0;
        if (open > 0) return (user: true, text: 'Answer $open question${open == 1 ? '' : 's'}');
        if (docProblems('plan').isNotEmpty) return (user: false, text: 'Finish the plan');
        if (approvalProblem('plan') != null) return (user: true, text: 'Approve the plan');
        return (user: false, text: 'Create the branch and start building');
      case 'build':
        final stale = gates('build');
        if (stale.isNotEmpty) return (user: true, text: 'Approve again: ${stale.first}');
        final waiting = tasks.where((t) => taskState(t.id) != 'done').toList();
        if (waiting.isNotEmpty) {
          return (
            user: false,
            text: 'Build ${waiting.first.id} (${tasks.length - waiting.length} of ${tasks.length} done)',
          );
        }
        return (user: false, text: gates('review').isEmpty ? 'Hand over for your review' : 'Run the architect review');
      case 'review':
        if (gates('review').isNotEmpty) return (user: false, text: 'Repeat the architect review');
        final missing = docProblems('result');
        if (missing.isNotEmpty) return (user: true, text: 'Test the result; ${missing.first}');
        if (approvalProblem('result') != null) return (user: true, text: 'Test the result and confirm it');
        return (user: false, text: 'Close the item');
      case 'done':
        final delivery = fields['delivery'] ?? '';
        if ((fields['pr'] ?? '').isEmpty && (fields['merge'] ?? '').isEmpty) {
          if (delivery.isNotEmpty) return (user: false, text: 'Merge when wanted: $delivery');
          return (user: true, text: 'Choose: open a PR, merge, branch from this one, or leave it');
        }
        return (user: false, text: 'Record the release version when it ships');
      default:
        return (user: false, text: 'Nothing left to do');
    }
  }

  /// The commit to read history from: the recorded head once done, else the branch tip.
  String? get tip {
    final head = fields['head'] ?? '';
    if (_reached('done') && head.isNotEmpty && _commit(head) != null) return head;
    final branch = fields['branch'] ?? '';
    if (branch.isEmpty) return null;
    return _commit('refs/heads/$branch') ?? _commit('refs/remotes/origin/$branch');
  }

  bool _reached(String target) => _stages.indexOf(stage) >= _stages.indexOf(target);

  Map<String, Object?> toJson() => {
    'id': id,
    ...fields,
    'source': source,
    'updated': updated,
    'intent': intent,
    'plan': plan,
    'next': {'user': next.user, 'text': next.text},
    'approvals': {
      for (final what in ['intent', 'plan', 'result']) what: approvalProblem(what),
    },
    'problems': stage == 'cancelled' ? <String>[] : gates(stage),
    'requirements': [
      for (final r in requirements)
        {
          'id': r.id,
          'text': r.text,
          'proof': r.proof,
          'result': proof(r.id).$1,
          'evidence': proof(r.id).$2,
          'tasks': [
            for (final t in tasks)
              if (t.ids('Requirements', 'R').contains(r.id)) t.id,
          ],
        },
    ],
    'questions': [
      for (final q in questions)
        {'id': q.id, 'text': q.text, 'blocking': q.blocking, 'answer': q.answer, 'default': q.fallback},
    ],
    'tasks': [
      for (final t in tasks)
        {
          'id': t.id,
          'title': t.title,
          'level': t.level,
          'state': taskState(t.id),
          'files': t.field('Files'),
          'tests': t.field('Tests'),
          'after': t.ids('After', 'T'),
          'requirements': t.ids('Requirements', 'R'),
        },
    ],
    'events': [for (final e in events) e.toJson()],
    ..._history(),
  };

  Map<String, Object?> _history() {
    final base = fields['base'] ?? '', merge = fields['merge'] ?? '';
    var from = base.isEmpty ? null : _commit(base), to = tip;
    if ((from == null || to == null) && merge.isNotEmpty && _commit(merge) != null) {
      from = _commit('$merge^');
      to = _commit(merge);
    }
    if (from == null || to == null) {
      return {'commits': <Object>[], 'files': <Object>[], 'uncommitted': 0};
    }
    const scope = ['--', ':(top)', ':(exclude)$_workDir'];
    final log = _git(['log', '--format=%H%x1f%an%x1f%aI%x1f%s', '$from..$to', ...scope]) ?? '';
    final here = _git(['branch', '--show-current']) == fields['branch'] && !_reached('done');
    final dirty = here ? _git(['status', '--porcelain', '-uall', ...scope]) ?? '' : '';
    return {
      'commits': [
        for (final line in const LineSplitter().convert(log))
          if (line.split('\x1f') case [final sha, final author, final at, final subject])
            {'sha': sha, 'author': author, 'at': at, 'subject': subject},
      ],
      'files': _changedFiles('$from...$to', scope),
      'uncommitted': const LineSplitter().convert(dirty).length,
    };
  }
}

List<Map<String, Object?>> _changedFiles(String range, List<String> scope) {
  const plain = ['--no-color', '--no-ext-diff', '--no-textconv', '--no-renames'];
  final stats = (_git(['diff', ...plain, '--numstat', '-z', range, ...scope]) ?? '').split('\x00');
  final patch = _git(['diff', ...plain, range, ...scope]) ?? '';
  // Both commands list the files in the same order; patch content lines never start with "diff --git".
  final patches = patch.split(RegExp('^(?=diff --git )', multiLine: true)).where((p) => p.isNotEmpty).toList();
  final files = <Map<String, Object?>>[];
  var budget = _maxItemDiff;
  for (final stat in stats) {
    final parts = stat.split('\t');
    if (parts.length < 3) continue;
    var diff = files.length < patches.length ? patches[files.length] : '';
    final limit = budget < _maxFileDiff ? budget : _maxFileDiff;
    if (diff.length > limit) diff = '${diff.substring(0, limit)}\n[diff shortened; see it in Git]';
    budget -= diff.length < budget ? diff.length : budget;
    files.add({'path': parts.sublist(2).join('\t'), 'added': parts[0], 'removed': parts[1], 'diff': diff});
  }
  return files;
}

// ---- Documents --------------------------------------------------------------------------------

List<_Requirement> _parseRequirements(String text) => [
  for (final (head, parts) in _listItems(text, RegExp(r'^- (R\d+): *(.*)$'), const {'Proof'}))
    _Requirement(head.group(1)!, parts['']!)..proof = parts['Proof'] ?? '',
];

List<_Question> _parseQuestions(String text) => [
  for (final (head, parts) in _listItems(text, RegExp(r'^- (Q\d+)(?: \[(\w+)\])?: *(.*)$'), const {
    'Answer',
    'Default',
  }))
    // An unlabeled question blocks: silence must not turn into a guess.
    _Question(head.group(1)!, parts['']!, blocking: head.group(2) != 'default')
      ..answer = parts['Answer'] ?? ''
      ..fallback = parts['Default'] ?? '',
];

List<_Task> _parseTasks(String text) {
  final found = <_Task>[];
  var inTask = false, nested = false;
  String? field;
  for (final line in const LineSplitter().convert(text)) {
    if (RegExp(r'^### (T\d+): *(.*)$').firstMatch(line) case final m?) {
      found.add(_Task(m.group(1)!, m.group(2)!));
      inTask = true;
      field = null;
    } else if (line.startsWith('#')) {
      inTask = false;
    } else if (inTask) {
      final text = line.trim();
      if (RegExp(r'^- (\w+): *(.*)$').firstMatch(line) case final m?) {
        found.last.fields[field = m.group(1)!] = m.group(2)!.trim();
        nested = m.group(2)!.trim().isEmpty;
      } else if (text.isEmpty || !line.startsWith(' ')) {
        field = null;
      } else if (field != null) {
        // Wrapped text belongs to the field. Nested points do only when the field itself is empty;
        // otherwise they are details under a complete value.
        final point = text.startsWith('- ');
        if (point && !nested) {
          field = null;
        } else {
          found.last.fields[field] = _join(found.last.fields[field]!, point ? text.substring(2) : text);
        }
      }
    }
  }
  return found;
}

/// List items whose first line matches [start], with their text under '' and under each of [keys].
/// Wrapped lines are joined. The last group of [start] is the item's own text.
Iterable<(RegExpMatch, Map<String, String>)> _listItems(String text, RegExp start, Set<String> keys) sync* {
  RegExpMatch? head;
  var parts = <String, String>{};
  String? key;
  for (final line in const LineSplitter().convert(text)) {
    if (start.firstMatch(line) case final m?) {
      if (head != null) yield (head, parts);
      head = m;
      parts = {key = '': m.group(m.groupCount)!.trim()};
    } else if (line.trim().isEmpty) {
      key = null;
    } else if (!line.startsWith(' ')) {
      if (head != null) yield (head, parts);
      head = null;
    } else if (head != null) {
      final found = keys.where((k) => line.trim().startsWith('$k:')).firstOrNull;
      if (found != null) {
        parts[key = found] = _after(line);
      } else if (key != null) {
        parts[key] = _join(parts[key]!, line.trim());
      }
    }
  }
  if (head != null) yield (head, parts);
}

String _join(String a, String b) => a.isEmpty ? b : '$a $b';

String _after(String line) => line.substring(line.indexOf(':') + 1).trim();

List<String> _duplicates(Iterable<String> ids) {
  final seen = <String>{};
  return [
    for (final id in ids)
      if (!seen.add(id)) '$id is used twice',
  ];
}

String _extraNotes(String log) {
  final lines = const LineSplitter().convert(log);
  final end = lines.indexOf('---', 1);
  return lines.skip(end + 1).where((l) => !_Event.pattern.hasMatch(l) && !l.startsWith('# Log: ')).join('\n').trim();
}

const _questionsTemplate =
    '''
## Open questions

Blocking: product, data, security or cost choices only the owner can make.
Default: small choices; approving this file accepts the suggested default.

- Q1 [blocking]: $_placeholder question, or delete this line
  Answer:
- Q2 [default]: $_placeholder question, or delete this line
  Default: $_placeholder
  Answer:
''';

const _requirementsTemplate =
    '''
## Requirements

- R1: $_placeholder what must be true when this is done
  Proof: $_placeholder automated test or manual check
''';

const _tasksTemplate =
    '''
## Tasks

### T1: $_placeholder

- Requirements: R1
- Files: $_placeholder
- Tests: $_placeholder
- Level: mid
- After: none
''';

String _intentTemplate(String title) =>
    '''
# Intent: $title

## Request

$_placeholder what was asked, in the owner's terms. Link the ticket; copy no private details.

## Goal and users

$_placeholder

$_requirementsTemplate
## Out of scope

$_placeholder

$_questionsTemplate''';

String _planTemplate(String title) =>
    '''
# Plan: $title

## Approach

$_placeholder change class, architect PLAN summary, screen brief for UI, risks and rollback.

$_tasksTemplate
## Ticket subtasks

$_placeholder copy-ready subtasks, created ticket keys, or "None".
''';

String _quickTemplate(String title) =>
    '''
# Quick change: $title

## Problem and cause

$_placeholder

$_requirementsTemplate
$_tasksTemplate
$_questionsTemplate''';

// ---- Dashboard --------------------------------------------------------------------------------

void _board({required bool open}) {
  final problems = <String>[];
  final newest = <String, _Item>{};
  void offer(_Item item) {
    final known = newest[item.id];
    if (known == null || item.updated.compareTo(known.updated) > 0) newest[item.id] = item;
  }

  _localItems(problems.add).forEach(offer);
  _branchItems().forEach(offer);
  final items = newest.values.toList()..sort((a, b) => b.updated.compareTo(a.updated));
  _writeDefaults();
  final data = {
    'brand': _brand(problems),
    'generated': _now(),
    'branch': _git(['branch', '--show-current']) ?? '',
    'items': [for (final item in items) item.toJson()],
    'problems': problems,
  };
  // "<" is the only character that could end the script element; the page renders data as text only.
  final json = jsonEncode(data).replaceAll('<', r'\u003c');
  final file = File('${_root.path}/$_workDir/board.html');
  file.writeAsStringSync(boardPage.replaceFirst('{}</script>', '$json</script>'));
  stdout.writeln('Wrote ${file.path} (${items.length} items)');
  if (!open) return;
  final (command, arguments) = switch (Platform.operatingSystem) {
    'macos' => ('open', [file.path]),
    'windows' => ('explorer', [file.path.replaceAll('/', r'\')]),
    _ => ('xdg-open', [file.path]),
  };
  try {
    Process.runSync(command, arguments);
  } on ProcessException {
    stdout.writeln('Open the file in a browser.');
  }
}

// ---- Dashboard look ---------------------------------------------------------------------------

const _maxLogo = 1000000;
const _imageTypes = {
  'png': 'image/png', 'jpg': 'image/jpeg', 'jpeg': 'image/jpeg', 'webp': 'image/webp', //
  'gif': 'image/gif', 'svg': 'image/svg+xml',
};

/// Flutter's own icons from `flutter create`: an app that still has them has no icon to show yet.
const _stockIcons = {
  '1cc28fb4ff389af8',
  '25b98cf0ac669cff',
  '31e6ae51786d7700',
  '400a13aa612b751f',
  '4853adaf7f5cb89c',
  '6384c95103bb8634',
  '68c772d4d3c240b7',
  '840a17178429bbc7',
  '8968fa8a28d92051',
  '915b2fc280821f44',
  '91defd01fe5f1ed9',
  'a8370db32a1276a5',
  'b5f69b2adbe5c123',
  'bc538e3168e8b44d',
  'be76cc467b4c6bf5',
  'c5029d00d372771f',
  'c66ae6241c1a8257',
  'cdf892969adbe97f',
  'efac8aedb0073461',
  'f161bb28ecd4a328',
  'f18d5a2d0757b377',
  'f37a8700e3aaba48',
  'ffd79c701992bc1f', //
};

void _customize(Map<String, String> options) {
  final look = {
    for (final (option, key) in const [
      ('name', 'name'),
      ('logo', 'logo'),
      ('color', 'color'),
      ('logo-background', 'logoBackground'),
    ])
      if (options[option] case final value?) key: _oneLine(value),
  };
  final effects = options['effects'];
  if (!const {null, 'on', 'off'}.contains(effects)) throw const _Problem('--effects must be on or off');
  if (look.isEmpty && effects == null) {
    throw const _Problem('choose what to change: --name, --logo, --color, --logo-background or --effects');
  }
  if (look['logo'] case final logo? when !const {'app', 'none', ''}.contains(logo)) _image(logo);
  for (final key in ['color', 'logoBackground']) {
    if (look[key] case final color? when !const {'auto', ''}.contains(color)) look[key] = _color(color);
  }
  _writeDefaults();
  final settings = _settings();
  settings['dashboard'] = {..._look(settings), ...look, if (effects != null) 'effects': effects == 'on'};
  File('${_root.path}/$_workDir/settings.json')
      .writeAsStringSync('${const JsonEncoder.withIndent('  ').convert(settings)}\n');
  _board(open: options.containsKey('open'));
}

Map<String, Object?> _look(Map<String, Object?> settings) => switch (settings['dashboard']) {
  final Map<String, Object?> look => look,
  _ => {},
};

/// The name, logo and color to show. A value that can't be used is reported and left out, so the
/// dashboard still opens.
Map<String, Object> _brand(List<String> problems) {
  final look = _look(_settings());
  String text(String key) => switch (look[key]) {
    final String value => _oneLine(value),
    _ => '',
  };
  String usable(String Function() read) {
    try {
      return read();
    } on _Problem catch (e) {
      problems.add('$_workDir/settings.json, dashboard: ${e.message}');
      return '';
    }
  }

  final logo = text('logo'), color = text('color'), background = text('logoBackground');
  return {
    'name': text('name').isEmpty ? _appName() : text('name'),
    'logo': usable(() => logo == 'none' ? '' : (logo.isEmpty || logo == 'app' ? _appIcon() : _image(logo))),
    'color': usable(() => color.isEmpty || color == 'auto' ? '' : _color(color)),
    'logoBackground': usable(() => background.isEmpty || background == 'auto' ? '' : _color(background)),
    'effects': look['effects'] != false,
  };
}

String _appName() {
  final name = RegExp(r'^name:\s*(\w+)', multiLine: true).firstMatch(_read('${_root.path}/pubspec.yaml'))?.group(1);
  final words = (name ?? _root.path.split(Platform.pathSeparator).last).replaceAll('_', ' ').trim();
  return words.isEmpty ? 'Project' : words[0].toUpperCase() + words.substring(1);
}

String _color(String text) {
  final digits = RegExp(r'^#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$').firstMatch(text)?.group(1)!.toLowerCase();
  if (digits == null) throw _Problem('"$text" is not a color such as #0a7d6b');
  return '#${digits.length == 6 ? digits : digits.split('').map((d) => '$d$d').join()}';
}

/// An image inside the project as a data URL, so the page stays one file.
String _image(String path) {
  final type = _imageTypes[path.split('.').last.toLowerCase()];
  if (type == null) throw _Problem('the logo must be one of ${_imageTypes.keys.join(', ')}: $path');
  final file = File(File(path).isAbsolute ? path : '${_root.path}/$path');
  if (!file.existsSync()) throw _Problem('the logo was not found: $path');
  // Settings are shared through Git; they must not be able to copy a file from elsewhere into the page.
  final root = _root.resolveSymbolicLinksSync() + Platform.pathSeparator;
  if (!file.resolveSymbolicLinksSync().startsWith(root)) throw _Problem('keep the logo inside the project: $path');
  if (file.lengthSync() > _maxLogo) throw _Problem('the logo is over 1 MB; use a smaller image: $path');
  return 'data:$type;base64,${base64Encode(file.readAsBytesSync())}';
}

/// The app's launcher icon, or empty while the app still has Flutter's.
String _appIcon() {
  for (final folder in const [
    'ios/Runner/Assets.xcassets/AppIcon.appiconset',
    'web/icons',
    'macos/Runner/Assets.xcassets/AppIcon.appiconset',
    'android/app/src/main/res/mipmap-xxxhdpi',
  ]) {
    final dir = Directory('${_root.path}/$folder');
    if (!dir.existsSync()) continue;
    final sizes = <(int, String)>[];
    for (final file in dir.listSync(followLinks: false).whereType<File>()) {
      final name = file.uri.pathSegments.last;
      final maskable = name.contains('maskable') || name.contains('foreground') || name.contains('background');
      if (maskable || !name.endsWith('.png') || file.lengthSync() > _maxLogo) continue;
      final bytes = file.readAsBytesSync();
      if (bytes.length < 24 || _stockIcons.contains(_hashBytes(bytes))) continue;
      sizes.add((ByteData.sublistView(bytes).getUint32(16), '$folder/$name'));
    }
    if (sizes.isEmpty) continue;
    // Sharp at the size it is shown, without carrying the 1024-pixel store image.
    sizes.sort((a, b) => a.$1.compareTo(b.$1));
    return _image(sizes.firstWhere((s) => s.$1 >= 180, orElse: () => sizes.last).$2);
  }
  return '';
}

List<_Item> _localItems(void Function(String) problem) {
  final dir = Directory('${_root.path}/$_workDir');
  if (!dir.existsSync()) return [];
  final items = <_Item>[];
  final folders = dir.listSync().whereType<Directory>().toList()..sort((a, b) => a.path.compareTo(b.path));
  for (final folder in folders) {
    try {
      items.add(_load(folder.uri.pathSegments.lastWhere((s) => s.isNotEmpty)));
    } on _Problem catch (e) {
      problem(e.message);
    }
  }
  return items;
}

/// Items on every local and fetched branch, so a teammate's unmerged work shows up.
Iterable<_Item> _branchItems() sync* {
  final refs = _git(['for-each-ref', '--format=%(refname)', 'refs/heads', 'refs/remotes']) ?? '';
  final blobs = <String, String>{};
  final seen = <String>{};
  String read(String? sha) => sha == null ? '' : blobs[sha] ??= _git(['cat-file', 'blob', sha], trim: false) ?? '';
  for (final ref in const LineSplitter().convert(refs)) {
    if (ref.endsWith('/HEAD')) continue;
    final docs = <String, Map<String, String>>{};
    for (final entry in (_git(['ls-tree', '-r', '-z', ref, '--', '$_workDir/']) ?? '').split('\x00')) {
      final match = RegExp(r'^\d+ blob ([0-9a-f]+)\t(.+)$').firstMatch(entry);
      final parts = match?.group(2)!.split('/') ?? const [];
      if (parts.length == 4) (docs[parts[2]] ??= {})[parts[3]] = match!.group(1)!;
    }
    for (final MapEntry(key: id, value: files) in docs.entries) {
      if (!files.containsKey('log.md') || !seen.add('$id ${files.values.join(' ')}')) continue;
      final source = ref.replaceFirst(RegExp('^refs/(heads|remotes)/'), '');
      try {
        yield _Item.parse(id, read(files['log.md']), read(files['intent.md']), read(files['plan.md']), source: source);
      } on _Problem {
        continue; // Reported by check on that branch.
      }
    }
  }
}

// ---- Files, Git and small helpers -------------------------------------------------------------

_Item _load(String id) {
  if (!RegExp(r'^[A-Za-z0-9][\w.-]*$').hasMatch(id)) throw _Problem('invalid item ID "$id"');
  final work = Directory('${_root.path}/$_workDir');
  var name = id;
  if (!Directory('${work.path}/$id').existsSync()) {
    final matches = [
      if (work.existsSync())
        for (final dir in work.listSync().whereType<Directory>())
          if (dir.uri.pathSegments.lastWhere((s) => s.isNotEmpty) case final n when n.startsWith('$id-')) n,
    ];
    if (matches.length != 1) {
      throw _Problem(matches.isEmpty ? 'no work item "$id"' : '"$id" matches ${matches.join(', ')}');
    }
    name = matches.single;
  }
  final dir = '${work.path}/$name';
  if (!File('$dir/log.md').existsSync()) throw _Problem('$name: log.md is missing');
  return _Item.parse(name, _read('$dir/log.md'), _read('$dir/intent.md'), _read('$dir/plan.md'));
}

String _read(String path) => File(path).existsSync() ? _lf(File(path).readAsStringSync()) : '';

void _writeDefaults() {
  void create(String name, String text) {
    final file = File('${_root.path}/$_workDir/$name');
    if (!file.existsSync()) file.writeAsStringSync(text);
  }

  Directory('${_root.path}/$_workDir').createSync(recursive: true);
  create('.gitignore', 'board.html\n');
  create('settings.json', _defaultSettings);
}

const _defaultSettings = '''
{
  "secondApprover": false,
  "ticketSystem": "none",
  "models": {
    "claude-code": {"low": "haiku", "mid": "sonnet", "high": "opus"},
    "codex": {"low": "effort:low", "mid": "effort:medium", "high": "effort:high"}
  },
  "dashboard": {"name": "", "logo": "app", "color": "auto", "logoBackground": "", "effects": true}
}
''';

Map<String, Object?> _settings() {
  try {
    final data = jsonDecode(_read('${_root.path}/$_workDir/settings.json'));
    if (data is Map<String, Object?>) return data;
  } on FormatException {
    // Reported below: an unreadable setting must not silently drop the second approver.
  }
  throw const _Problem('$_workDir/settings.json is not valid JSON');
}

Directory _findRoot() {
  var dir = Directory.current.absolute;
  while (true) {
    if (Directory('${dir.path}/$_workDir').existsSync() || File('${dir.path}/pubspec.yaml').existsSync()) return dir;
    if (dir.parent.path == dir.path) throw const _Problem('run this inside a Flutter project');
    dir = dir.parent;
  }
}

String? _git(List<String> args, {bool trim = true}) {
  const utf = Utf8Codec(allowMalformed: true);
  try {
    final result = Process.runSync(
      'git',
      ['-c', 'core.quotepath=off', ...args],
      workingDirectory: _root.path,
      stdoutEncoding: utf,
      stderrEncoding: utf,
    );
    if (result.exitCode != 0) return null;
    final out = result.stdout as String;
    return trim ? out.trimRight() : out;
  } on ProcessException {
    throw const _Problem('git was not found');
  }
}

String? _commit(String ref) => ref.startsWith('-') ? null : _git(['rev-parse', '--verify', '-q', '$ref^{commit}']);

String? _mainBranch() {
  final remote = _git(['symbolic-ref', '-q', '--short', 'refs/remotes/origin/HEAD']);
  if (remote != null && remote.isNotEmpty) return remote;
  for (final name in ['main', 'master']) {
    if (_commit('refs/heads/$name') != null) return name;
  }
  return null;
}

/// FNV-1a over UTF-8: detects an edited document. It guards against drift, not a determined forger.
String _hash(String text) => _hashBytes(utf8.encode(text));

String _hashBytes(List<int> bytes) {
  var high = 0xcbf29ce4, low = 0x84222325;
  for (final byte in bytes) {
    low ^= byte;
    // 64-bit multiply by 0x100000001b3 in 32-bit halves, exact on every platform.
    final product = low * 0x1b3;
    high = (high * 0x1b3 + (low << 8) + (product >> 32)) & 0xffffffff;
    low = product & 0xffffffff;
  }
  return high.toRadixString(16).padLeft(8, '0') + low.toRadixString(16).padLeft(8, '0');
}

String _lf(String text) => text.replaceAll('\r\n', '\n');
String _oneLine(String text) => text.replaceAll(RegExp(r'\s+'), ' ').trim();
String _name(String text) => _oneLine(text.replaceAll('|', ' '));
String _now() => '${DateTime.now().toUtc().toIso8601String().split('.').first}Z';

/// Who is running the tool. An assistant working for a person is named as such, so the history shows
/// what the person did and what was done for them. Other assistants set WORK_ACTOR.
String _actor() {
  final set = Platform.environment['WORK_ACTOR'] ?? '';
  final assistant = set.isNotEmpty ? set : (Platform.environment['CLAUDECODE'] == '1' ? 'Claude Code' : '');
  return assistant.isEmpty ? _gitUser() : '$assistant for ${_gitUser()}';
}

String _gitUser() => _git(['config', 'user.name']) ?? 'unknown';

void _requireLane(String lane) {
  if (!const {'full', 'quick'}.contains(lane)) throw const _Problem('lane must be full or quick');
}

void _requireUrl(String url) {
  if (url.isNotEmpty && !RegExp(r'^https?://\S+$').hasMatch(url)) {
    throw const _Problem('links must start with https://');
  }
}

void _stop(String summary, List<String> problems) {
  if (problems.isNotEmpty) throw _Problem('$summary:\n  - ${problems.join('\n  - ')}');
}
````
