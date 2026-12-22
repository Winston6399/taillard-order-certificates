"""Run in the machine-width folder. Input files follow the parent README."""
from pathlib import Path
import tempfile,argparse,json,sys
from verify import original,verify,sha,demand,dag,save
import cached,wcheck
ROOT=Path(__file__).resolve().parent
def prepare(folder,key,tmp):
    manifest=json.loads((ROOT.parent/'manifest.json').read_text())
    def source(name):
        p=folder/name
        demand(sha(p)==manifest['inputs'][name],name)
        return p
    alias=key+'js'
    def lookup(name):
        return next(q for q in json.loads(source(name).read_bytes()) if q['instance']==alias)
    ref=lookup('solutions.json');ub=lookup('bks.json')['upper_bound']
    raw=source(alias+'.txt');n,m,ops=original(raw)
    queues=[[divmod(x,m) for x in row] for row in ref['solution']]
    demand(len(queues)==m and len(set(sum(queues,[])))==n*m and all(len(q)==n and all(ops[x][0]==t for x in q) for t,q in enumerate(queues)),'reference')
    cert=tmp/(key+'.csv');save(cert,dag(n,m,ops,queues))
    verify(raw,cert,ref['makespan'])
    demand(ub-1==manifest['instances'][key]['target'],'target')
    return raw,cert,ub,ref['makespan']
def run(folder,selected,radius,plain,inputs):
    cases=json.loads((ROOT/'cases.json').read_text())
    count=0
    with tempfile.TemporaryDirectory() as tmp:
        for name,expected in cases.items():
            i,r,k=name.split('_');r=int(r);k=int(k)
            if selected and selected!=i or radius and r!=radius:continue
            raw,cert,ub,c=prepare(folder,i,Path(tmp))
            pack=ROOT/'proofs'/(name+'.json')
            demand(sha(pack)==expected,name)
            d=wcheck.read(pack)
            demand((d['i'],d['r'],d['k'],d['h'],d['raw'],d['ref'])==(i,r,k,ub-1,sha(raw),sha(cert)),'binding')
            data=wcheck.problem(i,raw,cert)
            for mask in (0,(1<<data[1])-1,d['proofs'][0]['mask']):
                ctl=wcheck.Instance(data,r,c,mask)
                demand(ctl.consistent(ctl.state),'rejected feasible reference')
            count+=1
            if inputs:
                print(name,'inputs and positive controls OK');continue
            print('Starting',name,flush=True)
            a=(wcheck.check if plain else cached.validate)(pack,raw,cert,ub)
            print(name,a['status'],a['covered'],'subsets',a['checks'],'checks',a['cpu'],'CPU s',flush=True)
    demand(count,'no cases')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--data',required=True,type=Path)
    p.add_argument('--instance',choices=['ta30','ta40','ta44'])
    p.add_argument('--radius',type=int,choices=[2,3])
    p.add_argument('--plain',action='store_true')
    p.add_argument('--inputs-only',action='store_true')
    a=p.parse_args()
    run(a.data,a.instance,a.radius,a.plain,a.inputs_only)
