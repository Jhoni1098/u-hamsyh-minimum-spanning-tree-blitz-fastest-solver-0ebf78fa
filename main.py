"""Exact minimum spanning tree total weight, or -1 if disconnected.

Reads the single graph file in the input directory (MAKEFUN_INPUT_DIR,
falling back to /input) and writes the answer to the matching .out file
in the output directory (MAKEFUN_OUTPUT_DIR, falling back to /output).

Format: first line "n m", then m lines "u v w" with 0-based endpoints
and 0 <= w < 2^62.  n <= 50000, m <= 100000.

Method: Kruskal.  Edges are packed into single ints (w << 17) | index
(the index fits in 17 bits because m <= 100000 < 2^17), sorted with the
built-in sort, then scanned with an iterative union-find (path halving,
union by size) that stops once n - 1 edges are taken.  The total is a
Python int, so answers past 2^63 stay exact.

Parsing: the input is plain decimal numbers separated by single spaces
and newlines, so replacing those separators with commas turns it into a
JSON array of integers, which the standard library's C scanner parses
faster than split() + int() per token.  Small inputs use split()/int()
directly and skip the scanner setup.

When the lines are short the weights have few digits; if the largest
weight is at most 128, counting buckets by weight replace packing and
sorting.  The answer file is written and closed before os._exit(0),
which skips interpreter shutdown work over the large temporary lists.
"""

import os


class _ScannerContext:
    """Minimal context object for _json.make_scanner (see json.decoder)."""

    strict = True
    object_hook = None
    object_pairs_hook = None
    parse_int = int
    parse_float = float
    memo = {}

    @staticmethod
    def parse_constant(_name):
        return None


_SEPARATORS = bytes.maketrans(b" \n", b",,")


def _parse(data):
    if len(data) > 65536:
        try:
            from _json import make_scanner

            text = "[" + data.translate(_SEPARATORS)[:-1].decode() + "]"
            return make_scanner(_ScannerContext())(text, 0)[0]
        except Exception:
            pass
    return list(map(int, data.split()))


def main():
    inp = os.getenv("MAKEFUN_INPUT_DIR") or "/input"
    out = os.getenv("MAKEFUN_OUTPUT_DIR") or "/output"
    name = os.listdir(inp)[0]
    fd = os.open(inp + "/" + name, os.O_RDONLY)
    data = os.read(fd, 1 << 22)
    os.close(fd)

    # Header first: trivial cases need no edge parsing at all.
    head = data.split(b"\n", 1)[0].split()
    n = int(head[0])
    m = int(head[1])
    if n == 1:
        answer = 0
    elif m < n - 1:
        answer = -1
    else:
        nums = _parse(data)
        us = nums[2::3]
        vs = nums[3::3]
        ws = nums[4::3]
        parent = list(range(n))
        size = [1] * n
        total = 0
        taken = 0
        need = n - 1

        # Short lines mean few-digit weights.  If the largest weight is
        # tiny, counting buckets beat packing + sorting outright; the
        # length gate keeps the max() scan off the large-weight tests.
        maxw = max(ws) if len(data) < 15 * m else -1
        if 0 <= maxw <= 128:
            buckets = [[] for _ in range(maxw + 1)]
            for i, w in enumerate(ws):
                buckets[w].append(i)
            for w, bucket in enumerate(buckets):
                for i in bucket:
                    ru = us[i]
                    rv = vs[i]
                    while parent[ru] != ru:
                        parent[ru] = parent[parent[ru]]
                        ru = parent[ru]
                    while parent[rv] != rv:
                        parent[rv] = parent[parent[rv]]
                        rv = parent[rv]
                    if ru != rv:
                        if size[ru] >= size[rv]:
                            parent[rv] = ru
                            size[ru] += size[rv]
                        else:
                            parent[ru] = rv
                            size[rv] += size[ru]
                        total += w
                        taken += 1
                        if taken == need:
                            break
                if taken == need:
                    break
        else:
            edges = sorted([(w << 17) | i for i, w in enumerate(ws)])
            for e in edges:
                i = e & 131071
                ru = us[i]
                rv = vs[i]
                while parent[ru] != ru:
                    parent[ru] = parent[parent[ru]]
                    ru = parent[ru]
                while parent[rv] != rv:
                    parent[rv] = parent[parent[rv]]
                    rv = parent[rv]
                if ru != rv:
                    if size[ru] >= size[rv]:
                        parent[rv] = ru
                        size[ru] += size[rv]
                    else:
                        parent[ru] = rv
                        size[rv] += size[ru]
                    total += e >> 17
                    taken += 1
                    if taken == need:
                        break
        answer = total if taken == need else -1

    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    fd = os.open(out + "/" + out_name, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    os.write(fd, (str(answer) + "\n").encode())
    os.close(fd)
    os._exit(0)


main()
