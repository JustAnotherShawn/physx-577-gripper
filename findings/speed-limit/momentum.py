"""Free three-body conservation check for the reduced line model. Assisted by Codex"""
from itertools import product
from idea.line_model import chain, momentum, step

def check():
    if not __debug__:
        raise SystemExit("Use Python without -O")
    peak = 0.0
    count = 0
    for overlaps, order, speed, withdraw in product(
        [(5, 5), (500, 500), (5, 500), (15, 5)],
        [(0, 1), (1, 0)], [0.0, 1.0, -1.0], [False, True]
    ):
        bodies, rows = chain(overlaps[0] * 1e-6, overlaps[1] * 1e-6, u=speed)
        initial = momentum(bodies)
        for _ in range(12):
            step(bodies, rows, 1e-4, order=order, withdraw=withdraw)
            residual = abs(momentum(bodies) - initial)
            assert residual < 1e-12, (overlaps, order, speed, withdraw, residual)
            peak = max(peak, residual)
        count += 1
    print(f"Line model: {count} free histories, peak momentum residual {peak:.4g} N s")

if __name__ == "__main__":
    check()
