# CP1 — Nhóm BTSD · class-a (ảnh d22_wa01–wa20)

## A. Checklist CVAT (D tự thao tác)

### Task 1 — `class-a-BTSD-OMS`
- [ ] Trước khi tạo: **Labels → Raw**, dán toàn bộ `config/cvat_oms_labels.json` → **Done**
- [ ] Chọn 20 JPEG `d22_wa01.jpg` … `d22_wa20.jpg` từ `data/images/` (giữ nguyên tên, KHÔNG resize)
- [ ] **Advanced configuration**: Segment size = **5**, Overlap size = **0** (thứ tự sắp theo tên)
- [ ] Sau khi tạo: có đúng **4 job**, kiểm thứ tự ảnh trong từng job
  | Job | Ảnh | Giao cho |
  |---|---|---|
  | 1 | wa01–wa05 | A |
  | 2 | wa06–wa10 | B |
  | 3 | wa11–wa15 | C |
  | 4 | wa16–wa20 | C |
- [ ] **Actions → Upload annotations** → định dạng **CVAT 1.1** → `data/prelabels/work_noisy.xml`
- [ ] Mở **wa11**: phải thấy 1 box person, thuộc tính seat=S1 (cố ý sai) → xác nhận prelabel đã lên. Không sửa gì lúc kiểm.

### Task 2 — `class-a-BTSD-Pose`
- [ ] **Labels → Raw**, dán `config/cvat_pose_labels.json` → **Done**
- [ ] Chọn đúng 8 ảnh, theo thứ tự: wa01, wa03, wa04, wa05, wa08, wa09, wa13, wa20
- [ ] Segment size = **4**, Overlap = **0** → **2 job**
  | Job | Ảnh | Giao cho |
  |---|---|---|
  | 1 | wa01, wa03, wa04, wa05 | A |
  | 2 | wa08, wa09, wa13, wa20 | B |
- [ ] Không upload gì, task bắt đầu với ảnh trống

### Task 3 — `class-a-BTSD-OMS-2` (bản gán độc lập lần 2)
- [ ] Labels: dán `cvat_oms_labels.json`
- [ ] 5 ảnh: wa08, wa11, wa13, wa15, wa17. **KHÔNG upload prelabel** (ảnh trống)
- [ ] Segment size = 5 nếu một người làm, hoặc chia job theo người. Giao: **C → wa08**, **B → wa11, wa13**, **A → wa15, wa17**
  (gợi ý: Segment size 1 → 5 job, giao từng job theo bảng)

### Task 4 — `class-a-BTSD-Pose-2`
- [ ] Labels: dán `cvat_pose_labels.json`
- [ ] 3 ảnh: wa08, wa13, wa20 → một job, giao **C**

### Quy tắc độc lập
- Người gán lần 2 KHÔNG mở task 1/2 hoặc XML của người gán lần 1 trước khi cả hai đã export.
- Bản lần 2 export ra rồi đưa D, D lưu vào `work/independent/oms2.xml` và `work/independent/pose2.xml` (KHÔNG để trong `exports/`).

### Thử quyền (trước khi chia việc)
- [ ] Đăng nhập bằng tài khoản A, B, C: mở job được giao trên trang **Jobs**, vẽ thử 1 box rồi xóa (không Save)
- [ ] Bằng tài khoản D: ở cấp task, **Actions → Export task dataset → CVAT for images 1.1**, tắt **Save images**, tải được ZIP

### Export (dùng lại ở CP2/CP3)
- Cấp task → Export → CVAT for images 1.1 → tắt Save images → lấy `annotations.xml` trong ZIP
- Đổi tên thành `oms.xml` / `pose.xml` trong `exports/before/` (lần 1) hoặc `exports/after/` (sau review)

---

## B. Seat map 1 trang — camera Zoe hàng sau (gửi cả nhóm)

```
            ┌───────────── ẢNH (nhìn về băng ghế sau) ─────────────┐
            │      S3        │        S4         │       S5         │
            │  bên TRÁI ảnh  │   GIỮA băng sau   │  bên PHẢI ảnh    │
            └──────────────────────────────────────────────────────┘
   S1 (lái), S2 (phụ) = not_present → gán là lỗi E_SEAT_LAYOUT
```

- **Seat = chỗ HÔNG đặt lên bệ ghế**, không theo đầu/tay/chân. Người nghiêng thì vẫn theo hông.
- Chỉ dùng **S3 / S4 / S5**. S4 hợp lệ khi hông nằm giữa (trong bộ ảnh thường trống).
- **Không suy ghế từ tọa độ x.** Nhìn ảnh, xác định hông nằm trên chỗ ngồi nào.

### Lớp và thuộc tính
| Lớp | Thuộc tính | Ghi nhớ |
|---|---|---|
| `person` | seat, age (adult/child), belt (fastened/not_fastened/unknown), can_review | Mọi người kể cả trẻ |
| `child_seat` | seat | **Ghế trẻ trống vẫn phải gán** |
| `item` | seat S1–S5 / floor / other | Không gán bộ phận cố định của xe; cạnh ngắn < 20 px thì đưa review |

- **Box** ôm phần nhìn thấy, không vẽ phần bị khuất. `occluded` là cờ shape trong CVAT.
- **Age**: `child` khi có căn cứ (người nhỏ trên ghế trẻ / ghế sơ sinh) → **bật can_review**. Không đoán tuổi theo pixel. Búp bê không phải person.
- **Belt**: `fastened` CHỈ khi thấy dây chéo vai–hông. Vùng quan sát được mà không thấy dây → `not_fastened`. Không đủ căn cứ → `unknown`. Không gọi là fastened chỉ vì box bị che.
- **Hai person cùng ghế** = REVIEW, không phải lỗi. Người lớn bế trẻ: 2 box, cùng seat, trẻ = child. Không xóa box.
- `child_seat` + `person` cùng ghế = bình thường.

### Pose 17 (chỉ wa01, 03, 04, 05, 08, 09, 13, 20)
- ID **1–17**, theo **phía ẢNH** (không theo trái/phải giải phẫu, không theo COCO 0-based)
- 1 mũi · chẵn 2–16 = **phải ảnh** · lẻ 3–17 = **trái ảnh**
  (2/3 mắt, 4/5 tai, 6/7 vai, 8/9 khuỷu, 10/11 cổ tay, 12/13 hông, 14/15 gối, 16/17 cổ chân)
- Trạng thái: `visible` (±5 px) · `occluded` khi còn căn cứ (±20 px) · `outside` khi ra ngoài ảnh hoặc không suy được (KHÔNG đặt (0,0) rồi để visible)
- **Scope**: ≥ 6/17 điểm visible **và** ít nhất 1 mốc đầu (ID 1–5) visible/occluded.
  Có mốc đầu nhưng < 6 visible → UNCERTAIN_SCOPE: người phụ trách quyết, ghi lý do, không xóa box OMS.
- Mỗi skeleton có thuộc tính **seat trùng box person** của người đó. Áp dụng cho cả người lớn lẫn trẻ.

### Prelabel w11–w20 sai kiểu gì (baseline checker)
| Mã | Ảnh | Nội dung |
|---|---|---|
| E_SEAT_LAYOUT | wa11 | person gán S1 |
| E_SCHEMA | wa12, wa19 | person thiếu belt |
| R_DUP_SEAT | wa14 | 2 box person ở S3, gần trùng nhau |

Checker **không** bắt: thiếu người, thiếu child_seat, sai age, belt sai theo ảnh, box lệch. C phải nhìn từng ảnh.
Điểm đáng ngờ cần nhìn ảnh (gợi ý, chưa kết luận):
- wa12 (S5), wa16 (S3), wa19 (S3): person nhỏ, đang gán `adult` + `belt=fastened` → kiểm tuổi, ghế trẻ, dây
- wa14: hai box S3 gần như trùng → một người bị vẽ 2 lần hay thật sự có 2 người?
- wa16, wa18: có child_seat S5 nhưng chưa có person ở S5 → ghế trống hay thiếu người?
- wa13, wa17, wa18, wa20: chỉ có child_seat → kiểm có người/trẻ ngồi trong không
- Mọi box prelabel đều `can_review=false` → box nào xác nhận là trẻ thì phải bật

---

## C. Khung ghi chú calibration (cả nhóm, ~25 phút, không nộp)

| Ảnh | Lớp thấy được (đếm) | Seat từng đối tượng (theo hông) | Age + căn cứ | Belt + căn cứ | Ghế trẻ trống? | Item (không phải bộ phận xe) | Ca cần review / bất đồng | Quy ước rút ra |
|---|---|---|---|---|---|---|---|---|
| d22_c01 | | | | | | | | |
| d22_c02 | | | | | | | | |
| d22_c03 | | | | | | | | |
| d22_c04 | | | | | | | | |

Người ghi: A · Ngày: ____ · Chốt quy ước chung: ________________
