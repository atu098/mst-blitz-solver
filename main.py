# Minimum Spanning Tree Blitz solver.
#
# Algorithm choice, and why:
#   The caps are 50,000 vertices and 100,000 edges, weights in
#   [0, 2^62).  That shape decides everything below.
#
#   * Kruskal over Prim.  Prim needs an adjacency list (a Python-level
#     loop over every edge to build it) plus a heap push per relaxed
#     edge; on the dense case (390 vertices, ~78k edges) that is tens
#     of thousands of heap operations to pick only 389 tree edges.
#     Kruskal instead leans on list.sort(), which runs entirely in C,
#     and stops scanning the moment n-1 edges are taken -- on dense
#     or star-shaped inputs the tree is complete after looking at a
#     small prefix of the sorted edges, so most edges are never even
#     touched by Python code.
#   * Parsing is the real cost at this size (the file is a few MB of
#     decimal text), so it is kept in C too: bytes.split() plus
#     map(int, ...) converts every token without a Python-level loop.
#     A hand-rolled byte scanner in Python is several times slower,
#     and float parsing is forbidden territory anyway -- weights near
#     2^53..2^54 differ by 1, which float64 cannot represent, and the
#     answer itself can pass 2^63, so every value stays an exact
#     Python int from token to total.
#   * Each edge is packed into one int, (w << 32) | (u << 16) | v.
#     That fits because n <= 50,000 < 65,536, so a vertex id needs
#     only 16 bits, and w < 2^62 sits above both ids.  Sorting a
#     list of plain ints is measurably faster than sorting tuples
#     (no tuple allocation, one comparison instead of a tuple walk),
#     and the packed order is exactly weight order, ties broken by
#     endpoints -- harmless, since equal-weight edges may be taken
#     in any order and the MST total is the same.  Unpacking in the
#     scan is two shifts and a mask; the weight is only shifted out
#     for edges actually taken into the tree.
#   * Union-find uses iterative path halving (no recursion -- a
#     49,800-vertex chain would blow the recursion limit) and union
#     by size, keeping trees shallow on path/star inputs.  The find
#     loops are inlined in the scan rather than factored into a
#     helper, because 100k edges means up to 200k finds and Python
#     function-call overhead would rival the work itself.
#   * Loops (u == v) need no special case: both ends find the same
#     root and the edge is skipped.  Repeated edges likewise fall
#     out naturally -- the lightest copy unions first, later copies
#     find one root.  Zero-weight edges are ordinary edges here.
#   * Disconnected graphs are detected by counting taken edges:
#     fewer than n-1 after scanning everything means -1, including
#     the isolated-vertex case.  The m < n-1 shortcut answers -1
#     from the header alone, before parsing the body at all.
#   * One vertex is connected with total 0, handled up front.
#
# I/O contract: read the single file in /input, write the matching
# /output/<id>.out with one line, the exact integer or -1.

from os import listdir


def solve() -> None:
    name = listdir("/input")[0]
    with open("/input/" + name, "rb") as fh:
        data = fh.read()

    # Header first: n and m sit on the first line, and two answers
    # (single vertex, too few edges to ever connect) need nothing
    # else from the file.
    head, _, _ = data.partition(b"\n")
    n_str, _, m_str = head.partition(b" ")
    n = int(n_str)
    if n == 1:
        answer = 0
    elif int(m_str) < n - 1:
        answer = -1
    else:
        answer = kruskal(n, data)

    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open("/output/" + out_name, "w") as fh:
        fh.write(str(answer))
        fh.write("\n")


def kruskal(n: int, data: bytes) -> int:
    # Flat token stream: [n, m, u0, v0, w0, u1, v1, w1, ...].
    # One iterator fed to zip three times walks it in triples, and
    # the comprehension packs each edge into a single int (above).
    nums = list(map(int, data.split()))
    it = iter(nums)
    next(it)
    next(it)
    edges = [(w << 32) | (u << 16) | v for u, v, w in zip(it, it, it)]
    del nums, data, it
    edges.sort()

    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0
    need = n - 1

    for e in edges:
        u = (e >> 16) & 65535
        v = e & 65535
        # Find u's root with path halving: each step points a node
        # at its grandparent, flattening the tree as we climb.
        ru = u
        while parent[ru] != ru:
            parent[ru] = parent[parent[ru]]
            ru = parent[ru]
        rv = v
        while parent[rv] != rv:
            parent[rv] = parent[parent[rv]]
            rv = parent[rv]
        if ru == rv:
            continue
        # Union by size: smaller tree hangs under the larger root.
        if size[ru] < size[rv]:
            ru, rv = rv, ru
        parent[rv] = ru
        size[ru] += size[rv]
        total += e >> 32
        taken += 1
        if taken == need:
            return total
    return -1


if __name__ == "__main__":
    solve()
