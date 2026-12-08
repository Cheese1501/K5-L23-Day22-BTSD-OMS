"""Test cho src/oms_pair_diff.py. Chạy: python -m pytest src -q"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import oms_pair_diff as d  # noqa: E402


def _box(label, xyxy, **attrs):
    return {"label": label, "attrs": attrs, "xyxy": xyxy}


def _img(boxes=(), poses=()):
    return {"boxes": list(boxes), "poses": list(poses)}


def test_child_relabelled_adult_is_reported():
    a = {"x.jpg": _img([_box("person", (0, 0, 100, 200), seat="S3", age="adult", belt="unknown", can_review="false")])}
    b = {"x.jpg": _img([_box("person", (0, 0, 100, 200), seat="S3", age="child", belt="unknown", can_review="true")])}
    rows = d.diff_boxes(a, b)
    assert len(rows) == 1 and "age adult→child" in rows[0]["detail"] and "can_review false→true" in rows[0]["detail"]


def test_missing_and_extra_boxes():
    a = {"x.jpg": _img([_box("child_seat", (0, 0, 100, 100), seat="S3")])}
    b = {"x.jpg": _img([_box("item", (500, 300, 700, 500), seat="S5")])}
    kinds = sorted(r["kind"] for r in d.diff_boxes(a, b))
    assert kinds == ["chỉ có ở A", "chỉ có ở B"]


def test_cross_class_match_counts_once():
    a = {"x.jpg": _img([_box("person", (0, 0, 100, 100), seat="S3")])}
    b = {"x.jpg": _img([_box("item", (0, 0, 100, 100), seat="S3")])}
    rows = d.diff_boxes(a, b)
    assert len(rows) == 1 and rows[0]["kind"] == "khác" and "lớp person→item" in rows[0]["detail"]


def test_low_iou_uses_short_side_threshold():
    big = (0, 0, 200, 200)
    assert d.required_iou(big) == 0.85 and d.required_iou((0, 0, 30, 200)) == 0.70 and d.required_iou((0, 0, 10, 10)) == 0
    a = {"x.jpg": _img([_box("item", big, seat="S3")])}
    b = {"x.jpg": _img([_box("item", (0, 0, 200, 160), seat="S3")])}  # IoU 0.80
    assert "IoU 0.80" in d.diff_boxes(a, b)[0]["detail"]


def test_identical_files_have_no_rows():
    a = {"x.jpg": _img([_box("person", (0, 0, 100, 200), seat="S5", age="adult")])}
    assert d.diff_boxes(a, a) == []


def _pose(seat, over=None):
    pts = {k: ("visible", 10.0 * k, 10.0 * k) for k in range(1, 18)}
    pts.update(over or {})
    return {"seat": seat, "points": pts}


def test_pose_state_and_distance():
    a = {"x.jpg": _img(poses=[_pose("S3")])}
    b = {"x.jpg": _img(poses=[_pose("S3", {4: ("outside", 0, 0), 6: ("visible", 85.0, 60.0)})])}
    detail = d.diff_poses(a, b)[0]["detail"]
    assert "ID4 visible→outside" in detail and "ID6 lệch 25px" in detail


def test_pose_seat_mismatch_shows_both_sides():
    a = {"x.jpg": _img(poses=[_pose("S3")])}
    b = {"x.jpg": _img(poses=[_pose("S5")])}
    kinds = sorted(r["kind"] for r in d.diff_poses(a, b))
    assert kinds == ["skeleton chỉ có ở A", "skeleton chỉ có ở B"]


def test_two_skeletons_same_seat_reported():
    a = {"x.jpg": _img(poses=[_pose("S3"), _pose("S3")])}
    b = {"x.jpg": _img(poses=[_pose("S3"), _pose("S5")])}
    kinds = [r["kind"] for r in d.diff_poses(a, b)]
    assert "nhiều skeleton cùng seat ở A" in kinds and "skeleton chỉ có ở B" in kinds


def test_cli_on_real_xml(tmp_path):
    xml = """<?xml version="1.0" encoding="utf-8"?><annotations><version>1.1</version>
<image id="0" name="d22_wa01.jpg" width="960" height="640">
<box label="person" occluded="0" xtl="0" ytl="0" xbr="100" ybr="200"><attribute name="seat">S3</attribute>
<attribute name="age">adult</attribute><attribute name="belt">unknown</attribute><attribute name="can_review">false</attribute></box>
</image></annotations>"""
    p = tmp_path / "a.xml"
    p.write_text(xml, encoding="utf-8")
    out = tmp_path / "o.csv"
    assert d.main(["--a", str(p), "--b", str(p), "--out", str(out)]) == 0
    assert out.read_text(encoding="utf-8").strip() == ",".join(d.COLUMNS)
