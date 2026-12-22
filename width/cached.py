"""Pure Python replay with the same logical checks as wcheck. Cache one machine at a time."""
from wcheck import *
from functools import lru_cache
class Cached(Instance):
    # Depend only on immutable local arrays. Reindex a machine as the identity.
    @staticmethod
    @lru_cache(maxsize=320)
    def bound(p,h,R,Q,B):
        n=len(p);a=object.__new__(Instance);a.seq=[range(n)];a.n=n;a.H=h;a.p=p
        x=list(R);y=list(Q);z=[set(row) for row in B]
        ok=Instance.machine(a,0,x,y,z)
        return ok,tuple(x),tuple(y),tuple(map(frozenset,z))
    def machine(self,t,A,B,pred):
        q=self.seq[t]
        ok,r,s,z=self.bound(tuple(self.p[x] for x in q),self.H,tuple(A[x] for x in q),tuple(B[x] for x in q),tuple(map(frozenset,pred)))
        if not ok:return False
        for j,x in enumerate(q):A[x]=r[j];B[x]=s[j];pred[j]=set(z[j])
        return True
def validate(pack,raw,cert,ub,begin=0,tests=0,update=None):
    d=read(pack);i=d['i'];h=d['h'];k=d['k'];r=d['r']
    demand(sha(raw)==d['raw'] and sha(cert)==d['ref'] and h==ub-1,'inputs')
    data=problem(i,raw,cert);m=data[1]
    demand(1<=r<=data[0] and 0<=k<=m,'parameters')
    masks=[];t0=time.process_time()
    for j,case in enumerate(d['proofs']):
        x=case['mask'];demand(0<=x<1<<m and x not in masks,'exception')
        masks.append(x)
        if j>=begin:
            inst=Cached(data,r,h,x);inst.prove(case.get('tree',{}));tests+=inst.tests
            if update:update(j+1,tests)
    covered=bytearray(1<<m)
    for mask in masks:
        for sub in combinations([t for t in range(m) if mask>>t&1],k):
            covered[sum(1<<v for v in sub)]=1
    total=0
    for sub in combinations(range(m),k):
        demand(covered[sum(1<<v for v in sub)],'missing subset '+str(sub));total+=1
    return dict(i=i,r=r,k=k,h=h,covered=total,masks=len(masks),checks=tests,cpu=round(time.process_time()-t0,3),file=sha(pack),status='PASS')
if __name__=='__main__':print(validate(*sys.argv[1:4],int(sys.argv[4])))
