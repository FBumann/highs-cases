"""A random meshed grid whose ratings leave the cheapest dispatch uncongested, so 'every line on' is optimal."""
import numpy as np
import polars as pl


def grid(n_bus, big_m, seed=0, headroom=1.5):
    r = np.random.default_rng(seed)
    xy = r.uniform(0, 1, (n_bus, 2))
    d = ((xy[:, None] - xy[None]) ** 2).sum(-1)
    edges = {(int(np.argmin(d[i, :i])), i) for i in range(1, n_bus)}
    for i in range(n_bus):
        for j in np.argsort(d[i])[1:3]:
            edges.add((min(i, int(j)), max(i, int(j))))
    edges = sorted(edges)
    a, b = np.array(edges).T
    sus = np.round(1 / r.uniform(0.0015, 0.08, len(edges)), 3)
    load = np.round(r.uniform(0, 1.2, n_bus) * (r.random(n_bus) < 0.6), 3)
    n_gen = max(3, n_bus // 5)
    at = r.choice(n_bus, n_gen, replace=False)
    p_max = np.round(r.uniform(1, 6, n_gen) * load.sum() * 1.6 / (3.5 * n_gen), 3)
    cost = np.round(r.uniform(300, 9000, n_gen), 2)
    p, left = np.zeros(n_gen), load.sum()
    for g in np.argsort(cost):
        p[g] = min(p_max[g], left)
        left -= p[g]
    assert left < 1e-9, 'the generators cover the load'
    lap = np.zeros((n_bus, n_bus))
    np.add.at(lap, (a, a), sus), np.add.at(lap, (b, b), sus)
    np.add.at(lap, (a, b), -sus), np.add.at(lap, (b, a), -sus)
    inj = -load.copy()
    np.add.at(inj, at, p)
    theta = np.r_[0, np.linalg.solve(lap[1:, 1:], inj[1:])]
    dt = theta[a] - theta[b]
    rating = np.round(np.maximum(headroom * abs(sus * dt), 0.5), 3)
    B = [f'b{i:04d}' for i in range(n_bus)]
    G = [f'g{i:04d}' for i in range(n_gen)]
    L = [f'l{i:04d}' for i in range(len(edges))]
    per = lambda dim, labels, v: pl.DataFrame({dim: labels, 'value': np.asarray(v, float)})
    sources = {
        'bus': B,
        'generator': G,
        'line': L,
        'generator.bus': pl.DataFrame({'generator': G, 'bus': [B[i] for i in at]}),
        'line.line_from': pl.DataFrame({'line': L, 'line_from': [B[i] for i in a]}),
        'line.line_to': pl.DataFrame({'line': L, 'line_to': [B[i] for i in b]}),
        'p_max': per('generator', G, p_max), 'marginal_cost': per('generator', G, cost), 'load': per('bus', B, load),
        'reference_angle': per('bus', B[:1], [0.0]),
        'susceptance': per('line', L, sus), 'rating': per('line', L, rating),
        'angle_max': round(max(0.52, headroom * abs(dt).max()), 3), 'angle_big_m': float(big_m),
    }
    return sources, float(p @ cost), L
