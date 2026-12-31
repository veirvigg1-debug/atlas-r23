import numpy as np,pandas as pd,hashlib,zipfile,sys
from pathlib import Path
F=Path(sys.argv[1])
assert hashlib.sha256(F.read_bytes()).hexdigest()=='24128aad2ee45eea7e6b63ebbd9992cdf25d0483a2cebefbfc13bc69079af1f2'
z=zipfile.ZipFile(F)
def get(k):return pd.read_csv(z.open(k+'.txt'),sep='\t',header=None).values
y=get('profile');w=get('EPS1');p=get('PS1');b=get('PS2');q=get('FS1')
def sec(a):return a.reshape(2205,60,-1).mean(2)
W,P,B,Q=map(sec,[w,p,b,q])
def delta(a):return a[:,30:39].mean(1)-a[:,1:9].mean(1)
d=pd.read_csv('power_return.csv');H=d.H.values
np.testing.assert_allclose(delta(W),d.d30,atol=1e-8)
np.testing.assert_allclose(delta(Q),d.dQ,atol=1e-8)
assert np.array_equal(H,((P[:,15:31]>180)|(Q[:,15:31]<3)).any(1))
assert np.array_equal(H,(abs(delta(W))/W[:,1:9].mean(1)<.00373)&(delta(Q)>1.04))
rng=np.random.default_rng(23091)
A=(P>180)&(Q<3)
assert np.array_equal(H,A[:,30])
enter=np.where(H,15+A[:,15:].argmax(1),-1)
leave=np.where(H,np.where(A[:,-1],60,30+(~A[:,30:]).argmax(1)),-1)
assert np.array_equal(A[:,15:],(np.arange(15,60)>=enter[:,None])&(np.arange(15,60)<leave[:,None]))
edges=np.r_[0,1+np.where(np.any(np.diff(y,axis=0)!=0,axis=1))[0],len(y)]
runs=[np.arange(i,j) for i,j in zip(edges,edges[1:])]
r=pd.DataFrame(y[edges[:-1]],columns=['cooler','valve','pump','acc','unstable'])
r['first']=edges[:-1]+1;r['n']=np.diff(edges);r['hidden']=[H[i].sum() for i in runs];r['anyH']=r.hidden>0
r.index+=1;r.to_csv('runs.csv',index_label='run')
m=[i for i in runs if H[i].any() and not H[i].all()]
print('mixed',len(m),'pure',sum(r.n==r.hidden))
for col in r.columns[:5]:
 print(r.groupby(col).agg({'anyH':['sum','size'],'hidden':'sum','n':'sum'}))
print(pd.crosstab(enter,leave))
idx=np.array([i for i in runs if len(i)==10 and y[i[0],-1]==0 and y[i[0],0]==3])
pos=H[idx].astype(float);u=np.arange(10)
obs=pos.sum(0).ptp() if hasattr(pos.sum(0),'ptp') else np.ptp(pos.sum(0))
draws=np.zeros(49999)
rot=np.zeros((49999,10))
for a in pos:rot+=a[(u+rng.integers(10,size=(49999,1)))%10]
print('position',pos.sum(0),obs,(1+sum(np.ptp(rot,axis=1)>=obs))/50000)
# paired leak minus nonleak run fractions in first cooler block
j=pd.DataFrame(y[idx[:,0]],columns=r.columns[:5])
j['rate']=pos.mean(1)
for key,cols in [('pump',['valve','acc']),('valve',['pump','acc'])]:
 g=j.pivot(index=cols,columns=key,values='rate').values
 def contrast(g):return g[...,1:].mean(-1)-g[...,0] if key=='pump' else g[...,-1]-g[...,0]
 est=contrast(g)
 bs=rng.choice(est,(19999,len(est))).mean(1)
 perm=np.take_along_axis(g[None],rng.random((49999,*g.shape)).argsort(-1),axis=2)
 print(key,g.mean(0),est.mean(),np.quantile(bs,[.025,.975]),(1+sum(abs(contrast(perm).mean(1))>=abs(est.mean())-1e-10))/50000)
# run-specific slopes after removal of linear within-run order
def slopes(X,blocks):
 out=[]
 for i in blocks:
  M=np.column_stack([np.ones(len(i)),np.arange(len(i)),H[i]])
  out.append(np.linalg.lstsq(M,X[i],rcond=None)[0][-1])
 return np.array(out)
def summarize(a):
 from scipy.stats import binomtest
 print(len(a),a.min(),a.mean(),np.quantile(rng.choice(a,(19999,len(a))).mean(1),[.025,.975]),a.max(),binomtest(int((a>0).sum()),len(a)).pvalue)
for X in [delta(W),delta(Q),delta(P-B)]:
 v=slopes(X,m);summarize(v)
 acc=y[np.array(m)[:,0],3]
 summarize(np.array([v[acc==k].mean() for k in np.unique(acc)]))
# timing and measurement behavior
def event(x,sgn):
 a=x.reshape(len(x),600,-1).mean(2)
 return (481+np.argmax(sgn*np.diff(a[:,480:511]),1))/10
e=event(p,-1);f=event(q,1);g=event(w,-1)
D=pd.DataFrame(dict(cycle=d.cycle,run=np.repeat(r.index,r.n),H=H,enter=enter,exit_or_end=leave,PS1edge=e,FS1edge=f,EPS1edge=g,dW=delta(W),dQ=delta(Q),dPS12=delta(P-B),PS2rise=8.5+(b[:,850:1100]>50).argmax(1)/100))
D.to_csv('cycles.csv',index=False)
assert (b[:,850:1100]>50).any(1).all()
print(D[y[:,0]==3].groupby('H').PS2rise.agg(['min','median','max']))
for s in [H&(leave==49),H&(leave==60),~H&(y[:,0]==3)]:
 print('timing',s.sum(),[(np.min(k[s]),np.median(k[s]),np.max(k[s])) for k in [e,f,g]])
for s in [H,~H&(y[:,0]==3)]:
 a=w[s,3000:3900]
 print('grid',np.max(abs(a*5-np.round(a*5))),np.mean(np.diff(a)==0),np.median(a.std(1)),np.ptp(a.mean(1)),np.median(np.abs(W[s,40:49].mean(1)-W[s,30:39].mean(1))))
 print('start late',[(np.median(k[s,1:9].mean(1)),np.median(k[s,30:39].mean(1))) for k in [W,P,B,P-B,Q]])
print('end',D.cycle[leave==60].tolist())
out=[]
for i in m:
 U=D.PS2rise.values[i];M=np.column_stack([np.ones(len(i)),np.arange(len(i)),U-U.mean(),H[i]])
 if np.linalg.matrix_rank(M)==4:out.append(np.linalg.lstsq(M,delta(W)[i],rcond=None)[0][-1])
summarize(np.array(out))
print('overlap times',len(set(D.PS2rise[H])&set(D.PS2rise[~H&(y[:,0]==3)])),D.PS2rise[H].nunique())
print('cooler blocks',[(k,np.where(y[:,0]==k)[0][[0,-1]]+1) for k in np.unique(y[:,0])])
