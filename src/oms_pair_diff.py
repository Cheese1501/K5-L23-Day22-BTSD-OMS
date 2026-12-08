"""So hai lượt gán CVAT for images 1.1 (OMS box và pose 17) để reviewer xem bất đồng.

Chỉ đọc XML, không sửa nhãn. Kết quả là bảng để người review mở ảnh và quyết định.

    python src/oms_pair_diff.py --a exports/before/oms.xml --b exports/after/oms.xml --out reports/pair_oms.csv
    python src/oms_pair_diff.py --a exports/before/pose.xml --b exports/after/pose.xml --pose --out reports/pair_pose.csv
    # Chỉ xét một số ảnh (ví dụ ảnh gán độc lập lần 2):
    python src/oms_pair_diff.py --a A.xml --b B.xml --images d22_wa08.jpg d22_wa11.jpg

Quy tắc ghép box giống docs/DECISIONS.md: greedy theo IoU, ngưỡng ghép 0,5, ghép xuyên lớp.
Cặp đã ghép bị đánh IoU thấp khi cạnh ngắn của box A trong [20, 50) và IoU < 0,70, hoặc >= 50 và IoU < 0,85.
Skeleton ghép theo thuộc tính seat. Điểm lệch khi khác trạng thái visible/occluded/outside,
hoặc cả hai không outside và lệch > 20 px.
"""
from __future__ import annotations

import argparse
import csv
import math
import sys
from pathlib import Path

from defusedxml import ElementTree as ET

ATTRS = ("seat", "age", "belt", "can_review")
COLUMNS = ("image", "kind", "label", "seat", "detail")


def load(path: Path) -> dict[str, dict]:
    images = {}
    for im in ET.parse(path).getroot().iter("image"):
        boxes, poses = [], []
        for b in im.findall("box"):
            boxes.append({
                "label": b.get("label"),
                "attrs": {a.get("name"): (a.text or "").strip() for a in b.findall("attribute")},
                "xyxy": tuple(float(b.get(k)) for k in ("xtl", "ytl", "xbr", "ybr")),
            })
        for sk in im.findall("skeleton"):
            pts = {}
            for p in sk.findall("points"):
                x, y = (float(v) for v in p.get("points").split(","))
                state = "outside" if p.get("outside") == "1" else "occluded" if p.get("occluded") == "1" else "visible"
                pts[int(p.get("label"))] = (state, x, y)
            seat = next((a.text for a in sk.findall("attribute") if a.get("name") == "seat"), None)
            poses.append({"seat": (seat or "").strip(), "points": pts})
        images[im.get("name")] = {"boxes": boxes, "poses": poses}
    return images


def iou(a, b) -> float:
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / union if union > 0 else 0.0


def required_iou(box) -> float:
    short = min(box[2] - box[0], box[3] - box[1])
    return 0.85 if short >= 50 else 0.70 if short >= 20 else 0.0


def match_boxes(a: list, b: list, threshold: float = 0.5):
    pairs = sorted(
        ((iou(x["xyxy"], y["xyxy"]), i, j) for i, x in enumerate(a) for j, y in enumerate(b)),
        key=lambda t: (-t[0], t[1], t[2]),
    )
    used_a, used_b, matched = set(), set(), []
    for score, i, j in pairs:
        if score < threshold:
            break
        if i in used_a or j in used_b:
            continue
        used_a.add(i)
        used_b.add(j)
        matched.append((i, j, score))
    return matched, [i for i in range(len(a)) if i not in used_a], [j for j in range(len(b)) if j not in used_b]


def diff_boxes(a: dict, b: dict, images=None) -> list[dict]:
    rows = []
    for name in sorted(images or (a.keys() | b.keys())):
        ba, bb = a.get(name, {}).get("boxes", []), b.get(name, {}).get("boxes", [])
        matched, only_a, only_b = match_boxes(ba, bb)
        for i, j, score in matched:
            x, y = ba[i], bb[j]
            details = []
            if x["label"] != y["label"]:
                details.append(f"lớp {x['label']}→{y['label']}")
            for k in ATTRS:
                if x["attrs"].get(k) != y["attrs"].get(k):
                    details.append(f"{k} {x['attrs'].get(k)}→{y['attrs'].get(k)}")
            if score < required_iou(x["xyxy"]):
                details.append(f"IoU {score:.2f} < {required_iou(x['xyxy']):.2f}")
            if details:
                rows.append(_row(name, "khác", x, "; ".join(details)))
        rows += [_row(name, "chỉ có ở A", ba[i], _fmt(ba[i]["xyxy"])) for i in only_a]
        rows += [_row(name, "chỉ có ở B", bb[j], _fmt(bb[j]["xyxy"])) for j in only_b]
    return rows


def diff_poses(a: dict, b: dict, images=None, max_px: float = 20.0) -> list[dict]:
    rows = []
    for name in sorted(images or (a.keys() | b.keys())):
        pa = {p["seat"]: p for p in a.get(name, {}).get("poses", [])}
        pb = {p["seat"]: p for p in b.get(name, {}).get("poses", [])}
        for side, src in (("A", a), ("B", b)):
            seats = [p["seat"] for p in src.get(name, {}).get("poses", [])]
            for seat in sorted({s for s in seats if seats.count(s) > 1}):
                rows.append({"image": name, "kind": f"nhiều skeleton cùng seat ở {side}", "label": "person",
                             "seat": seat, "detail": f"{seats.count(seat)} skeleton"})
        for seat in sorted(pa.keys() | pb.keys()):
            if seat not in pb or seat not in pa:
                side = "A" if seat in pa else "B"
                rows.append({"image": name, "kind": f"skeleton chỉ có ở {side}", "label": "person", "seat": seat, "detail": ""})
                continue
            details = []
            for kid in range(1, 18):
                sa, sb = pa[seat]["points"].get(kid), pb[seat]["points"].get(kid)
                if sa is None or sb is None:
                    details.append(f"ID{kid} thiếu ở {'A' if sa is None else 'B'}")
                elif sa[0] != sb[0]:
                    details.append(f"ID{kid} {sa[0]}→{sb[0]}")
                elif sa[0] != "outside" and math.dist(sa[1:], sb[1:]) > max_px:
                    details.append(f"ID{kid} lệch {math.dist(sa[1:], sb[1:]):.0f}px")
            if details:
                rows.append({"image": name, "kind": "pose khác", "label": "person", "seat": seat, "detail": "; ".join(details)})
    return rows


def _row(name, kind, box, detail):
    return {"image": name, "kind": kind, "label": box["label"], "seat": box["attrs"].get("seat", ""), "detail": detail}


def _fmt(xyxy):
    return "[" + ",".join(f"{v:.0f}" for v in xyxy) + "]"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--a", required=True, type=Path, help="XML lượt 1")
    ap.add_argument("--b", required=True, type=Path, help="XML lượt 2")
    ap.add_argument("--pose", action="store_true", help="so skeleton thay vì box")
    ap.add_argument("--images", nargs="*", help="chỉ xét các file_name này")
    ap.add_argument("--out", type=Path, help="ghi CSV UTF-8; bỏ trống thì in ra màn hình")
    args = ap.parse_args(argv)
    a, b = load(args.a), load(args.b)
    rows = (diff_poses if args.pose else diff_boxes)(a, b, args.images)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        stream = args.out.open("w", encoding="utf-8", newline="")
    else:
        stream = sys.stdout
    writer = csv.DictWriter(stream, fieldnames=COLUMNS)
    writer.writeheader()
    writer.writerows(rows)
    if args.out:
        stream.close()
        print(f"{len(rows)} bất đồng -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
