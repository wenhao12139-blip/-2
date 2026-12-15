"""Synthetic fixtures. No network, models, formal answers or writes to source files."""
from copy import deepcopy
from tempfile import TemporaryDirectory
from core import *
from diagram import graph,verify_svg
from topology import validate
from chart import chart
from edit import edit

def reject(fn,part):
    try:fn()
    except ValueError as exc:
        need(part in str(exc),'wrong diagnostic: '+str(exc))
        return
    raise AssertionError('expected rejection: '+part)
def test(root):
    spec=read(root/'network.json')
    def draw(s):
        R=Record(root,s)
        fig=graph(s,R)
        return fig,R.data
    fig,a=draw(spec)
    svg=ET.tostring(fig)
    need(svg==ET.tostring(draw(spec)[0]),'unstable SVG')
    need(a['topology']['returns']==[{'edge':'recover','forward_path':['T1','P1','F1']}],'wrong loop')
    need(a['topology']['counts']['port_roles']=={'out':4,'in':4},'wrong ports')
    reverse=deepcopy(spec); reverse['edges'][0]['out']='R'
    reject(lambda:draw(reverse),'direction conflict')
    bad=deepcopy(spec);bad['nodes'][0]['ports']['O']['medium']='air'
    reject(lambda:draw(bad),'medium mismatch')
    bad=deepcopy(spec);bad['edges'][0]['in']='ghost'
    reject(lambda:draw(bad),'unknown port')
    bad=deepcopy(spec);bad['evidence']['feed']['quote']='not present'
    reject(lambda:draw(bad),'quote mismatch')
    bad=deepcopy(spec);bad['nodes'][2]['xy']=bad['nodes'][1]['xy']
    reject(lambda:draw(bad),'overlapping nodes')
    altered=deepcopy(fig)
    next(e for e in altered.iter() if e.get('id')=='pipe-a').set('data-to','F1')
    reject(lambda:verify_svg(altered,a),'wrong connection metadata')
    print('Apparatus: stable rebuild, 8 ports, loop witness, direction, medium, port name, source, overlap and XML checks passed')
    s=read(root/'route.json')
    route,info=draw(s)
    need(info['topology']['steps']['layout']=='2b','step renumbered')
    bad=deepcopy(s);bad['edges'].pop(2)
    reject(lambda:validate(bad),'precedence')
    bad=deepcopy(s);bad['edges'][-1]['condition']='Accepted'
    need(any('decision' in w for w in validate(bad)['warnings']),'ambiguous decision missed')
    bad=deepcopy(s);bad['nodes'][1]['step']='3'
    reject(lambda:validate(bad),'step words')
    need(set(info['topology']['joins']['review'])=={'words','layout'},'incorrect join')
    print('Roadmap: branch, join, step preservation, decision ambiguity and missing prerequisite checks passed')
    s=read(root/'revision.json')
    raw=(root/'original.svg').read_bytes()
    need(edit(s,Record(root,s))==raw.replace(b'Run 1',b'Run 2'),'unintended changes')
    s['edits'][0]['old']='Run 0'
    reject(lambda:edit(s,Record(root,s)),'text differs')
    print('Edit: exact replacement and stale value guard passed')
    s=read(root/'plot.json')
    R=Record(root,s)
    first=ET.tostring(chart(s,R))
    p=root/'series.csv'
    p.write_text(p.read_text().replace('Right','New').replace('1,Left,5','1,Left,4'),encoding='utf8')
    R2=Record(root,s)
    need(ET.tostring(chart(s,R2))!=first and set(R2.data['legend'])=={'Left','New'},'stale plot')
    need(R2.data['mapping'][1]['svg_xy']!=R.data['mapping'][1]['svg_xy'],'stale data coordinate')
    s['order']=['Left','Right']
    reject(lambda:chart(s,Record(root,s)),'legend/data')
    print('Chart: changed data point, category rename and stale legend checks passed')
if __name__=='__main__':
    with TemporaryDirectory() as tmp:
        root=Path(tmp)
        for p in (Path(__file__).resolve().parents[1]/'examples').iterdir():
            if p.is_file():shutil.copyfile(p,root/p.name)
        test(root)
