#!/usr/bin/env python3
"""Node.csv와 Edge.csv로 웹사이트용 data.json을 만든다.

사용법:
    python3 tools/build_site_data.py <기존 data.json> <새 data.json>
    python3 tools/build_site_data.py --check          (CSV 검사만 함)

CSV만 고친 뒤 실행하면 된다. 이미 있는 승려의 위치(x, y)와 번호(nodeId)는
기존 data.json에서 그대로 가져오고, 새 승려는 스승 가까이 빈 자리에 놓는다.
표준 라이브러리만 쓴다.
"""
import csv
import json
import math
import re
import sys
from collections import Counter, defaultdict, deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NODE_CSV = ROOT / "서역중화해동불조원류-해동원류-Node.csv"
EDGE_CSV = ROOT / "서역중화해동불조원류-해동원류-Edge.csv"

# CSV 열 이름과 data.json 속성 이름이 같은 항목(빈 값은 data.json에 넣지 않는다)
TEXT_FIELDS = ["hanzi", "note"]
# generation은 법맥으로 계산한 값인데 사이트는 이 값이 있으면 "원문 표기"로 보여 주므로 넣지 않는다.
# 넣지 않으면 사이트가 스스로 세대를 센다.
OPTIONAL_FIELDS = ["school", "folio", "imageNo", "order",
                   "authorityId", "authorityMatch", "oldLabel"]
RENAMED = {"birthDate": "birthdate", "deathDate": "deathdate",
           "originAnnotation": "originannotation", "transAnnotation": "transannotation"}


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def check(nodes, edges):
    """CSV의 오류를 문장으로 모아 돌려준다. 빈 목록이면 이상이 없는 것이다."""
    errors = []
    for field in ("id", "nodeId"):
        for value, count in Counter(n[field] for n in nodes).items():
            if count > 1 or not value:
                errors.append(f"{field} 값이 비었거나 겹침: {value!r} ({count}번)")
    names = {n["id"]: n for n in nodes}
    for n in nodes:
        if not n["nodeId"].isdigit():
            errors.append(f"nodeId가 숫자가 아님: {n['id']} {n['nodeId']!r}")
        if not n["hanzi"] or n["hanzi"] != n["hanzi"].strip():
            errors.append(f"한자가 비었거나 앞뒤에 공백이 있음: {n['id']}")
        if n["folio"] and not re.fullmatch(r"\d+[ab]", n["folio"]):
            errors.append(f"면수 형식이 다름: {n['id']} {n['folio']}")
        if bool(n["generation"]) != bool(n["generationBase"]):
            errors.append(f"generation과 generationBase 중 하나만 있음: {n['id']}")
        if bool(n["authorityId"]) != (n["authorityMatch"] in ("confirmed", "candidate")):
            errors.append(f"전거 항목이 맞지 않음: {n['id']}")
    bases = defaultdict(list)
    for name in names:
        bases[re.sub(r"_\d+$", "", name)].append(name)
    for base, group in bases.items():
        if len(group) > 1 and base in group:
            errors.append(f"동명이인인데 번호가 없음: {base}")
        if len(group) == 1 and group[0] != base:
            errors.append(f"동명이인이 없는데 번호가 있음: {group[0]}")
    for pair, count in Counter((e["source"], e["target"]) for e in edges).items():
        if count > 1:
            errors.append(f"관계가 겹침: {pair}")
        if pair[0] == pair[1]:
            errors.append(f"자기 자신을 가리킴: {pair[0]}")
        for name in pair:
            if name not in names:
                errors.append(f"Node.csv에 없는 이름: {name}")
    if errors:
        return errors
    # 처음 실린 관계를 따라 올라가며 세대를 확인한다.
    master, linked = {}, set()
    for e in edges:
        master.setdefault(e["target"], e["source"])
        linked.update((e["source"], e["target"]))
    errors += [f"관계가 하나도 없음: {name}" for name in names if name not in linked]
    for n in nodes:
        name, steps, seen = n["id"], 0, set()
        while name in master and name not in ("청허 휴정", "부휴 선수"):
            if name in seen:
                errors.append(f"관계가 순환함: {n['id']}")
                break
            seen.add(name)
            name, steps = master[name], steps + 1
        expected = (str(steps), name.split()[0]) if name in ("청허 휴정", "부휴 선수") else ("", "")
        if (n["generation"], n["generationBase"]) != expected:
            errors.append(f"세대가 법맥과 다름: {n['id']} "
                          f"(CSV {n['generationBase']} {n['generation']}, 계산 {expected[1]} {expected[0]})")
    return errors


def centralities(ids, children):
    """Gephi와 같은 방식(유향, 비정규화 매개 중심성)으로 계산한다."""
    result = {}
    between = dict.fromkeys(ids, 0.0)
    for start in ids:
        dist, paths, before, order = {start: 0}, Counter({start: 1}), defaultdict(list), []
        queue = deque([start])
        while queue:
            v = queue.popleft()
            order.append(v)
            for w in children[v]:
                if w not in dist:
                    dist[w] = dist[v] + 1
                    queue.append(w)
                if dist[w] == dist[v] + 1:
                    paths[w] += paths[v]
                    before[w].append(v)
        share = defaultdict(float)
        for w in reversed(order):
            for v in before[w]:
                share[v] += paths[v] / paths[w] * (1 + share[w])
            if w != start:
                between[w] += share[w]
        far = [d for d in dist.values() if d]
        result[start] = {
            "Eccentricity": float(max(far, default=0)),
            "Closeness Centrality": len(far) / sum(far) if far else 0.0,
            "Harmonic Closeness Centrality": sum(1 / d for d in far) / len(far) if far else 0.0,
        }
    for i in ids:
        result[i]["Betweenness Centrality"] = between[i]
    return result


def interpolate_color(table, degree):
    """제자 수에 따른 색. 표에 없는 제자 수는 이웃한 두 값 사이에서 정한다."""
    if degree in table:
        return table[degree]
    low = max((d for d in table if d < degree), default=min(table))
    high = min((d for d in table if d > degree), default=max(table))
    if low >= high:
        return table[max(table)]
    a, b = (list(map(int, re.findall(r"\d+", table[d]))) for d in (low, high))
    t = (degree - low) / (high - low)
    return "rgb(%s)" % ",".join(str(round(x + (y - x) * t)) for x, y in zip(a, b))


def edge_color(source, target):
    """관계선의 색은 두 승려 색의 중간값이다."""
    a, b = (list(map(int, re.findall(r"\d+", n["color"]))) for n in (source, target))
    return "rgb(%s)" % ",".join(str((x + y) // 2) for x, y in zip(a, b))


def free_spot(parent, siblings, placed):
    """스승 둘레에서 다른 승려와 가장 멀리 떨어진 자리를 고른다."""
    px, py = parent["x"], parent["y"]
    gaps = [math.dist((px, py), (s["x"], s["y"])) for s in siblings]
    radius = sum(gaps) / len(gaps) if gaps else 150.0
    spots = [(px + radius * k * math.cos(a * math.pi / 36), py + radius * k * math.sin(a * math.pi / 36))
             for k in (0.7, 1.0) for a in range(72)]
    return max(spots, key=lambda s: min(math.dist(s, (n["x"], n["y"])) for n in placed))


def build(nodes, edges, old):
    old_nodes = {n["id"]: n for n in old["nodes"]}
    colors = {int(n["attributes"]["Out-Degree"]): n["color"] for n in old["nodes"]}
    number = {n["id"]: n["nodeId"] for n in nodes}
    children, masters = defaultdict(list), defaultdict(list)
    for e in edges:
        children[number[e["source"]]].append(number[e["target"]])
        masters[number[e["target"]]].append(number[e["source"]])
    metrics = centralities([n["nodeId"] for n in nodes], children)

    rows = {n["nodeId"]: n for n in nodes}
    sequence = [i for i in old_nodes if i in rows] + [i for i in rows if i not in old_nodes]
    placed, out = {i: old_nodes[i] for i in sequence if i in old_nodes}, []
    for i in sequence:
        row, before = rows[i], old_nodes.get(i)
        outdeg, indeg = len(children[i]), len(masters[i])
        if before:
            spot, module = (before["x"], before["y"]), before["attributes"]["Modularity Class"]
        else:
            parent = placed[masters[i][0]]
            siblings = [placed[c] for c in children[masters[i][0]] if c in placed]
            spot = free_spot(parent, siblings, placed.values())
            module = parent["attributes"]["Modularity Class"]
        attributes = {
            "Out-Degree": str(outdeg), "In-Degree": str(indeg), "Degree": str(outdeg + indeg),
            "Weighted Out-Degree": str(float(outdeg)), "Weighted In-Degree": str(float(indeg)),
            "Weighted Degree": str(float(outdeg + indeg)), "Modularity Class": module,
        }
        for key, value in metrics[i].items():
            was = float(before["attributes"][key]) if before else None
            same = was is not None and math.isclose(was, value, rel_tol=1e-6, abs_tol=1e-9)
            attributes[key] = before["attributes"][key] if same else str(value)
        for key in TEXT_FIELDS + OPTIONAL_FIELDS:
            if row[key]:
                attributes[key] = row[key]
        for key, name in RENAMED.items():
            if row[key]:
                attributes[name] = row[key]
        same = before and before["attributes"]["Out-Degree"] == str(outdeg)
        node = {"label": row["id"], "x": spot[0], "y": spot[1], "id": i, "attributes": attributes,
                "color": before["color"] if same else interpolate_color(colors, outdeg),
                "size": before["size"] if same else round(30 + 5.4 * outdeg, 4)}
        placed[i] = node
        out.append(node)

    old_edges = {(e["source"], e["target"]): e for e in old["edges"]}
    pairs = {(number[e["source"]], number[e["target"]]): e["relation"] for e in edges}
    next_id = max(int(e["id"]) for e in old["edges"]) + 1
    links = []
    for pair in [p for p in old_edges if p in pairs] + [p for p in pairs if p not in old_edges]:
        if pair in old_edges:
            edge_id = old_edges[pair]["id"]
        else:
            edge_id, next_id = str(next_id), next_id + 1
        links.append({"source": pair[0], "target": pair[1], "id": edge_id,
                      "attributes": {"relation": pairs[pair]},
                      "color": edge_color(placed[pair[0]], placed[pair[1]]), "size": 1.0})
    return {"nodes": out, "edges": links}


def main(args):
    nodes, edges = read_csv(NODE_CSV), read_csv(EDGE_CSV)
    errors = check(nodes, edges)
    for e in errors:
        print("오류:", e)
    if errors:
        return 1
    print(f"CSV 이상 없음: 승려 {len(nodes)}명, 관계 {len(edges)}건")
    if args == ["--check"]:
        return 0
    if len(args) != 2:
        print(__doc__)
        return 2
    old = json.loads(Path(args[0]).read_text(encoding="utf-8"))
    data = build(nodes, edges, old)
    Path(args[1]).write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print("저장함:", args[1])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
