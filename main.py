import os
from _heapq import heappop, heappush

INF = 1 << 62

# Parsing every integer is the single biggest cost, so use the C scanner
# behind the json module directly: importing json itself would compile
# json.py on every run, while _json is a C module like _heapq.  Turning
# the space/LF separators into commas (one C translate pass) makes the
# whole input a JSON array of ints; the trailing LF becomes a trailing
# comma, closed by a dummy 0 element that the counted parse never reads.
# Any surprise (no _json, no trailing LF, malformed bytes) falls back to
# the plain split-and-int parse.
try:
    from _json import make_scanner

    class _ScanCtx:
        object_hook = None
        object_pairs_hook = None
        parse_int = int
        parse_float = float
        parse_constant = int
        strict = True
        memo = {}

    _scan = make_scanner(_ScanCtx)
    _SEPS = bytes.maketrans(b" \n", b",,")
except Exception:
    _scan = None


def solve(data):
    if not data:
        return ""
    nums = None
    if _scan is not None and data[-1] == 10:
        try:
            nums = _scan("[" + data.translate(_SEPS).decode() + "0]", 0)[0]
        except Exception:
            nums = None
    if nums is None:
        nums = list(map(int, data.split()))
    if not nums:
        return ""
    t = nums[0]
    p = 1
    out = []
    append_out = out.append
    push = heappush
    pop = heappop
    for _ in range(t):
        n = nums[p]
        m = nums[p + 1]
        s = nums[p + 2]
        p += 3
        hubs = nums[p:p + s]
        p += s
        edge_end = p + 3 * m
        if s >= n:
            append_out(f"{n} 0")
            p = edge_end
            continue
        if m == 0:
            append_out(f"{s} 0")
            p = edge_end
            continue
        if m > n * n:
            # Dense map: more roads than node pairs, so most roads are
            # parallel duplicates.  Keep only the shortest road per pair
            # in a matrix (n < 160 here, since m <= 25000) and run the
            # O(n^2) scan Dijkstra over it -- no heap, and the relax loop
            # touches n entries per settled node instead of every road.
            # cur[] mirrors dist[] with settled nodes reset to INF, so the
            # nearest unsettled node is a C min()/index() scan.
            rows = [[INF] * n for _ in range(n)]
            for u, v, w in zip(nums[p:edge_end:3], nums[p + 1:edge_end:3],
                               nums[p + 2:edge_end:3]):
                row = rows[u]
                if w < row[v]:
                    row[v] = w
            p = edge_end
            dist = [INF] * n
            cur = [INF] * n
            for h in hubs:
                dist[h] = 0
                cur[h] = 0
            count = 0
            total = 0
            for _ in range(n):
                d = min(cur)
                if d == INF:
                    break
                u = cur.index(d)
                cur[u] = INF
                count += 1
                total += d
                for v, w in enumerate(rows[u]):
                    nd = d + w
                    if nd < dist[v]:
                        dist[v] = cur[v] = nd
            append_out(f"{count} {total}")
            continue
        # Small-weight maps (every road <= 16) run faster on Dial's bucket
        # queue than on a heap.  Roads are in random order, so a sample of
        # the first weights gates the full C max() check: a sample over 16
        # proves the map is not small-weight, and a sample under it is
        # always verified against every road before Dial is used.
        maxw = None
        if max(nums[p + 2:min(edge_end, p + 288):3]) <= 16:
            mw = max(nums[p + 2:edge_end:3])
            if mw <= 16:
                maxw = mw
        # Adjacency with packed edges: (w << 13) | v  (v < 5000 < 8192).
        # The three strided slices are built in C, so the build loop zips
        # plain lists instead of stepping an islice iterator.  Self-loops
        # are kept: with w >= 0 they can never improve a distance, and
        # skipping the u != v test makes the build loop cheaper.
        adj = [[] for _ in range(n)]
        for u, v, w in zip(nums[p:edge_end:3], nums[p + 1:edge_end:3],
                           nums[p + 2:edge_end:3]):
            adj[u].append((w << 13) | v)
        p = edge_end

        if maxw is not None:
            # Dial's algorithm: circular buckets of width maxw + 1, since
            # every queued distance lies within maxw of the current one.
            # Bucket append/pop replaces heap push/pop; stale entries are
            # skipped against dist[], as in the heap version.
            width = maxw + 1
            buckets = [[] for _ in range(width)]
            bapp = [b.append for b in buckets]
            dist = [INF] * n
            for h in hubs:
                dist[h] = 0
                buckets[0].append(h)
            pending = s
            curd = 0
            idx = 0
            count = 0
            total = 0
            while pending:
                b = buckets[idx]
                if not b:
                    curd += 1
                    idx += 1
                    if idx == width:
                        idx = 0
                    continue
                u = b.pop()
                pending -= 1
                if dist[u] != curd:
                    continue
                count += 1
                total += curd
                if count == n:
                    break
                for e in adj[u]:
                    w = e >> 13
                    v = e & 8191
                    nd = curd + w
                    if nd < dist[v]:
                        dist[v] = nd
                        j = idx + w
                        if j >= width:
                            j -= width
                        bapp[j](v)
                        pending += 1
            append_out(f"{count} {total}")
            continue

        # Multi-source Dijkstra from all hubs at once.  Distances are stored
        # already packed as heap keys, (distance << 13) | node, and an edge
        # is (w << 13) | v, so relaxing is one addition: the candidate key
        # for v is key - u + e, directly comparable with dist[v] (same low
        # bits v) and directly pushable.  Stale heap entries are skipped by
        # comparing the key against dist[u].
        dist = [INF] * n
        heap = []
        for h in hubs:
            dist[h] = h
            heap.append(h)
        heap.sort()
        count = 0
        total = 0
        while heap:
            key = pop(heap)
            u = key & 8191
            if key != dist[u]:
                continue
            count += 1
            total += key >> 13
            if count == n:
                break
            base = key - u
            for e in adj[u]:
                v = e & 8191
                nk = base + e
                if nk < dist[v]:
                    dist[v] = nk
                    push(heap, nk)
        append_out(f"{count} {total}")
    return "\n".join(out) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = None
    for entry in os.listdir(in_dir):
        if entry.endswith(".in"):
            name = entry
            break
    if name is None:
        return
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    result = solve(data)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w",
              encoding="utf-8", newline="\n") as f:
        f.write(result)


if __name__ == "__main__":
    main()
