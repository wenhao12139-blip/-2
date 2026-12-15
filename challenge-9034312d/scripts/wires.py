"""Orthogonal port routing with measured terminal runs and obstacle clearance."""
from heapq import heappush, heappop
from math import isfinite

_D = ((1, 0), (0, 1), (-1, 0), (0, -1))
_SIDE = {s: i for i, s in enumerate('RBLT')}


def _distance(a, b):
    return abs(a[0]-b[0]) + abs(a[1]-b[1])


def _step(p, d):
    return (p[0]+16*_D[d][0], p[1]+16*_D[d][1])


def _inside(a, b, box, pad):
    x, y, r, t = box
    return (max(a[0], b[0]) > x-pad and min(a[0], b[0]) < r+pad and
            max(a[1], b[1]) > y-pad and min(a[1], b[1]) < t+pad)


def _interaction(a, b, c, d):
    """Return length shared, crossing cost. Split crossings across grid steps."""
    i = int(a[0] == b[0])
    j = 1-i
    l, r = sorted((a[i], b[i]))
    if c[j] == d[j]:
        if a[j] == c[j]:
            return max(0, min(r, max(c[i], d[i]))-max(l, min(c[i], d[i]))), 0
    elif l <= c[i] <= r and min(c[j], d[j]) <= a[j] <= max(c[j], d[j]):
        return 0, 0.5 if c[i] in (l, r) else 1
    return 0, 0


def _simplify(points):
    result = []
    for p in points:
        if result and p == result[-1]:
            continue
        if len(result) >= 2:
            u, v = result[-2:]
            if (v[0]-u[0])*(p[0]-v[0]) + (v[1]-u[1])*(p[1]-v[1]) > 0:
                result.pop()
        result.append(p)
    return result


def _search(start, end, sd, ed, boxes, old, via, pad):
    a, b = _step(start, sd), _step(end, ed)
    targets = via + [b]
    # Only coordinates of obstacle margins, ports, waypoints and occupied tracks
    # are relevant. Traverse these grid lines lazily, not at pixel resolution.
    axes = []
    for i in (0, 1):
        coords = {p[i] for p in [a, *targets]}
        for box in boxes:
            coords.update((box[i]-pad, box[i+2]+pad))
        if boxes:
            coords.update((min(z[i] for z in boxes)-22, max(z[i+2] for z in boxes)+22))
        for p, q in old:
            if p[i] == q[i]:
                coords.update((p[i]-9, p[i]+9))
            elif min(a[i],b[i])-120 < max(p[i],q[i]) and min(p[i],q[i]) < max(a[i],b[i])+120:
                coords.update((min(p[i],q[i])-9, max(p[i],q[i])+9))
        coords.update(((a[i]+b[i])/2, min(a[i],b[i])-7, max(a[i],b[i])+7))
        ordered = sorted(coords)
        axes.append({v: (ordered[k-1] if k else None, ordered[k+1] if k+1 < len(ordered) else None)
                     for k, v in enumerate(ordered)})
    if any(_inside(p, p, z, pad) for p in [a, *targets] for z in boxes):
        return None
    costs = {}

    def cost(p, q):
        key = (p,q) if p < q else (q,p)
        if key not in costs:
            if any(_inside(p, q, z, pad) for z in boxes):
                costs[key] = float('inf')
            else:
                value = _distance(p, q)
                for u,v in old:
                    shared, crosses = _interaction(p,q,u,v)
                    value += 20*shared + 285*crosses
                if min(*p,*q) < 0:
                    value += 12*_distance(p,q)
                costs[key] = value
        return costs[key]

    # State tracks heading and index of next mandatory waypoint. Reversing
    # heading is forbidden, including on the last approach to a receiving port.
    suffix = [0]*len(targets)
    for k in range(len(targets)-2,-1,-1):
        suffix[k] = suffix[k+1]+_distance(targets[k],targets[k+1])
    initial = (a,sd,0)
    queue = [(0,0,initial)]
    dist = {initial:0}
    parent = {initial:None}
    while queue:
        _, score, state = heappop(queue)
        if score != dist[state]:
            continue
        p, heading, k = state
        while k < len(targets) and p == targets[k]:
            k += 1
        if k == len(targets):
            if heading == ed:
                continue
            points = [end]
            while state is not None:
                points.append(state[0])
                state = parent[state]
            return _simplify([start, *reversed(points)])
        for direction in range(4):
            if (heading-direction) % 4 == 2:
                continue
            axis = direction % 2
            nxt = axes[axis][p[axis]][int(direction < 2)]
            if nxt is None:
                continue
            q = (nxt,p[1]) if axis == 0 else (p[0],nxt)
            new = (q,direction,k)
            total = score + cost(p,q) + 28*(heading != direction)
            if q == b and k == len(targets)-1 and direction != (ed+2)%4:
                total += 28
            if total < dist.get(new,float('inf')):
                dist[new] = total
                parent[new] = state
                h = _distance(q,targets[k])+suffix[k]
                heappush(queue,(total+h,total,new))
    return None


def route(start,end,side_start,side_end,boxes,used,via=None):
    """Join boundary ports with orthogonal points, returning (points, warnings).

    Sides L/R/T/B are outward normals. Boxes are left, top, right, bottom.
    Used paths are polylines. Optional via coordinates are visited in order.
    """
    if side_start not in _SIDE or side_end not in _SIDE:
        raise ValueError('Port side must be L, R, T or B')
    start,end = tuple(start),tuple(end)
    boxes = list(boxes)
    via = [tuple(p) for p in (via or [])]
    if any(len(p)!=2 or not all(map(isfinite,p)) for p in [start,end,*via]):
        raise ValueError('Port and waypoint coordinates must be finite pairs')
    if start == end:
        raise ValueError('Use two distinct ports for a returning connection')
    old = [(a,b) for path in used for a,b in zip(path,path[1:]) if a!=b]
    sd, ed = _SIDE[side_start],_SIDE[side_end]
    warnings = []
    dx,dy = _D[sd]
    gap = _distance(start,end)
    direct = (not via and sd == (ed+2)%4 and gap >= 15 and
              (end[0]-start[0])*dx+(end[1]-start[1])*dy == gap and
              not any(_inside(start,end,z,0) for z in boxes))
    # Prefer a centered dogleg between opposing ports. It leaves room for
    # arrowheads and phase borders on both sides of the inter-column gutter.
    axis=sd%2
    middle=(start[axis]+end[axis])/2
    bend=lambda p:(p[0],middle) if axis else (middle,p[1])
    center=[start,bend(start),bend(end),end]
    candidates=list(zip(center,center[1:]))
    centered=(not via and sd==(ed+2)%4 and not direct and
              (end[axis]-start[axis])*_D[sd][axis]>=64 and
              not any(_inside(a,b,z,0) for a,b in candidates for z in boxes) and
              not any(_inside(center[1],center[2],z,9) for z in boxes) and
              not any(any(_interaction(a,b,c,d)) for a,b in candidates for c,d in old))
    if centered:
        points=_simplify(center)
    elif direct and (gap <= 32 or not any(any(_interaction(start,end,c,d)) for c,d in old)):
        points = [start,end]
    else:
        for p,side in ((start,sd),(end,ed)):
            if any(_inside(p,_step(p,side),z,0) for z in boxes):
                raise ValueError(f'Blocked port {p}, check side or increase spacing')
        for pad in (9,2,0.25):
            points = _search(start,end,sd,ed,boxes,old,via,pad)
            if points:
                if pad < 9:
                    warnings.append('tight path clearance, inspect at final size')
                break
        if not points:
            raise ValueError('No clear port route, move nodes or check via points')
    segments = list(zip(points,points[1:]))
    if any(any(_interaction(a,b,c,d)) for i,(a,b) in enumerate(segments) for c,d in segments[i+2:]):
        raise ValueError('Route intersects itself, adjust port side or via points')
    if any(min(p)<0 for p in points):
        warnings.append('negative drawing coordinate, check page margin')
    effects = [_interaction(a,b,c,d) for a,b in segments for c,d in old]
    if any(overlap for overlap,_ in effects):
        warnings.append('shared path, verify junction or separate ports')
    if any(cross for _,cross in effects):
        warnings.append('wire crossing, distinguish from junction')
    return points,warnings
