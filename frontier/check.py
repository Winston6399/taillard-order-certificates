"""Check the common witness and the three independent lower bounds on ta40."""
import argparse,json,sys,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'width'))
from verify import original,verify,sha,demand,dag,save
from cached import validate
from wcheck import Instance,problem,read
def schedule(info,raw,dest):
    n,m,ops=original(raw)
    order=info['order']
    demand(len(order)==m and sorted(sum(order,[]))==list(range(n*m)),'operations')
    q=[[divmod(x,m) for x in row] for row in order]
    demand(all(len(row)==n and all(ops[x][0]==t for x in row) for t,row in enumerate(q)),'machine identity')
    save(dest,dag(n,m,ops,q))
    z=verify(raw,dest,info['makespan'])
    demand(z['early']==z['c'] and z['hash']==info['schedule_hash'],'schedule')
    return order,z['c']
def run(folder,inputs_only):
    raw=folder/'ta40js.txt'
    demand(sha(raw)==read(HERE.parent/'manifest.json')['inputs']['ta40js.txt'],'instance')
    info=read(HERE/'orders.json')
    with tempfile.TemporaryDirectory() as d:
        ref=Path(d)/'reference.csv'
        u,c=schedule(info['reference'],raw,ref)
        v,w=schedule(info['witness'],raw,Path(d)/'witness.csv')
        demand((c,w)==(1673,1672),'makespans')
        spans=[];inv=0
        for a,b in zip(u,v):
            flips=[j-i for i,x in enumerate(a) for j,y in enumerate(a) if j>i and b.index(x)>b.index(y)]
            spans.append(max(flips,default=0));inv+=len(flips)
        print('Makespans',c,w,'inversions',inv,'spans',spans,flush=True)
        demand(max(spans)==4 and inv==35,'witness')
        data=problem('ta40',raw,ref)
        for r,k in ((2,4),(3,3),(4,0)):
            demand(sum(x>=r for x in spans)==k+1,'upper witness')
            f=HERE/f'r{r}.json'
            demand(sha(f)==info[str(r)],'file changed')
            z=read(f)
            demand((z['i'],z['k'],z['r'],z['h'],z['ref'],z['raw'])==('ta40',k,r,c-1,sha(ref),sha(raw)),'binding')
            ctl=Instance(data,r,c,0)
            demand(ctl.consistent(ctl.state),'positive control')
            if inputs_only:continue
            result=validate(f,raw,ref,c)
            print('Proved min B(%d) = %d via %d subsets and %d checks'%(r,k+1,result['covered'],result['checks']),flush=True)
    print('Inputs and witness OK' if inputs_only else 'All three minima verified')
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--data',required=True,type=Path)
    ap.add_argument('--inputs-only',action='store_true')
    args=ap.parse_args()
    run(args.data,args.inputs_only)
