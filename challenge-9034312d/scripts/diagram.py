"""Compile reviewed, source-bound component/step records into actual editable geometry."""
from core import *
from topology import validate
from symbols import symbol,KINDS
from wires import route
from collections import defaultdict
from itertools import combinations

# label, ink, dash pattern, end style. Lines and keys share the same functions.
STYLES={
 'material':('Material','#116D86',None,'filled'),
 'energy':('Energy','#B24F19','10 4 2 4','open'),
 'signal':('Signal','#7552A1','4 5','open'),
 'sequence':('Next step','#26435D',None,'filled'),
 'dependency':('Dependency','#197963','9 4','open'),
 'return':('Return','#AB4C52','12 5','filled'),
 'waste':('Discharge','#725244','3 4','filled'),
 'link':('Connection','#50677C',None,'none')}
def style(s,t):
    label,c,d,head=STYLES[t]
    val=s.get('styles',{}).get(t,{})
    label=val.get('label',label)
    need(label.strip(),'missing key '+t)
    return dict(label=label,color=val.get('color',c),dash=val.get('dash',d),end=head)
def path(g,P,v):
    c=v['color']
    pts=lambda points:' '.join(fmt(x)+','+fmt(y) for x,y in points)
    el(g,'polyline',points=pts(P),fill='none',stroke=c,stroke_width=2.8,
       stroke_linejoin='round',stroke_dasharray=v['dash'])
    if v['end']=='none':return
    (u,b),(x,y)=P[-2:]
    length=math.hypot(x-u,y-b)
    need(length>=12,'insufficient arrow clearance')
    dx=(x-u)/length; dy=(y-b)/length
    wings=[(x-12*dx+6*dy,y-12*dy-6*dx),(x,y),(x-12*dx-6*dy,y-12*dy+6*dx)]
    if v['end']=='filled': el(g,'polygon',points=pts(wings),fill=c)
    else: el(g,'polyline',points=pts(wings),fill='none',stroke=c,stroke_width=2.6,stroke_linejoin='round')
def intersect(a,b,pad=0):
    return (a[0]<b[2]+pad and b[0]<a[2]+pad and a[1]<b[3]+pad and b[1]<a[3]+pad)
def bounds(P,m=0):
    X,Y=zip(*P)
    return (min(X)-m,min(Y)-m,max(X)+m,max(Y)+m)
def prototype(n,s,f):
    kind=n.get('kind','unit')
    pic=n.get('symbol',kind in KINDS and s['mode']=='apparatus')
    badge=n.get('step') is not None
    if kind=='junction':
        need(not badge,'junction cannot have a step')
        return dict(w=20,h=20,lines=[],sub=[],offset=0,pic=False,badge=False)
    left=(54 if pic else 0)+(max(46,tw(str(n['step']),17)+18) if badge else 0)
    w=num(n.get('w',s.get('node_width',196)))
    need(w-left>=55,'increase width for '+n['id'])
    L=cut(n['label'],w-left-21,f)
    M=cut(n.get('detail',''),w-left-21,f*.84)
    need(L,'empty label '+n['id'])
    minH=len(L)*1.22*f+len(M)*1.10*f+27
    h=num(n.get('h',max(82,minH)))
    need(h>=minH-8,'increase node height '+n['id'])
    return dict(w=w,h=h,lines=L,sub=M,offset=left,pic=pic,badge=badge)
def layout(s,nodes,params):
    """Stable layered layout. Topological ranks affect only position, never source step numbers."""
    ranks={}; todo=list(nodes)
    parents=defaultdict(list)
    for e in s['edges']:
        if e['type'] not in ('return','link'): parents[e['to']].append(e['from'])
    while todo:
        ready=[k for k in todo if all(p in ranks for p in parents[k])] or todo[:1]
        for k in ready:
            ranks[k]=nodes[k].get('rank',max([ranks[p]+1 for p in parents[k] if p in ranks] or [0]))
            todo.remove(k)
    vert=s.get('direction')=='TB'; columns=defaultdict(list)
    for k in nodes: columns[ranks[k]].append(k)
    index=sorted(columns)
    # Reserve vertical space for the page title and enclosing band headers.
    mx,my=s.get('margin',[65,139 if s.get('title') else 96])
    gap=s.get('gap',110)
    sizes={k:((p['h'],p['w']) if vert else (p['w'],p['h'])) for k,p in params.items()}
    full={j:sum(sizes[k][1] for k in C)+80*(len(C)-1) for j,C in columns.items()}
    start=0; boxes={}
    for j in index:
        v=(max(full.values())-full[j])/2
        span=max(sizes[k][0] for k in columns[j])
        for k in columns[j]:
            a,b=sizes[k]; u=start+(span-a)/2
            x,y=nodes[k].get('xy',(mx+v,my+u) if vert else (mx+u,my+v))
            boxes[k]=(x,y,x+params[k]['w'],y+params[k]['h'])
            v+=b+80
        start+=span+gap
    for i,j in combinations(boxes,2):
        need(not intersect(boxes[i],boxes[j]),f'overlapping nodes {i} and {j}')
    return boxes
def regions(s,B,R):
    groups={z['id']:z for z in s.get('groups',[])}
    need(len(groups)==len(s.get('groups',[])),'duplicate group')
    rect={}; leaves={}; titles=[]
    for k,z in reversed(list(groups.items())):
        need(k not in B and z['members'],'empty group or duplicate '+k)
        children=z['members']
        need(all(i in B or i in rect for i in children),'members missing or list outer group first '+k)
        leaves[k]=set().union(*(leaves.get(i,{i}) for i in children))
        boxes=[B[i] if i in B else rect[i] for i in children]
        x=min(b[0] for b in boxes)-16; y=min(b[1] for b in boxes)-49
        u=max(b[2] for b in boxes)+16; v=max(b[3] for b in boxes)+16
        rect[k]=(x,y,u,v)
        titles.append((x+8,y+5,x+tw(z['label'],18)+23,y+34))
        if titles[-1][2]>u: R.warnings.append('group title wider than boundary '+k)
        R.bind(k,z,bounds=rect[k])
        for i,b in B.items():
            if i not in leaves[k] and intersect(rect[k],b):R.warnings.append('unintended containment '+k+' / '+i)
    for i,j in combinations(rect,2):
        if intersect(rect[i],rect[j]) and not (leaves[i]<leaves[j] or leaves[j]<leaves[i]):
            R.warnings.append('overlapping groups '+i+' / '+j)
    return groups,rect,titles
def point(b,side,t):
    x,y,r,d=b
    return {'L':(x,y+(d-y)*t),'R':(r,y+(d-y)*t),'T':(x+(r-x)*t,y),'B':(x+(r-x)*t,d)}[side]
def ports(s,nodes,B):
    """Prefer named physical interfaces. Generated attachment points have no physical identity."""
    chosen={}; slots=defaultdict(list)
    for e in s['edges']:
        a=e['from']; b=e['to']
        A=B[a]; C=B[b]
        dx=C[0]+C[2]-A[0]-A[2]; dy=C[1]+C[3]-A[1]-A[3]
        if e['type']=='return': sides='RR' if s.get('direction')=='TB' else 'BB'
        elif abs(dx)>=abs(dy): sides='RL' if dx>=0 else 'LR'
        else: sides='BT' if dy>=0 else 'TB'
        for k,field,sd in [(a,'out',sides[0]),(b,'in',sides[1])]:
            idx=(e['id'],field)
            if e.get(field):
                p=nodes[k]['ports'][e[field]]
                chosen[idx]=(point(B[k],p['side'],p.get('at',.5)),p['side'])
            else:
                sd=e.get(field+'_side',sd)
                other=B[b if field=='out' else a]
                slots[k,sd].append((other[1] if sd in 'LR' else other[0],idx))
    for (k,side),items in slots.items():
        taken=[v.get('at',.5) for v in nodes[k].get('ports',{}).values() if v['side']==side]
        for j,(_,key) in enumerate(sorted(items)):
            t=(j+1)/(len(items)+1)
            if taken and min(abs(t-a) for a in taken)<.1:
                t=max((.25,.75,.5,.15,.85),key=lambda v:min(abs(v-a) for a in taken))
            if nodes[k].get('kind')=='junction': t=.5
            taken.append(t)
            chosen[key]=(point(B[k],side,t),side)
    return chosen
def node(g,n,p,b,f,R):
    k=n['id']; x,y,r,d=b; w=r-x; h=d-y; cx=x+w/2; cy=y+h/2
    src=R.bind(k,n,bounds=b)
    q=group(g,k,data_src=src,data_kind=n.get('kind','unit'))
    c=n.get('stroke','#246582')
    if n.get('kind')=='junction':
        el(q,'circle',cx=cx,cy=cy,r=10,fill=c)
        el(q,'title').text=n['label']
        return
    box(q,x,y,w,h,n.get('fill','#FFFFFF'),c,9,stroke_width=2,id=k+'-body')
    if p['badge']:
        bw=p['offset']-(54 if p['pic'] else 0)-8
        box(q,x+9,cy-17,bw,34,c,r=9)
        txt(q,x+9+bw/2,cy+6,n['step'],17,'white',b=700,id=k+'-step')
    if p['pic']:
        symbol(group(q,k+'-symbol'),n.get('kind','unit'),x+p['offset']-44,cy-20,c)
    xx=cx+p['offset']/2
    yy=cy-(len(p['lines'])*f*1.22+len(p['sub'])*f*1.1)/2
    for key,ls,ff,wt,col,dy in [('label',p['lines'],f,600,INKTEXT,1.22*f),('detail',p['sub'],f*.84,400,'#435971',1.10*f)]:
        for i,text in enumerate(ls):
            if tw(text,ff)>w-p['offset']-10: R.warnings.append('long text '+k)
            txt(q,xx,yy+dy*.5+ff*.33,text,ff,col,b=wt,id=k+'-'+key+('' if i==0 else '-'+str(i+1)))
            yy+=dy
    for name,port in n.get('ports',{}).items():
        side=port['side']; a,t=point(b,side,port.get('at',.5))
        dot=el(q,'circle',cx=a,cy=t,r=3.3,fill='white',stroke=c,stroke_width=1.8,id=k+'-port-'+name)
        el(dot,'title').text=name
        if port.get('label'):
            ux,uy={'L':(8,-6),'R':(-8,-6),'T':(0,18),'B':(0,-7)}[side]
            txt(q,a+ux,t+uy,port['label'],14,c,{'L':'start','R':'end'}.get(side,'middle'),id=k+'-port-label-'+name)

def annotations(edges,paths,occupied,W,top,bottom,R):
    taken=occupied+[bounds([a,b],3) for P in paths.values() for a,b in zip(P,P[1:])]
    labels=[]
    for e in edges:
        text=' · '.join(str(t) for t in (e.get('label'),e.get('condition')) if t)
        if not text:continue
        k=e['id']; P=paths[k]; candidates=[]
        w=tw(text,16)+10
        for a,b in sorted(zip(P,P[1:]),key=lambda pq:-math.dist(*pq)):
            for ratio in (.5,.32,.68):
                x=a[0]+ratio*(b[0]-a[0]); y=a[1]+ratio*(b[1]-a[1])
                if a[1]==b[1]: candidates.extend([(x,y-19),(x,y+19)])
                else: candidates.extend([(x+w/2+8,y),(x-w/2-8,y)])
        if 'label_xy' in e: candidates=[e['label_xy']]
        for x,y in candidates:
            B=(x-w/2,y-11,x+w/2,y+11)
            if B[0]>2 and B[1]>top and B[2]<W-2 and B[3]<bottom and not any(intersect(B,o) for o in taken): break
        else: R.warnings.append('adjust label_xy or gap for '+k)
        labels.append((k,text,x,y,e['type']))
        taken.append(B)
    return labels

def graph(s,R):
    topo=validate(s)
    R.data['topology']=topo
    R.warnings.extend(topo.get('warnings',[]))
    N={n['id']:n for n in s['nodes']}; E=s['edges']
    f=num(s.get('size',19))
    params={k:prototype(n,s,f) for k,n in N.items()}
    B=layout(s,N,params)
    groups,G,titles=regions(s,B,R)
    obstacles=list(B.values())+titles
    top=55 if s.get('title') else 4
    rows=list(B.values())+list(G.values())+titles
    if min(b[1] for b in rows)<top or min(b[0] for b in rows)<4: R.warnings.append('increase margin or move nodes to clear heading')
    endpoints=ports(s,N,B); paths={}; links=[]
    for e in E:
        k=e['id']; p,ps=endpoints[k,'out']; q,qs=endpoints[k,'in']
        try: P,warn=route(p,q,ps,qs,obstacles,list(paths.values()),e.get('via'))
        except ValueError as err: raise ValueError(k+': '+str(err)) from err
        need(math.dist(p,P[0])<.001 and math.dist(q,P[-1])<.001,'detached endpoint '+k)
        need(all(abs(a[0]-b[0])<.001 or abs(a[1]-b[1])<.001 for a,b in zip(P,P[1:])),'non-orthogonal path '+k)
        R.warnings.extend(k+': '+t for t in warn)
        paths[k]=P
        if min(i[0] for i in P)<5 or min(i[1] for i in P)<top:R.warnings.append('route near page or heading '+k)
        src=R.bind(k,e,points=P,from_side=ps,to_side=qs)
        links.append({**{field:e.get(field,'') for field in ('id','from','out','to','in','type','medium','label','condition')},'src':src})
    R.data['connections']=links
    rows.extend(bounds(P) for P in paths.values())
    W=max(num(s.get('width',0)),max(b[2] for b in rows)+55,tw(s.get('title',''),25)+64)
    bottom=max(b[3] for b in rows)+50
    styles={t:style(s,t) for t in dict.fromkeys(e['type'] for e in E)}
    need(not set(s.get('styles',{}))-set(styles),'style key absent from graph')
    if len({(z['color'],z['dash'],z['end']) for z in styles.values()})!=len(styles):R.warnings.append('indistinguishable edge types')
    R.data['legend']=styles
    lx,ly=32,bottom+22; legend=[]
    if s.get('legend',True):
        for t,v in styles.items():
            dx=85+tw(v['label'],16)
            W=max(W,dx+64)
            if lx+dx>W-12: lx,ly=32,ly+37
            legend.append((lx,ly,t))
            lx+=dx
    H=max(num(s.get('height',0)),ly+32 if legend else bottom)
    r=page(s,W,H)
    pane=group(r,'regions',True)
    for k,z in groups.items():
        x,y,u,v=G[k]; c=z.get('stroke','#ABC1D4')
        g=group(pane,k,data_src=' '.join(R.objects[k]['src']))
        box(g,x,y,u-x,v-y,z.get('fill','#F1F6F9'),c,16,stroke_width=1.6)
        txt(g,x+16,y+26,z['label'],18,a='start',b=700,id=k+'-label')
    gn=group(r,'entities',True)
    for k,n in N.items():node(gn,n,params[k],B[k],f,R)
    ge=group(r,'connections',True)
    for e in E:
        k=e['id']
        g=group(ge,k,data_src=' '.join(R.objects[k]['src']),data_from=e['from'],data_to=e['to'],
                data_type=e['type'],data_out=e.get('out'),data_in=e.get('in'))
        el(g,'title').text=' | '.join(str(e[t]) for t in ('from','out','type','medium','in','to','condition') if e.get(t))
        path(g,paths[k],styles[e['type']])
    ann=group(r,'annotations',True)
    for k,text,x,y,t in annotations(E,paths,obstacles,W,top,bottom-12,R):
        txt(ann,x,y+5,text,16,styles[t]['color'],b=600,id=k+'-label')
    if legend:
        leg=group(r,'legend',True)
        line(leg,30,bottom-10,W-30,bottom-10,'#B6C9D4')
        for x,y,t in legend:
            g=group(leg,'key-'+t,data_type=t)
            path(g,[(x,y),(x+46,y)],styles[t])
            txt(g,x+55,y+5,styles[t]['label'],16,a='start',id='key-'+t+'-label')
    verify_svg(r,R.data)
    return r

def verify_svg(root,data):
    """Independent read-back of emitted objects: port offsets, arrow direction, type, labels, key."""
    idx={q.get('id'):q for q in root.iter() if q.get('id')}
    for a in data['connections']:
        k=a['id']; z=data['elements'][k]; g=idx[k]
        for col in ['from','to','type','out','in']:
            need(g.get('data-'+col,'')==a[col],'wrong connection metadata '+k)
        poly=next(e for e in g if tag(e)=='polyline')
        P=[tuple(map(float,v.split(','))) for v in poly.get('points').split()]
        need(len(P)==len(z['points']) and all(math.dist(p,q)<.001 for p,q in zip(P,z['points'])),'wrong geometry '+k)
        for j,field,nodekey in [(0,'out','from'),(-1,'in','to')]:
            if a[field]:
                dot=idx[a[nodekey]+'-port-'+a[field]]
                need(math.dist(P[j],(float(dot.get('cx')),float(dot.get('cy'))))<.001,'wrong port '+k)
        ty=a['type']; st=data['legend'][ty]
        need(poly.get('stroke')==st['color'] and poly.get('stroke-dasharray')==st['dash'],'style mismatch '+k)
        marks=[v for v in g if tag(v) in ('polygon','polyline') and v!=poly]
        if st['end']=='none':need(not marks,'spurious direction '+k)
        else:
            need(len(marks)==1 and math.dist(P[-1],tuple(map(float,marks[0].get('points').split()[1].split(','))))<.001,'wrong terminal '+k)
        if 'legend' in idx:
            key=idx['key-'+ty][0]
            need(key.get('stroke')==poly.get('stroke') and key.get('stroke-dasharray')==poly.get('stroke-dasharray')
                and idx['key-'+ty+'-label'].text==st['label'],'legend mismatch '+k)
    for k,q in data['elements'].items():
        if 'bounds' in q and 'members' not in q and q.get('kind')!='junction':
            need(norm(''.join(t.text or '' for t in idx[k] if t.get('id','').startswith(k+'-label'))).replace(' ','')==norm(q['label']).replace(' ',''),'label mismatch '+k)
            if q.get('step') is not None:need(idx[k+'-step'].text==str(q['step']),'step mismatch '+k)
    data['svg_readback']={'edges':len(data['connections']),'checks':['endpoint','direction','ports','encoding','node text','step IDs']}
