"""Semantic checks before layout. No implicit edges, port selection or renumbering."""
from collections import Counter, deque
import re


TYPES = ('material', 'energy', 'signal', 'sequence', 'dependency', 'return', 'link', 'waste')
BACKBONE = ('sequence', 'dependency')


def _require(ok, why):
    if not ok:
        raise ValueError(why)


def _text(v):
    return isinstance(v, str) and v.strip() != ''


def _path(graph, start, end):
    queue = deque([start])
    prev = {start: None}
    while queue:
        u = queue.popleft()
        if u == end:
            result = []
            while u is not None:
                result.append(u)
                u = prev[u]
            return result[::-1]
        for v in graph[u]:
            if v not in prev:
                prev[v] = u
                queue.append(v)
    return []


def _components(graph):
    # Iterative Kosaraju. A symmetric graph gives ordinary connected components.
    reverse = {k: [] for k in graph}
    for u, ends in graph.items():
        for v in ends:
            reverse[v].append(u)
    order, seen = [], set()
    for start in graph:
        if start in seen:
            continue
        stack = [(start, False)]
        while stack:
            u, finished = stack.pop()
            if finished:
                order.append(u)
            elif u not in seen:
                seen.add(u)
                stack.append((u, True))
                stack.extend((v, False) for v in graph[u] if v not in seen)
    assigned = set()
    result = []
    for start in reversed(order):
        if start in assigned:
            continue
        group, stack = [], [start]
        while stack:
            u = stack.pop()
            if u not in assigned:
                group.append(u)
                assigned.add(u)
                stack.extend(reverse[u])
        result.append(group)
    return result


def _matches(e, pattern):
    if all(e.get(k) == v for k, v in pattern.items()):
        return True
    if e['type'] != 'link':
        return False
    flip = {'from': 'to', 'to': 'from', 'out': 'in', 'in': 'out'}
    return all(e.get(flip.get(k, k)) == v for k, v in pattern.items())


def _expect(expected, counts, nodes, edges, steps, timeline):
    _require(isinstance(expected, dict), 'expected must be an object')
    unknown = set(expected) - {'nodes','edges','kinds','types','steps','required','forbidden','before'}
    _require(not unknown, f'unknown expected keys {sorted(unknown)}')
    checked = []
    def verify(key, actual, target):
        _require(actual == target, f'{key}: expected {target!r}, got {actual!r}')
        checked.append({'check': key, 'value': actual})
    for key in ('nodes','edges','kinds','types'):
        if key not in expected:
            continue
        value = expected[key]
        if key in ('kinds','types'):
            _require(isinstance(value, dict), f'expected.{key} must be an object')
            for k, v in value.items():
                _require(type(v) == int and v >= 0, f'expected.{key}.{k} must be a nonnegative integer')
                if key == 'types':
                    _require(k in TYPES, 'unknown expected edge type ' + k)
                verify(key + '.' + k, counts[key].get(k, 0), v)
        else:
            _require(type(value) == int and value >= 0, f'expected.{key} must be a nonnegative integer')
            verify(key, counts[key], value)
    _require(isinstance(expected.get('steps', {}), dict), 'expected.steps must be an object')
    for k, step in expected.get('steps', {}).items():
        _require(k in steps and (type(step) == int or _text(step)), 'missing or invalid expected step ' + k)
        verify('step ' + k, steps[k], step)
    for key in ('required','forbidden','before'):
        items = expected.get(key, [])
        _require(isinstance(items, list), f'expected.{key} must be a list')
        for item in items:
            if isinstance(item, list):
                _require(len(item) in ((2,) if key == 'before' else (2,3)), f'bad {key} constraint {item}')
                item = dict(zip(('from','to','type'), item))
            else:
                _require(key != 'before' and isinstance(item, dict), f'bad {key} constraint {item}')
            a, b = item.get('from'), item.get('to')
            _require(_text(a) and _text(b) and a in nodes and b in nodes, f'{key}: unknown endpoint in {item}')
            _require(set(item) <= {'from','to','type','out','in','medium'} and all(_text(v) for v in item.values()),
                     f'invalid {key} constraint {item}')
            if 'type' in item:
                _require(item['type'] in TYPES, f'unknown edge type in {item}')
            if key == 'before':
                path = _path(timeline, a, b)
                _require(path and not _path(timeline, b, a), f'no unambiguous precedence {a} before {b}')
                checked.append({'before': [a,b], 'witness': path})
            else:
                found = [e['id'] for e in edges if _matches(e, item)]
                _require(bool(found) == (key == 'required'), f'{key} constraint violated: {item}, matches {found}')
                checked.append({key: item, 'matches': found})
    return checked


def validate(s):
    """Return JSON data. A cycle record names a strongly connected region, not a proposed link."""
    _require(isinstance(s, dict) and isinstance(s.get('nodes'), list) and s['nodes'], 'supply nonempty nodes')
    edges = s.get('edges', [])
    _require(isinstance(edges, list), 'edges must be an array')
    ids, nodes, ports, steps, warnings = set(), {}, {}, {}, []
    def identify(item):
        _require(isinstance(item, dict), 'each node and edge must be an object')
        k = item.get('id')
        _require(_text(k) and re.fullmatch(r'[^\W\d][\w.-]*', k), f'invalid SVG identifier {k!r}')
        _require(k not in ids, 'duplicate ID ' + k)
        ids.add(k)
        src = item.get('src')
        _require(_text(src) or isinstance(src, list) and src and all(_text(x) for x in src),
                 'missing source IDs for ' + k)
        return k
    for n in s['nodes']:
        k = identify(n)
        _require(_text(n.get('label')) and _text(n.get('kind', 'unit')), 'missing label or kind for ' + k)
        nodes[k] = n
        if 'step' in n:
            _require(_text(n['step']) or type(n['step']) == int, 'invalid step on ' + k)
            steps[k] = n['step']
        ports[k] = {}
        declared = n.get('ports', {})
        _require(isinstance(declared, dict), 'ports must be keyed by name on ' + k)
        positions = set()
        for name, p in declared.items():
            ref = f'{k}.{name}'
            _require(_text(name) and isinstance(p, dict) and p.get('side') in ('L','R','T','B'), 'bad port ' + ref)
            role, at = p.get('role','both'), p.get('at',.5)
            _require(role in ('in','out','both') and type(p.get('multi', False)) == bool, 'bad role/multi ' + ref)
            _require(type(at) in (int,float) and 0 < at < 1, 'bad port fraction ' + ref)
            pos = (p['side'], at)
            if pos in positions:
                warnings.append('coincident declared ports at ' + ref)
            positions.add(pos)
            _require('medium' not in p or _text(p['medium']), 'empty port medium ' + ref)
            ports[k][name] = dict(p, role=role, edges=[])
    adj, inc, weak, forward, timeline = [{k: [] for k in nodes} for _ in range(5)]
    out_edges = {k: [] for k in nodes}
    connections, returns = [], []
    for e in edges:
        k = identify(e)
        a, b, t = e.get('from'), e.get('to'), e.get('type')
        _require(_text(a) and _text(b) and a in nodes and b in nodes, f'{k}: unknown endpoint {a} → {b}')
        _require(t in TYPES, f'{k}: invalid edge type {t}')
        media = []
        if 'medium' in e:
            _require(_text(e['medium']), 'empty edge medium ' + k)
            media.append(e['medium'])
        for unit, role in ((a,'out'), (b,'in')):
            if role not in e:
                if ports[unit]:
                    warnings.append(f'{k}: unspecified {role} port on {unit}, review source')
                continue
            port = e[role]
            _require(_text(port) and port in ports[unit], f'{k}: unknown port {unit}.{port}')
            p = ports[unit][port]
            _require(t == 'link' or p['role'] in (role,'both'), f'{k}: direction conflict at {unit}.{port}')
            p['edges'].append(k)
            if p.get('medium'):
                media.append(p['medium'])
        _require(len(set(media)) <= 1, f'{k}: medium mismatch {media}')
        weak[a].append(b)
        weak[b].append(a)
        if t != 'link':
            adj[a].append(b)
            inc[b].append(a)
            out_edges[a].append(e)
            if t != 'return':
                forward[a].append(b)
            if t in BACKBONE:
                timeline[a].append(b)
                left, right = str(steps.get(a, '')), str(steps.get(b, ''))
                if t == 'sequence' and left.isdecimal() and right.isdecimal() and int(left) >= int(right):
                    warnings.append(f'{k}: step order {left} → {right}, check numbering/return')
        connections.append({f:e[f] for f in ('id','from','out','to','in','type','medium','condition','label','src') if f in e})
    for k,n in nodes.items():
        if len(nodes)>1 and not weak[k]:
            warnings.append('isolated unit ' + k)
        if steps and k not in steps and n.get('kind') in ('process','decision','milestone') and any(
                e['type']=='sequence' and k in (e['from'],e['to']) for e in edges):
            warnings.append('check unnumbered step ' + k)
        if n.get('kind') == 'decision':
            options = [e.get('condition') or e.get('label') for e in out_edges[k]]
            if len(options)<2 or not all(_text(v) for v in options) or len(options)!=len(set(options)):
                warnings.append('check decision branches and distinct conditions at ' + k)
        for name,p in ports[k].items():
            if len(p['edges'])>1 and not p.get('multi'):
                warnings.append(f'shared port {k}.{name}, confirm a junction or separate ports')
    for e in edges:
        if e['type']=='return':
            witness = _path(forward, e['to'], e['from'])
            returns.append({'edge': e['id'], 'forward_path': witness})
            if not witness:
                warnings.append('return without a visible forward path ' + e['id'])
    cycles = [g for g in _components(adj) if len(g)>1 or g[0] in adj[g[0]]]
    for g in _components(forward):
        if len(g)>1 or g[0] in forward[g[0]]:
            warnings.append('cycle without explicit return, verify feedback ' + ', '.join(g))
    counts = {'nodes':len(nodes),'edges':len(edges),
              'kinds':dict(Counter(n.get('kind','unit') for n in nodes.values())),
              'types':dict(Counter(e['type'] for e in edges)),
              'port_roles':dict(Counter(p['role'] for unit in ports.values() for p in unit.values()))}
    def multiple(graph):
        return {k:list(dict.fromkeys(v)) for k,v in graph.items() if len(set(v))>1}
    return dict(warnings=warnings, counts=counts, adjacency=adj, incoming=inc, branches=multiple(adj),
                joins=multiple(inc), cycles=cycles, returns=returns, components=_components(weak),
                steps=steps, ports=ports, connections=connections,
                checks=_expect(s.get('expected',{}), counts, nodes, edges, steps, timeline))
