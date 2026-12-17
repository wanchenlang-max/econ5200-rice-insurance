"""Independent arithmetic, source replication, bounds, scenarios and Streamlit checks."""
import json
from pathlib import Path
import numpy as np
from scipy.stats import t
from analysis import load, analyze, ADJ, Y, X, Z, fit
from scenarios import project

base=Path(__file__).parent
d=load()
r=json.loads((base/'results.json').read_text())
m=r['estimates']['pooled']
def close(a,b,tol=1e-9):
    np.testing.assert_allclose(a,b,rtol=tol,atol=tol)
fresh=analyze(d)
def compare(a,b):
    if isinstance(a,dict):
        assert a.keys()==b.keys()
        for k in a: compare(a[k],b[k])
    elif isinstance(a,list):
        assert len(a)==len(b)
        for x,y in zip(a,b): compare(x,y)
    elif isinstance(a,float): close(a,b)
    else: assert a==b
compare(r,fresh)
close(m['estimate'],354/683-300/727)
# Direct CR1 using village sums of residuals, without a regression library.
v=0
for _,g in d.groupby(Z):
    resid=g[Y]-g[Y].mean()
    v+=(resid.groupby(g.address).sum()**2).sum()/len(g)**2
se=np.sqrt(v*166/165*1409/1408)
close(se,m['se'])
close(np.array([-1,1])*se*t.ppf(.975,165)+m['estimate'],[m['lower'],m['upper']])
bench=r['estimates']['paper']
assert bench['n']==1378 and round(bench['estimate'],4)==.0934 and round(bench['se'],4)==.0301
assert round(r['iv']['ratio'],3)==.791
cc=d.dropna().copy()
for k in r['iv']['ar95']:
    ar=fit(cc.assign(q=cc[Y]-k*cc[X]), ADJ,'q')
    close(ar.pvalues[Z],.05,1e-7)
print('PASS data, regenerated results, hand-calculated CR1, Table 6 and both AR endpoints')
p=project(m)
assert p['decision']=='Pilot only'
for n,keep,goal in [(1000,1,50),(2000,.5,50),(1000,0,0),(1000,.25,50),(10000,1,10)]:
    s=project(m,n,keep,goal)
    for k in ('estimate','lower','upper'): close(s[k],m[k]*n*keep)
assert project(m,1000,.25,50)['decision']=='Hold expansion'
assert project(m,1000,1,10)['decision']=='Clears the target'
print('PASS five scenarios and all three decision states')
from streamlit.testing.v1 import AppTest
app=AppTest.from_file(str(base/'app.py'),default_timeout=30).run()
def screen(values):
    assert not app.exception, list(app.exception)
    assert [x.value for x in app.metric]==values,[x.value for x in app.metric]
screen(['105.6','39.0 – 172.3','50.0'])
app.slider[1].set_value(50).run()
screen(['52.8','19.5 – 86.1','50.0'])
app.slider[0].set_value(2000).run()
screen(['105.6','39.0 – 172.3','100.0'])
app.selectbox[0].select('Published specification').run()
screen(['93.4','33.9 – 152.8','100.0'])
app.slider[1].set_value(0).run()
screen(['0.0','0.0 – 0.0','100.0'])
print('PASS five Streamlit screens, including changes in evidence and reach')
