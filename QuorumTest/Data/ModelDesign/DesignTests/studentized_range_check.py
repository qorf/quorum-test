"""Checks the studentized range upper tail for the insectsprays Tukey and Games-Howell
p-values where R and Python disagree. Run: python3 studentized_range_check.py"""
# Upper tail of the studentized range without cancellation:
# P(Q > q) = int dens(s) * k int phi(z) Phi(z)^(k-1) * (1 - (1 - Phi(z - q s)/Phi(z))^(k-1)) dz ds
import math, numpy as np, pandas as pd, scipy.stats as st
from scipy import integrate, special
def sf(q, k, nu):
    def inner(s):
        w = q * s
        def f(z):
            a = special.ndtr(z); b = special.ndtr(z - w)
            if a <= 0: return 0.0
            r = b / a
            lp = -z * z / 2 - 0.9189385332046728 + (k - 1) * math.log(a)
            if r >= 1: return k * math.exp(lp)
            return k * math.exp(lp) * -math.expm1((k - 1) * math.log1p(-r))
            return k * math.exp(st.norm.logpdf(z) + (k - 1) * math.log(a)) * -math.expm1((k - 1) * math.log1p(-b / a))
        return integrate.quad(f, -12, 12 + w, points=[0, w / 2, w], limit=400, epsabs=0, epsrel=1e-13)[0]
    logc = nu / 2 * math.log(nu) - special.gammaln(nu / 2) - (nu / 2 - 1) * math.log(2)
    dens = lambda s: math.exp(logc + (nu - 1) * math.log(s) - nu * s * s / 2) if s > 0 else 0.0
    return integrate.quad(lambda s: dens(s) * inner(s), 0, 4, points=[0.5, 0.8, 1, 1.2, 1.5, 2], limit=400, epsabs=0, epsrel=1e-12)[0]
d = pd.read_csv(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', 'Datasets', 'six_count_groups.csv'))
g = {l: d.loc[d.spray == l, 'count'].to_numpy(float) for l in sorted(d.spray.unique())}
N = len(d); k = len(g); mse = sum(((x - x.mean())**2).sum() for x in g.values()) / (N - k)
for a, b in [('A', 'B'), ('A', 'E'), ('B', 'C'), ('B', 'F'), ('E', 'F'), ('C', 'D')]:
    q = abs(g[a].mean() - g[b].mean()) / math.sqrt(mse / 2 * (1/12 + 1/12))
    print('tukey', a, b, 'q=%.6f' % q, 'check %r' % sf(q, k, N - k), 'scipy %r' % st.studentized_range.sf(q, k, N - k))
xb, xc = g['A'], g['E']; vb, vc = xb.var(ddof=1)/12, xc.var(ddof=1)/12
t = abs(xb.mean()-xc.mean())/math.sqrt(vb+vc); dfw = (vb+vc)**2/(vb**2/11+vc**2/11)
print('GH A-E check %r scipy %r' % (sf(t*math.sqrt(2), k, dfw), st.studentized_range.sf(t*math.sqrt(2), k, dfw)))
