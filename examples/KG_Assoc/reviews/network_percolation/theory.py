"""R9 tree baselines and finite-component generating functions."""
from math import comb
from typing import NamedTuple

import numpy as np


class Prediction(NamedTuple):
    branching: float
    u: float
    giant: float
    status: str


def distribution(counts):
    counts = np.asarray(counts, dtype=float)
    if counts.ndim != 1 or not np.isfinite(counts).all() or (counts < 0).any() or counts.sum() <= 0:
        raise ValueError('invalid functionality or degree distribution')
    return counts / counts.sum()


def conversion(value):
    if not np.isfinite(value) or not -1e-12 <= value <= 1+1e-12:
        raise ValueError(f'conversion outside [0,1]: {value}')
    return min(1., max(0., value))


def fixed_point(counts, p):
    """Solve the per-site extinction equation for an unoccupied or finite arm."""
    q = distribution(counts)
    p = conversion(p)
    derivative = np.arange(1, len(q))*q[1:]
    mean = derivative.sum()
    if mean == 0 or p == 0:
        return Prediction(0., 1., 0., 'no_edges')
    children = p*derivative/mean
    children[0] += 1-p
    branching = float(np.arange(len(children)) @ children)
    if len(children) > 1 and children[1] == 1 and np.count_nonzero(children) == 1:
        return Prediction(1., np.nan, np.nan, 'deterministic_one_child')
    if branching <= 1+1e-12:
        return Prediction(branching, 1., 0., 'critical' if abs(branching-1)<=1e-12 else 'subcritical')
    if children[0] == 0:
        return Prediction(branching, 0., float(1-q[0]), 'supercritical')
    # Factor out the trivial root x=1 to avoid cancellation near criticality.
    coefficients = np.cumsum(children[:0:-1])[::-1].copy()
    a, b = 0., 1.
    for _ in range(48):
        u = (a+b)/2
        if np.polynomial.polynomial.polyval(u, coefficients) > 1:
            b = u
        else:
            a = u
    u = (a+b)/2
    giant = 1-float(np.polynomial.polynomial.polyval(u,q))
    return Prediction(branching,u,giant,'supercritical')


def flory(f, p):
    if int(f) != f or f < 0:
        raise ValueError('invalid functionality')
    return fixed_point(np.eye(1,f+1,f)[0],p)


def heterogeneous(capacity_counts, inter):
    total = np.arange(len(capacity_counts)) @ capacity_counts
    if not total and inter:
        raise ValueError('intermolecular bonds with zero remaining sites')
    p = conversion(2*inter/total) if total else 0.
    return p, fixed_point(capacity_counts,p)


def cm(degree_counts):
    return fixed_point(degree_counts,1.)


def thinned(counts,p):
    q = distribution(counts)
    return np.array([sum(q[f]*comb(f,k)*p**k*(1-p)**(f-k)
                         for f in range(k,len(q))) for k in range(len(q))])


def baselines(f, stars, intra, inter, simple, capacity, degree):
    p_values = {'FS_total':2*(intra+inter)/(f*stars),
                'FS_inter':2*inter/(f*stars), 'FS_distinct':2*simple/(f*stars)}
    result = {key:(p,flory(f,p)) for key,p in p_values.items()}
    result['heterogeneous'] = heterogeneous(capacity,inter)
    result['CM'] = (None,cm(degree))
    return result


def finite_components(degrees, predictions, cutoff):
    """Star and number densities, padded to the same cutoff for each row.

    For s>=2, a_s=mean_degree/(s-1)*[z**(s-2)] G1(z)**s.
    a_s/s is component count per vertex. Truncation does not renormalize.
    """
    degrees = np.asarray(degrees,float)
    if cutoff < 2 or degrees.ndim != 2 or len(degrees) != len(predictions):
        raise ValueError('invalid finite-component inputs')
    q = np.vstack([distribution(v) for v in degrees])
    n, width = q.shape
    star = np.zeros((n,cutoff))
    star[:,0] = q[:,0]
    z = q @ np.arange(width)
    u = np.asarray([p.u for p in predictions])
    finite_mass = 1-np.asarray([p.giant for p in predictions])
    finite_density = finite_mass-z*u*u/2
    if width>1:
        derivative = q[:,1:]*np.arange(1,width)
        g1 = np.divide(derivative,z[:,None],out=np.zeros_like(derivative),where=z[:,None]>0)
        power = np.zeros((n,cutoff-1))
        power[:,0] = 1
        for s in range(1,cutoff+1):
            # Later coefficients cannot feed back into a lower-order coefficient.
            new = power*g1[:,0,None]
            for k in range(1,min(width-1,cutoff-1)):
                new[:,k:] += power[:,:-k]*g1[:,k,None]
            power = new
            if s>=2:
                star[:,s-1] = z*power[:,s-2]/(s-1)
    star[~np.isfinite(u),:] = np.nan
    number = star/np.arange(1,cutoff+1)
    return star,number,finite_mass,finite_density
