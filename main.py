import os
from _heapq import heappop, heappush
from itertools import islice

INF = 1 << 62


def solve(data):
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
        # Adjacency with packed edges: (v << 20) | w  (w <= 1_000_000 < 2^20).
        # Self-loops are kept: with w >= 0 they can never improve a distance,
        # and skipping the u != v test makes the build loop cheaper.
        adj = [[] for _ in range(n)]
        it = islice(nums, p, edge_end)
        for u, v, w in zip(it, it, it):
            adj[u].append((v << 20) | w)
        p = edge_end

        # Multi-source Dijkstra from all hubs at once.  Heap keys are packed
        # into one int, (distance << 13) | node  (n <= 5000 < 8192), so heap
        # comparisons and entries stay cheap; stale entries are skipped by
        # comparing against dist[].
        dist = [INF] * n
        heap = []
        for h in hubs:
            dist[h] = 0
            heap.append(h)
        heap.sort()
        count = 0
        total = 0
        while heap:
            key = pop(heap)
            d = key >> 13
            u = key & 8191
            if d != dist[u]:
                continue
            count += 1
            total += d
            if count == n:
                break
            for e in adj[u]:
                v = e >> 20
                nd = d + (e & 1048575)
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd << 13) | v)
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
