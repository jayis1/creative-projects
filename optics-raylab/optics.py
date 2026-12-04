"""Deterministic 2D geometric optics with Snell refraction and reflection."""
from __future__ import annotations
from dataclasses import dataclass
from math import hypot, isfinite, sqrt
from typing import Iterable

Vec = tuple[float, float]

def add(a: Vec, b: Vec) -> Vec: return (a[0]+b[0], a[1]+b[1])
def sub(a: Vec, b: Vec) -> Vec: return (a[0]-b[0], a[1]-b[1])
def mul(a: Vec, k: float) -> Vec: return (a[0]*k, a[1]*k)
def dot(a: Vec, b: Vec) -> float: return a[0]*b[0]+a[1]*b[1]
def norm(a: Vec) -> float: return hypot(*a)
def unit(a: Vec) -> Vec:
    n=norm(a)
    if n == 0: raise ValueError('zero-length vector')
    return (a[0]/n,a[1]/n)

@dataclass(frozen=True)
class Segment:
    a: Vec
    b: Vec
    n_left: float
    n_right: float
    def __post_init__(self):
        _point(self.a); _point(self.b)
        if norm(sub(self.b,self.a)) == 0: raise ValueError('interface segment must have positive length')
        _index(self.n_left); _index(self.n_right)

@dataclass(frozen=True)
class Hit:
    distance: float
    point: Vec
    normal: Vec  # oriented against the incident ray
    n_from: float
    n_to: float

def _point(p: Vec) -> None:
    if len(p)!=2 or not all(isfinite(x) for x in p): raise ValueError('point must contain two finite coordinates')
def _index(n: float) -> None:
    if not isfinite(n) or n <= 0: raise ValueError('refractive index must be finite and positive')

def intersect(origin: Vec, direction: Vec, segment: Segment, eps: float=1e-10) -> Hit|None:
    """Return nearest forward ray/segment crossing, excluding endpoint grazing."""
    _point(origin); d=unit(direction); a=segment.a; edge=sub(segment.b,a)
    denom=d[0]*edge[1]-d[1]*edge[0]
    if abs(denom)<=eps: return None
    ao=sub(a,origin)
    t=(ao[0]*edge[1]-ao[1]*edge[0])/denom
    u=(ao[0]*d[1]-ao[1]*d[0])/denom
    if t<=eps or u < -eps or u > 1+eps: return None
    # Left normal of a->b. Determine incident side from direction.
    raw=unit((-edge[1],edge[0]))
    if dot(d,raw)>0:
        normal=mul(raw,-1); nfrom,n_to=segment.n_right,segment.n_left
    else: normal=raw; nfrom,n_to=segment.n_left,segment.n_right
    return Hit(t,add(origin,mul(d,t)),normal,nfrom,n_to)

def refract(direction: Vec, normal: Vec, n_from: float, n_to: float) -> tuple[Vec, bool]:
    """Return outgoing unit direction and whether the event was total reflection."""
    _index(n_from); _index(n_to)
    d=unit(direction); n=unit(normal)
    if dot(d,n)>1e-12: raise ValueError('normal must oppose the incident direction')
    cosi=max(0.0,min(1.0,-dot(d,n)))
    eta=n_from/n_to
    k=1-eta*eta*(1-cosi*cosi)
    if k<0:
        return unit(add(d,mul(n,2*cosi))), True
    return unit(add(mul(d,eta),mul(n,eta*cosi-sqrt(max(0.0,k))))), False


def trace_bundle(origin: Vec, directions: Iterable[Vec], interfaces: Iterable[Segment], *, max_bounces: int=32, max_distance: float=1e6, epsilon: float=1e-8) -> list[list[Vec]]:
    """Trace multiple rays from one origin against a shared interface scene.

    Directions are consumed once and results preserve their input order. Each
    path is independent; no ray-to-ray interaction or intensity is modeled.
    """
    _point(origin)
    rays = tuple(directions)
    walls = tuple(interfaces)
    if not all(isinstance(w, Segment) for w in walls):
        raise TypeError('interfaces must contain Segment values')
    # Validate all directions before tracing so malformed input fails atomically.
    for direction in rays:
        _point(direction)
        unit(direction)
    return [propagate(origin, direction, walls, max_bounces=max_bounces,
                      max_distance=max_distance, epsilon=epsilon)
            for direction in rays]


def propagate(origin: Vec, direction: Vec, interfaces: Iterable[Segment], *, max_bounces: int=32, max_distance: float=1e6, epsilon: float=1e-8) -> list[Vec]:
    """Trace a single ray. Total internal reflection is handled exactly; stops at limits."""
    _point(origin); d=unit(direction)
    if isinstance(max_bounces,bool) or not isinstance(max_bounces,int) or max_bounces<0: raise ValueError('max_bounces must be a nonnegative integer')
    if not isfinite(max_distance) or max_distance<=0: raise ValueError('max_distance must be finite and positive')
    if not isfinite(epsilon) or epsilon<=0: raise ValueError('epsilon must be finite and positive')
    walls=tuple(interfaces)
    if not all(isinstance(w,Segment) for w in walls): raise TypeError('interfaces must contain Segment values')
    points=[origin]; travelled=0.0
    for _ in range(max_bounces):
        hits=[h for w in walls if (h:=intersect(origin,d,w)) is not None]
        if not hits: break
        hit=min(hits,key=lambda h:h.distance)
        if travelled+hit.distance>max_distance: break
        points.append(hit.point); travelled+=hit.distance
        d, _total_reflection = refract(d,hit.normal,hit.n_from,hit.n_to)
        origin=add(hit.point,mul(d,epsilon))
    return points

if __name__=='__main__':
    wall=Segment((5,-2),(5,2),1.0,1.5)
    print(propagate((0,0),(1,0),[wall]))
