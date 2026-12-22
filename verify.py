"""Verify restricted machine-order exclusion certificates. Python 3.10+, stdlib only."""
import argparse
import hashlib
import json
from collections import deque
from functools import lru_cache
from pathlib import Path
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
PIN = "68e5de6ecf1627425f3e3cbf896341aa053c4846"
BASE = f"https://raw.githubusercontent.com/ScheduleOpt/benchmarks/{PIN}/jobshop/"
INF = 10**9


def require(test, message):
    if not test:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def load_input(directory, name, expected, fetch):
    path = directory / name
    if not path.exists() and fetch:
        folder = "solutions/" if name.endswith(".json") else "instances/text/Taillard1993/"
        with urlopen(BASE + folder + name, timeout=45) as stream:
            data = stream.read(3_000_000)
        require(digest(data) == expected, f"unexpected source file {name}")
        directory.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    data = path.read_bytes()
    require(digest(data) == expected, f"wrong input hash for {name}")
    return data


def instance(raw, queues, reference):
    rows = [list(map(int, line.split())) for line in raw.decode().splitlines() if line.strip()]
    n, m = rows.pop(0)
    require(len(rows) == n and len(queues) == m, "dimensions")
    for row in rows:
        require(len(row) == 2*m and sorted(row[::2]) == list(range(m)), "machine permutation")
        require(min(row[1::2]) > 0, "processing time")
    duration = [d for row in rows for d in row[1::2]]
    machine = [t for row in rows for t in row[::2]]
    require(sorted(x for line in queues for x in line) == list(range(n*m)), "partition")
    for t, line in enumerate(queues):
        require(len(line) == n and all(machine[x] == t for x in line), "machine identity")

    # Reconstruct an earliest reference schedule by a topological pass.
    children = [[] for _ in duration]
    indegree = [0] * (n*m)
    for chain in queues + [list(range(j*m, (j+1)*m)) for j in range(n)]:
        for u, v in zip(chain, chain[1:]):
            children[u].append(v)
            indegree[v] += 1
    ready = deque(x for x, d in enumerate(indegree) if d == 0)
    finish = duration.copy()
    visited = 0
    while ready:
        x = ready.popleft()
        visited += 1
        for y in children[x]:
            finish[y] = max(finish[y], finish[x] + duration[y])
            indegree[y] -= 1
            if indegree[y] == 0:
                ready.append(y)
    require(visited == n*m and max(finish) == reference, "reference cycle or incorrect length")
    return n, m, duration


@lru_cache(None)
def graph(n, r):
    """List each transition exactly once, in increasing prefix size."""
    index = {0: 0}
    todo = deque([0])
    edges = []
    paths = {0: 1}
    while todo:
        used = todo.popleft()
        if used == (1 << n) - 1:
            continue
        first = next(j for j in range(n) if not (used >> j) & 1)
        for j in range(first, min(first + r, n)):
            if (used >> j) & 1:
                continue
            nxt = used | (1 << j)
            if nxt not in index:
                index[nxt] = len(index)
                todo.append(nxt)
                paths[nxt] = 0
            paths[nxt] += paths[used]
            edges.append((index[used], index[nxt], j, used))
    return len(index), edges, paths[(1 << n) - 1]


def verify_tree(problem, queues, r, horizon, tree):
    n, m, length = problem
    count, edges, orders = graph(n, r)
    # State copies share immutable transition lists. Propagation only replaces lists.
    def force(state, t, u, v):
        require(all(type(i) is int for i in [t, u, v]), "non-integer decision")
        require(0 <= t < m and 0 <= u < n and 0 <= v < n and u != v, "invalid decision")
        heads, tails, live = [part.copy() for part in state]
        live[t] = [e for e in live[t] if e[2] != v or (e[3] >> u) & 1]
        return heads, tails, live

    def possible(state):
        heads, tails, live = state
        while True:
            changed = False
            for base in range(0, n*m, m):
                for x in range(base+1, base+m):
                    heads[x] = max(heads[x], heads[x-1] + length[x-1])
                for x in range(base+m-2, base-1, -1):
                    tails[x] = max(tails[x], tails[x+1] + length[x+1])
            if any(heads[x] + length[x] + tails[x] > horizon for x in range(n*m)):
                return False
            for t, line in enumerate(queues):
                f = [INF] * count
                b = [INF] * count
                f[0] = b[-1] = 0
                for a, z, j, _ in live[t]:
                    x = line[j]
                    f[z] = min(f[z], max(f[a], heads[x]) + length[x])
                if f[-1] > horizon:
                    return False
                for a, z, j, _ in reversed(live[t]):
                    x = line[j]
                    b[a] = min(b[a], max(b[z], tails[x]) + length[x])
                if b[0] > horizon:
                    return False
                h = [INF] * n
                q = [INF] * n
                keep = []
                for edge in live[t]:
                    a, z, j, _ = edge
                    x = line[j]
                    left, right = max(heads[x], f[a]), max(tails[x], b[z])
                    if left + length[x] + right <= horizon:
                        keep.append(edge)
                        h[j] = min(h[j], left)
                        q[j] = min(q[j], right)
                if len(keep) != len(live[t]):
                    live[t] = keep
                    changed = True
                for j, x in enumerate(line):
                    if h[j] == INF:
                        return False
                    if h[j] > heads[x] or q[j] > tails[x]:
                        heads[x], tails[x] = h[j], q[j]
                        changed = True
            if not changed:
                return True

    def walk(node, state):
        # Each inference needs a fresh contradiction. No numerical claims in
        # the supplied proof are trusted. A split requires BOTH subtrees.
        failed = 0
        for t, u, v in node.get("failed", []):
            require(not possible(force(state, t, u, v)), f"unproved direction {t,u,v}")
            state = force(state, t, v, u)
            failed += 1
        if node.get("leaf") is True:
            require("split" not in node and "children" not in node, "ambiguous leaf")
            require(not possible(state), "unproved leaf")
            return failed, 1
        t, u, v = node["split"]
        one, two = node["children"]
        a, b = walk(one, force(state, t, u, v))
        c, d = walk(two, force(state, t, v, u))
        return a+c+failed, b+d

    initial = ([0]*(n*m), [0]*(n*m), [edges]*m)
    if tree is None:
        return possible(initial)
    return (*walk(tree, initial), orders)


def run(folder, fetch=False, selected=None, radii=(3, 4)):
    cases = json.loads((HERE / "manifest.json").read_text())
    def read(name):
        return load_input(folder, name, cases["inputs"][name], fetch)
    bounds = {e["instance"]: e for e in json.loads(read("bks.json"))}
    refs = {e["instance"]: e for e in json.loads(read("solutions.json"))}
    totals = {r: [0, 0, 0] for r in radii}
    for key, info in cases["instances"].items():
        if selected and key not in selected:
            continue
        alias = key + "js"
        ub = bounds[alias]["upper_bound"]
        ref = refs[alias]
        queues = ref["solution"]
        data = instance(read(alias + ".txt"), queues, ref["makespan"])
        require(info["target"] == ub-1 and ref["makespan"] >= ub, "target mismatch")
        for r in radii:
            if str(r) not in info["proofs"]:
                continue
            raw = (HERE / "proofs" / f"{key}-r{r}.json").read_bytes()
            require(digest(raw) == info["proofs"][str(r)], "proof file changed")
            require(verify_tree(data, queues, r, ref["makespan"], None), "positive control")
            f, l, ways = verify_tree(data, queues, r, ub-1, json.loads(raw))
            print(f"{key} r={r} H={ub-1} excluded | probes={f} leaves={l} orders/machine={ways}", flush=True)
            for j, v in enumerate([1, f, l]):
                totals[r][j] += v
    require(sum(t[0] for t in totals.values()) > 0, "no matching certificates")
    if not selected:
        for r in radii:
            require(totals[r][0] == {3: 12, 4: 5}[r], "incomplete suite")
    print("Verified [instances, failed directions, leaves]", totals)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data", type=Path, default=HERE / "inputs")
    ap.add_argument("--fetch", action="store_true", help="fetch missing benchmark inputs from pinned GitHub commit")
    ap.add_argument("--case", action="append", help="case identifier, e.g. ta40")
    ap.add_argument("--radius", type=int, choices=[3, 4])
    args = ap.parse_args()
    run(args.data, args.fetch, args.case, (args.radius,) if args.radius else (3, 4))
