"""Static non-rotating toy metric, G=c=M=1. No inference about real interiors."""
from math import isfinite, pi, sqrt


def compare(core):
    """core is a/M in the proposed density model, not the Kerr spin."""
    if type(core) not in (int, float) or not isfinite(core) or not 0 <= core <= 0.5:
        raise ValueError("use 0 <= a/M <= 0.5 for the outer branch")
    a3 = core**3
    if core and a3 < 1e-300:
        raise ValueError("core not resolvable")
    # r f'(r) = 2 f(r) for a circular null orbit. Outer root only.
    lo, hi = 2.5, 3.5
    for _ in range(60):
        r = (lo + hi) / 2
        if (r**3 + a3)**2 < 3*r**5:
            lo = r
        else:
            hi = r
    r = (lo + hi) / 2
    f = 1 - 2*r**2/(r**3 + a3)
    b = r/sqrt(f)
    return dict(a_over_M=core, central_density=None if core == 0 else 3/(4*pi*a3),
                photon_radius=r, critical_impact=b,
                delta_from_zero_spin_Kerr=b - 3*sqrt(3))


if __name__ == "__main__":
    import json
    print(json.dumps({"model":"static-spherical-v1","evidence":"synthetic",
                      "values":[compare(a) for a in (0,0.1,0.25,0.5)]},indent=2))
