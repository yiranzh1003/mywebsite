"""Monthly Bayesian VAR with recursive yield identification."""
import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import invwishart

root = Path(__file__).resolve().parents[1]
out = root / "results"
out.mkdir(exist_ok=True)
levels = pd.read_csv(root / "data/monthly.csv").iloc[:,1:]
growth = 100*np.diff(np.log(levels.clip(lower=.0001)),axis=0)
growth[:,2] = np.diff(levels.DGS2)
scale = growth.std(axis=0)
z = (growth-growth.mean(axis=0))/scale
X = np.column_stack([np.ones(len(z)-2), z[1:-1], z[:-2]])
Y = z[2:]
n, k = X.shape
# Independent normal prior on each coefficient, IW(7,I) on covariance.
precision = np.diag(1/np.repeat([1., .3, .15], [1,5,5])**2)
xx, xy = X.T@X, X.T@Y

def chain(seed, start):
    rng = np.random.default_rng(seed)
    sigma = start*np.eye(5)
    saved = []
    for i in range(2500):
        # Column-major vectorization stacks the three equations.
        omega = np.linalg.inv(sigma)
        L = np.linalg.cholesky(np.kron(omega, xx)+np.kron(np.eye(5), precision))
        rhs = (xy@omega).T.ravel()
        b = np.linalg.solve(L.T, np.linalg.solve(L,rhs)+rng.normal(size=5*k))
        residual = Y-X@b.reshape(5,k).T
        sigma = invwishart.rvs(n+7, np.eye(5)+residual.T@residual, random_state=rng)
        if i >= 500:
            saved.append(np.r_[b,sigma[np.tril_indices(5)]])
    return np.array(saved)

draws = np.stack([chain(6400+i,s) for i,s in enumerate([.25,.5,2,4])])
B = draws[:,:,:55].reshape(4,-1,5,k)
S = np.zeros((*B.shape[:2],5,5))
a,b = np.tril_indices(5)
S[:,:,a,b] = S[:,:,b,a] = draws[:,:,55:]

def responses(order):
    # Reorder residuals for identification, then restore the VAR order.
    L = np.linalg.cholesky(S[:,:,order,:][:,:,:,order])
    shock = L[...,order.index(2)][...,np.argsort(order)]
    current = .25*shock/(shock[:,:,2:3]*scale[2])
    previous = np.zeros_like(current)
    path = [current]
    for h in range(12):
        following = (B[...,1:6]@current[...,None]+B[...,6:]@previous[...,None])[...,0]
        previous,current = current,following
        path.append(current)
    r = np.stack(path,axis=2).cumsum(axis=2)*scale
    return np.concatenate([r,r[...,4:5]-r[...,3:4]],axis=-1)

def report(r,name):
    rows = []
    for j,label in enumerate([*levels.columns,'gap']):
        for h in range(13):
            values = r[:,:,h,j]
            rows.append([label,h,*np.quantile(values,[.05,.5,.95]),(values<0).mean()])
    df = pd.DataFrame(rows,columns=['series','month','low','median','high','prob_negative'])
    df.to_csv(out/(name+'.csv'),index=False)
    print(df[df.month.isin([0,3,6,12])].tail(12))

base = responses([0,1,2,3,4])
report(base,'baseline')
report(responses([0,1,3,4,2]),'yield_last')
import arviz as az
posterior = az.from_dict(posterior={'parameter':draws,'response':base[:,:,1:,:],'impact':base[:,:,0,3:]})
diag = az.summary(posterior,kind='diagnostics',round_to=5)
diag.to_csv(out/'diagnostics.csv')
print(diag.r_hat.max(),diag.ess_bulk.min(),diag.ess_tail.min())
