"""Dense, bounded two-list joins with a fixed sum and periodic histograms."""

def _integer(x):
    if type(x) is not int:
        raise TypeError("expected a plain integer")
    return x


def _pack(n, positions, mirror=False):
    bits = bytearray((n + 7)//8)
    for x in positions:
        if not 0 <= _integer(x) < n:
            raise ValueError("position outside grid")
        i = n-1-x if mirror else x
        bits[i >> 3] |= 1 << (i & 7)
    return int.from_bytes(bits, "little")


class PairIndex:
    """Index two sets of positions from range(width). Inputs may be generators."""

    __slots__ = ("_width", "_left", "_reversed")

    def __init__(self, width, left, right):
        if _integer(width) <= 0:
            raise ValueError("width must be positive")
        self._width = width
        self._left = _pack(width, left)
        self._reversed = _pack(width, right, True)

    def mask(self, total):
        """Return one bit per left position x such that total-x is on the right."""
        n = self._width
        if not 0 <= _integer(total) <= 2*n-2:
            return 0
        offset = n-1-total
        b = self._reversed
        return self._left & (b >> offset if offset >= 0 else b << -offset)

    def counts(self, total, edges, period=1):
        """Count distinct matches by half-open interval and absolute phase x % period."""
        edges = tuple(edges)
        if len(edges) < 2:
            raise ValueError("at least two edges required")
        n = self._width
        if not 1 <= _integer(period) <= n:
            raise ValueError("period must be in [1,width]")
        if not all(0 <= _integer(x) <= n for x in edges):
            raise ValueError("edges outside grid")
        if any(a > b for a, b in zip(edges, edges[1:])):
            raise ValueError("edges must be nondecreasing")

        matches = self.mask(total)
        out = []
        for a, b in zip(edges, edges[1:]):
            length = b - a
            window = (matches >> a) & ((1 << length) - 1)
            phases = [0] * period
            if window:
                runs = (length + period - 1) // period
                stripes = ((1 << (period * runs)) - 1) // ((1 << period) - 1)
                for r in range(min(length, period)):
                    phases[(a+r) % period] = (window & (stripes << r)).bit_count()
            out.append(tuple(phases))
        return tuple(out)
