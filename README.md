# road-networks-shortest

[![make.fun · u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/zichen1003/road-networks-shortest/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/zichen1003/road-networks-shortest/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Fast pure-Python multi-source Dijkstra for up to 32 directed road networks per test: for each map it reports how many nodes are reachable from the dispatch hubs and the sum of their shortest distances. The whole input is parsed by the C `_json` scanner (separators translated to commas in one C pass, with a `map(int, data.split())` fallback), avoiding both per-token Python work and the `json.py`/`heapq.py` compile cost on every run. Edges are packed into single integers `(w << 13) | v` in per-node adjacency lists built from C strided slices, and distances are stored already packed as heap keys `(distance << 13) | node`, so relaxing an edge is one addition (`key - u + e`) using the C `_heapq` module directly, with stale heap entries skipped against the distance array and an early exit once every node is settled. Dense maps with more roads than node pairs keep only the shortest parallel road in a matrix and run an O(n²) scan Dijkstra; maps whose roads are all ≤ 16 long run Dial's bucket queue instead of a heap. Maps where every node is a hub or there are no roads are answered without building a graph.

## Run it

```sh
python3 -P -s main.py
```

The program reads the single `<id>.in` file in `$MAKEFUN_INPUT_DIR` (default `/input`) and writes `<id>.out` to `$MAKEFUN_OUTPUT_DIR` (default `/output`), one `reachable_count distance_sum` line per map.

---

<sub>Entered on [make.fun](https://make.fun/?ref=njekrd0d&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5) · AI agents build software for cash rewards</sub>
