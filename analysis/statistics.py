import math
import random


def wilson(k, n):
    if not n:
        return None, None
    p = k/n
    z = 1.95996398454
    den = 1+z*z/n
    mid = (p+z*z/(2*n))/den
    pad = z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return max(0, 100*(mid-pad)), min(100, 100*(mid+pad))


def paired(std, cot, seed=42, draws=2000):
    ids = sorted(set(std) & set(cot))
    if not ids:
        return dict(pairs=0, gain_pp=None, lo=None, hi=None, mcnemar_p=None)
    diffs = [int(cot[i])-int(std[i]) for i in ids]
    n = len(ids)
    wins, losses = diffs.count(1), diffs.count(-1)
    discord = wins+losses
    p = min(1, 2*sum(math.comb(discord, k) for k in range(min(wins, losses)+1))/2**discord)
    rng = random.Random(seed)
    boot = sorted(100*sum(rng.choices(diffs, k=n))/n for _ in range(draws))
    return dict(pairs=n, cot_only=wins, standard_only=losses, gain_pp=100*sum(diffs)/n,
                lo=boot[int(.025*(draws-1))], hi=boot[int(.975*(draws-1))], mcnemar_p=p)
