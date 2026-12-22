"""Critical Path Method on a DAG of tasks (pure Python, no Flask/DB)."""

from collections import defaultdict, deque


class CycleError(ValueError):
    pass


def topological_order(ids, deps):
    succ, indeg = defaultdict(list), dict.fromkeys(ids, 0)
    for a, b in deps:
        if a in indeg and b in indeg:
            succ[a].append(b)
            indeg[b] += 1
    queue = deque(sorted(i for i, d in indeg.items() if d == 0))
    order = []
    while queue:
        n = queue.popleft()
        order.append(n)
        for m in succ[n]:
            indeg[m] -= 1
            if indeg[m] == 0:
                queue.append(m)
    if len(order) != len(indeg):
        raise CycleError("Circular dependency detected.")
    return order


def compute_schedule(durations, deps, near_threshold=2):
    """durations: {task_id: days}; deps: [(predecessor_id, successor_id)].

    Returns ES/EF/LS/LF/slack per task, the project duration and the critical
    path. Tasks with slack == 0 are critical; 0 < slack <= near_threshold are
    "near-critical" (one small delay away from becoming critical).
    """
    ids = list(durations)
    if not ids:
        return {"tasks": {}, "duration": 0, "critical_path": [], "order": []}
    order = topological_order(ids, deps)
    preds, succs = defaultdict(list), defaultdict(list)
    for a, b in deps:
        if a in durations and b in durations:
            preds[b].append(a)
            succs[a].append(b)

    es, ef = {}, {}
    for n in order:  # forward pass
        es[n] = max((ef[p] for p in preds[n]), default=0)
        ef[n] = es[n] + durations[n]
    total = max(ef.values())

    ls, lf = {}, {}
    for n in reversed(order):  # backward pass
        lf[n] = min((ls[s] for s in succs[n]), default=total)
        ls[n] = lf[n] - durations[n]

    tasks = {}
    for n in ids:
        slack = ls[n] - es[n]
        tasks[n] = {
            "es": es[n],
            "ef": ef[n],
            "ls": ls[n],
            "lf": lf[n],
            "slack": slack,
            "critical": slack == 0,
            "near": 0 < slack <= near_threshold,
        }
    critical = sorted((n for n in ids if tasks[n]["critical"]), key=lambda n: (es[n], n))
    return {"tasks": tasks, "duration": total, "critical_path": critical, "order": order}


def levels(order, deps):
    """Column index for drawing the graph: longest chain of predecessors."""
    preds = defaultdict(list)
    for a, b in deps:
        preds[b].append(a)
    lv = {}
    for n in order:
        lv[n] = max((lv[p] + 1 for p in preds[n] if p in lv), default=0)
    return lv


def find_path(deps, src, dst):
    succ = defaultdict(list)
    for a, b in deps:
        succ[a].append(b)
    stack, seen = [(src, [src])], set()
    while stack:
        node, path = stack.pop()
        if node == dst:
            return path
        if node in seen:
            continue
        seen.add(node)
        for m in succ[node]:
            stack.append((m, [*path, m]))
    return None


def would_create_cycle(deps, predecessor, successor):
    """Adding predecessor -> successor loops iff successor already reaches predecessor.
    Returns the offending path (list of ids) or None when the new edge is safe."""
    if predecessor == successor:
        return [predecessor]
    return find_path(deps, successor, predecessor)
