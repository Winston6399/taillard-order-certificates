"""Independent validation of monotone exception-set covers. Standard library only."""
from verify import original,verify,sha,demand
from pathlib import Path as P
from functools import lru_cache
from itertools import combinations
import csv,json,sys,time
def read(p):return json.loads(P(p).read_text(encoding='utf8'))
@lru_cache(None)
def problem(i,raw,cert):
    n,m,ops=original(raw);v=verify(raw,cert)
    seq=[[] for t in range(m)]
    for row in sorted(csv.DictReader(open(cert,encoding='utf-8-sig')),key=lambda row:int(row['start'])):
        seq[int(row['machine'])].append(int(row['job'])*m+int(row['operation']))
    return n,m,[ops[divmod(x,m)][1] for x in range(n*m)],seq
@lru_cache(None)
def graph(n,r):
    paths=[];index={frozenset():0};full=set(range(n))
    for k in range(n):
        for S in list(index):
            if len(S)!=k:continue
            # Least unscheduled rank must not be passed by an operation r or more away.
            rest=full-S
            for u in sorted(rest):
                if u-min(rest)>=r:break
                dest=index.setdefault(S|{u},len(index));paths.append((index[S],dest,u,S))
    return len(index),paths
class Instance:
    def __init__(self,data,r,h,mask):
        self.n,self.m,self.p,self.seq=data;self.H=h
        self.size,edges=graph(self.n,r)
        self.free=[t for t in range(self.m) if mask>>t&1]
        self.fixed=[t for t in range(self.m) if t not in self.free]
        self.state=([0]*len(self.p),[0]*len(self.p),{t:edges for t in self.fixed},{t:[set() for _ in q] for t,q in enumerate(self.seq) if t in self.free})
        self.tests=0
    def assume(self,state,lit):
        t,u,v=lit;demand(0<=t<self.m and u!=v and min(u,v)>=0 and max(u,v)<self.n,'literal')
        R,Q,E,B=state
        arcs=E.copy();prec={k:[s.copy() for s in a] for k,a in B.items()}
        if t in prec:prec[t][v].add(u)
        else:arcs[t]=[e for e in arcs[t] if e[2]!=v or u in e[3]]
        return R.copy(),Q.copy(),arcs,prec
    def machine(self,t,A,B,pred):
        # All jobs in a rectangle have release >=a and tail >=b.
        # Test all such sets and deduce mandatory precedences.
        q=self.seq[t];n=self.n;p=self.p;H=self.H
        rel=[A[x] for x in q];tail=[B[x] for x in q];cost=[p[x] for x in q]
        rows=range(n)
        for j in rows:
            for k in rows:
                if k!=j and rel[j]+cost[j]+cost[k]+tail[k]>H:pred[j].add(k)
        bytail=sorted(rows,key=tail.__getitem__,reverse=True)
        for a in set(rel):
            S=set();load=0
            for j in bytail:
                if rel[j]<a:continue
                S.add(j);load+=cost[j];b=tail[j]
                if a+load+b>H:return False
                if a+load+b+max(cost)<=H:continue
                for k in rows:
                    if k in S:continue
                    if min(a,rel[k])+load+cost[k]+b>H:pred[k].update(S)
                    if a+load+cost[k]+min(b,tail[k])>H:
                        for v in S:pred[v].add(k)
        for k in rows:
            for v in rows:
                if k in pred[v]:pred[v]|=pred[k]
        def finish(tasks,times):
            c=0
            for v in sorted(tasks,key=times.__getitem__):c=max(c,times[v])+cost[v]
            return c
        for k,x in enumerate(q):
            if k in pred[k]:return False
            A[x]=max(A[x],finish(pred[k],rel))
            B[x]=max(B[x],finish([v for v in rows if k in pred[v]],tail))
        return True
    def consistent(self,state):
        self.tests+=1
        R,Q,arcs,prec=state;m=self.m;p=self.p;h=self.H
        while True:
            before=sum(R)+sum(Q);cut=False
            for x in range(m*self.n):
                y=m*self.n-1-x
                if x%m:R[x]=max(R[x],R[x-1]+p[x-1]);Q[y]=max(Q[y],Q[y+1]+p[y+1])
            for t in self.fixed:
                E=arcs[t];q=self.seq[t];F=[h+1]*self.size;B=F.copy();F[0]=B[-1]=0
                for a,b,j,_ in E:
                    x=q[j];c=max(F[a],R[x])+p[x]
                    if c<F[b]:F[b]=c
                if F[-1]>h:return False
                for a,b,j,_ in reversed(E):
                    x=q[j];c=max(B[b],Q[x])+p[x]
                    if c<B[a]:B[a]=c
                if B[0]>h:return False
                low=[h+1]*self.n;back=low.copy();ok=[]
                for e in E:
                    a,b,j,_=e;x=q[j];l=max(F[a],R[x]);d=max(B[b],Q[x])
                    if l+p[x]+d>h:cut=True;continue
                    ok.append(e);low[j]=min(low[j],l);back[j]=min(back[j],d)
                arcs[t]=ok
                for j,x in enumerate(q):R[x]=low[j];Q[x]=back[j]
            for t in self.free:
                if not self.machine(t,R,Q,prec[t]):return False
            if any(a+b+c>h for a,b,c in zip(R,Q,p)):return False
            if not cut and before==sum(R)+sum(Q):return True
    def prove(self,z,state=None):
        if state is None:state=self.state
        if not self.consistent(state):return
        for t,u,v in z.get('failed',[]):
            demand(not self.consistent(self.assume(state,(t,u,v))),'unjustified pruning')
            state=self.assume(state,(t,v,u))
            if not self.consistent(state):return
        demand('split' in z and len(z['children'])==2,'open leaf')
        t,u,v=z['split']
        self.prove(z['children'][0],self.assume(state,(t,u,v)))
        self.prove(z['children'][1],self.assume(state,(t,v,u)))
def check(pack,raw,cert,ub):
    d=read(pack);i=d['i'];h=d['h'];k=d['k'];r=d['r']
    demand(sha(raw)==d['raw'] and sha(cert)==d['ref'] and h==ub-1,'inputs')
    data=problem(i,raw,cert);m=data[1]
    demand(1<=r<=data[0] and 0<=k<=m,'parameters')
    masks=[];tests=0;t0=time.process_time()
    for case in d['proofs']:
        x=case['mask'];demand(0<=x<1<<m and x not in masks,'exception')
        inst=Instance(data,r,h,x);inst.prove(case.get('tree',{}))
        masks.append(x);tests+=inst.tests
    total=0
    for sub in combinations(range(m),k):
        bits=sum(1<<v for v in sub)
        demand(any((bits&mask)==bits for mask in masks),'missing subset '+str(sub));total+=1
    return dict(i=i,r=r,k=k,h=h,covered=total,masks=len(masks),checks=tests,cpu=round(time.process_time()-t0,3),file=sha(pack),status='PASS')
if __name__=='__main__':print(check(*sys.argv[1:4],int(sys.argv[4])))
