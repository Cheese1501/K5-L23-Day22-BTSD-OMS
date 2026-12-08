# Báo cáo nhóm Day 22 OMS

Người viết: Hoàng Kim Chi (2A202603172), trưởng nhóm và reviewer nhóm BTSD · L23 · ca sáng. Thành viên và phân công: [TEAM.md](../../TEAM.md).

Báo cáo này do tôi viết với vai trò reviewer: tôi không gán nhãn, chỉ đối chiếu ảnh, chốt bản cuối và đề xuất quyết định bàn giao.

## Seat map và bộ dữ liệu

- **Ca và gói:** nhóm làm ca sáng `class-a`, gói `class-a-student`. Gói có 20 ảnh bài làm `d22_wa01.jpg`–`d22_wa20.jpg`, kích thước 960×640.
  - Tôi cài gói bằng `install-pack`. Lệnh kiểm SHA-256 từng ảnh và sinh [`qc/pack_manifest.jsonl`](../../qc/pack_manifest.jsonl). Nhóm giữ nguyên tệp này.
  - Manifest đúng tiền tố `d22_wa`. Có 8 ảnh `pose_required=true`: w01, w03, w04, w05, w08, w09, w13, w20. Có 10 ảnh có prelabel: w11–w20.
- **Phạm vi việc:**
  - OMS 20 ảnh: w01–w10 gán từ ảnh trống, w11–w20 sửa từ `work_noisy.xml`.
  - Pose 17 trên 8 ảnh nói trên.
  - Gán độc lập lần 2: OMS trên w08, w11, w13, w15, w17. Pose trên w08, w13, w20.
- **Seat map:** dùng [`config/seat_maps/zoe_rear.json`](../../config/seat_maps/zoe_rear.json), camera Renault Zoe nhìn băng ghế sau.
  - S3 là ghế bên trái ảnh, S4 là chỗ giữa, S5 là ghế bên phải ảnh.
  - S1 (ghế lái) và S2 (ghế phụ) là `not_present`: camera không nhìn thấy, gán vào là lỗi.
  - Ghế được xác định theo chỗ hông đặt lên bệ ghế, không suy từ tọa độ x.
  - Bản cuối chỉ dùng S3 và S5, vì không người hay vật nào có hông ở chỗ giữa. Checker báo 0 `E_SEAT_LAYOUT`.
- **Dữ liệu và quyền sử dụng:** ảnh render từ bộ SVIRO (DFKI), giấy phép **CC BY-NC-SA 4.0** ([`data/licenses/SVIRO.md`](../../data/licenses/SVIRO.md), [`docs/DATA_USAGE.md`](../../docs/DATA_USAGE.md)).
  - Người trong ảnh là người tổng hợp, không có búp bê. Theo guideline, người nhỏ ngồi trong ghế trẻ hoặc nôi được gán là trẻ.
  - JPEG của lớp, ZIP, prelabel, thư mục `work/`, `reports/` và gold không đưa lên fork.

Bản after có 41 box và 10 skeleton:

| Lớp | Số box |
|---|---:|
| person adult | 12 |
| person child | 8 |
| child_seat | 15 (7 ghế trống) |
| item | 6 |

## Before/after và ca khó

- [`exports/before/`](../../exports/before/) là export sau lần gán đầu, lấy từ commit `279a55d`.
- [`exports/after/`](../../exports/after/) là export cuối, lấy từ commit `04c82af`.
- Giữa hai bản có hai vòng review (`94942f4`, `d35243c`). Sau mỗi vòng tôi mở lại ảnh và gửi danh sách sửa cho người phụ trách. Mọi sửa nhãn đều làm trên CVAT rồi export lại.

Kết quả checker (`reports/compare/compare.json`):

| Bản | Box | Skeleton | ERROR | REVIEW |
|---|---:|---:|---:|---:|
| before | 38 | 10 | 0 | 19 (`R_PENDING`) |
| after | 41 | 10 | 0 | 8 (`R_PENDING`) |

8 mục `R_PENDING` còn lại đúng là 8 box trẻ. Guideline yêu cầu các box này bật `can_review`, nên tôi giữ nguyên. Bản after không còn `R_CHILD_REVIEW_FLAG`.

**Box OMS** (bảng đầy đủ trong `reports/pair/oms_before_after.csv`, sinh bởi công cụ bonus ở `src/`). Có 24 trên 41 đơn vị thay đổi:

- **Trẻ bị gán adult (7 box), lỗi nặng nhất:** wa04 S3, wa08 S3, wa13 S3, wa15 S5, wa17 S3, wa18 S3, wa20 S5. Cả 7 là người nhỏ ngồi trong ghế trẻ hoặc nôi. Tôi kiểm từng ảnh rồi yêu cầu đổi `age=child` và bật `can_review=true`.
  - Ở wa17, bản trung gian vẫn để adult. Tôi mở ảnh, xác nhận là trẻ ngồi trong ghế trẻ S3, và người phụ trách sửa ở `d35243c`.
- **Thiếu box (3):**
  - wa05 S3: em bé trong nôi. Ảnh rất tối, tôi phải tăng sáng mới thấy.
  - wa09 S3: child_seat trống.
  - **wa16 S3: item.** Prelabel gán vật này thành person adult, lượt sửa đầu xóa luôn box. Khi tăng sáng ảnh, tôi thấy đó là túi xách có quai, giống túi ở wa13, nên yêu cầu thêm `item` S3.
- **Box lệch (IoU với bản sau dưới ngưỡng 0,85):** person wa04 S3 (0,58, box quá chật so với thân trẻ), child_seat wa05 S3 (0,63), item wa10 S3 (0,69). Item wa10 S5 cũng được thu sát balo ở `04c82af`.
- **Belt:** bản before để `unknown` cho mọi người. Khi đối chiếu ảnh, tôi không thấy dây chéo vai–hông trên ai: dây đỏ treo thẳng ở cột và khóa cài trống trên đệm.
  - Vì vậy bản after đổi các người còn lại sang `not_fastened`.
  - Giữ `unknown` ở wa05 S3 (ảnh tối) và wa09 S5 (người nghiêng ra mép ảnh, tối).
  - wa08 S5 trong bản trung gian bị đặt `fastened` mà không có dây nhìn thấy. Tôi yêu cầu sửa về `not_fastened`.
- **can_review:** bản before bật cho mọi person, kể cả 12 người lớn. Bản after chỉ bật cho 8 trẻ.

**Pose** (`reports/pair/pose_before_after.csv`):

- wa08: bản before có **hai skeleton cùng `seat=S3`**. Skeleton của người lớn bên phải ảnh đã đổi sang S5.
- wa09: skeleton để `seat=S3` trong khi người ngồi ở S5 (các điểm nằm trong box person S5). Đã đổi sang S5. Nếu không sửa, `verify-submission` sẽ báo skeleton không có box cùng ghế.
- wa03 S3: người cúi người quay mặt đi nên cả 5 mốc đầu bị để `outside`, trong khi đầu vẫn nằm trong khung. Tai ID 4 đã được đặt tại (99,375). Skeleton giờ đạt scope.
- wa05 S3: gối ID 14 và 15 đổi từ visible sang occluded vì bị thành nôi che.

Trạng thái điểm của 10 skeleton trong bản cuối (ID theo phía ảnh, 1–17). Tất cả đủ 17 ID và có `seat` trùng box person:

| Ảnh | Seat | Visible | Occluded (ID) | Outside (ID) | Scope |
|---|---|---:|---|---|---|
| d22_wa01.jpg | S3 | 13 | 0 | 4 (4, 5, 16, 17) | đạt |
| d22_wa03.jpg | S5 | 14 | 0 | 3 (4, 16, 17) | đạt |
| d22_wa03.jpg | S3 | 7 | 3 (7, 13, 15) | 7 (1, 2, 3, 5, 9, 16, 17) | đạt, có tai ID 4 |
| d22_wa04.jpg | S3 (child) | 15 | 0 | 2 (4, 5) | đạt |
| d22_wa05.jpg | S3 (child) | 6 | 2 (14, 15) | 9 (1–5, 8–11) | **không đạt** |
| d22_wa08.jpg | S3 (child) | 14 | 0 | 3 (3, 4, 5) | đạt |
| d22_wa08.jpg | S5 | 14 | 0 | 3 (4, 16, 17) | đạt |
| d22_wa09.jpg | S5 | 8 | 2 (6, 12) | 7 (1–4, 10, 16, 17) | đạt, có tai ID 5 |
| d22_wa13.jpg | S3 (child) | 16 | 0 | 1 (5) | đạt |
| d22_wa20.jpg | S5 (child) | 16 | 0 | 1 (4) | đạt |

- Điểm outside gồm hai loại: cổ chân ra ngoài mép dưới ảnh (wa01, wa03, wa08 S5, wa09), và tai bị tóc hoặc đầu che, không suy được vị trí.
- Mọi điểm outside đều có `outside=1`. Checker bỏ qua tọa độ của điểm outside, kể cả khi CVAT để (0,0). Không điểm nào đặt (0,0) mà lại để visible.
- **Ca chưa đủ căn cứ, wa05 S3:** em bé nằm trong nôi, ảnh rất tối. Thấy được vai, hông và cổ chân (6 điểm visible), nhưng không thấy và không suy được đầu, nên 5 mốc đầu để outside. Theo guideline, skeleton không đạt scope. Nhóm giữ skeleton và box OMS, ghi lý do tại đây và trong review log (`confirmed`).

**Gán độc lập lần 2:** theo phân công, Quyền gán lại OMS w15, w17; Mạnh gán w11, w13; Bách gán OMS w08 và pose w08, w13, w20. Bản export của lượt này không được lưu vào repo, nên tôi **không có số liệu bất đồng định lượng** giữa hai lượt gán độc lập.

Thay vào đó, tôi kiểm lại 5 ảnh OMS và 3 ảnh pose này trên ảnh gốc, đối chiếu với bản before:

- wa08: hai skeleton cùng S3, trẻ S3 bị gán adult, belt S5 sai.
- wa13: trẻ S3 bị gán adult.
- wa15: trẻ S5 bị gán adult.
- wa17: trẻ S3 bị gán adult.
- wa11: prelabel để ghế S1. Bản cuối có person S3 và person S5.

Cả 5 ảnh đều đã sửa trong bản after. Đây là hạn chế của hồ sơ, tôi nêu lại ở phần quyết định. Công cụ `src/oms_pair_diff.py` có tham số `--images` để chạy đúng phép so này khi có file export của lượt 2.

## QC và quyết định bàn giao

- **Phiếu QC** ([`qc/qc_form.csv`](../../qc/qc_form.csv)): mục 1–6 và mục 8 là `yes`. Mục 7 là `no`.
  - Bằng chứng mục 5 (belt) lấy từ việc tôi nhìn từng ảnh: dây treo thẳng ở cột trong wa01, wa07, wa10, wa20; khóa cài trống trên đệm trong wa02, wa14, wa19.
- **Review log** ([`qc/review_log.csv`](../../qc/review_log.csv)): 21 mục, gồm 19 `fixed`, 1 `confirmed` (pose wa05 không đạt scope) và 1 `open`.
  - Mục `open`: box em bé ở wa05 S3 và wa18 S3 bị thành nôi và chăn che một phần nhưng đang để `occluded=0`. Cờ này không nằm trong thuộc tính được chấm.

**Quyết định của tôi:**

| Bản | Quyết định | Căn cứ |
|---|---|---|
| before | **Rework** | Có 7 trẻ bị gán thành adult (≥ 3 đơn vị cùng kiểu lỗi), 1 trẻ bị sót (wa05). Tỷ lệ đơn vị lỗi ≈ 24/41, hay 12/41 ≈ 29% nếu bỏ belt và can_review. Nhóm đã làm lại thành bản after. |
| after | **Release** (ước lượng) | 0 ERROR. Tôi đối chiếu cả 20 ảnh và không còn đơn vị box sai nào mà tôi tìm được: mọi trẻ có box `child`, mọi ghế trẻ trống có box, mọi item có box sát vật. Seat, age và can_review khớp ảnh trên 41/41 box (≥ 98%). |

- Nhóm không có gold, nên tỷ lệ lỗi là **ước lượng** từ hai nguồn: các đơn vị thay đổi giữa before và after, và các lỗi tôi tìm được khi đối chiếu ảnh. Không có số bất đồng giữa hai lượt gán độc lập.
- Nếu Coach đối chiếu với gold mà tỷ lệ lỗi box vượt 5%, hoặc có thuộc tính dưới 98%, nhóm sẽ chuyển sang **Hold** và sửa theo danh sách lỗi.

## Phân công và lệnh chạy lại

Chi tiết xem [TEAM.md](../../TEAM.md):

- **Hoàng Kim Chi (D):** trưởng nhóm và reviewer, không gán nhãn. Phụ trách setup, task CVAT, đối chiếu ảnh, QC, review log, quyết định, báo cáo, công cụ bonus.
- **Hoàng Quảng Quyền (A):** OMS w01–w05; pose w01, w03, w04, w05; gán lần 2 OMS w15, w17; ghi chú calibration; export CVAT và đẩy XML.
- **Nguyễn Đăng Mạnh (B):** OMS w06–w10; pose w08, w09, w13, w20; gán lần 2 OMS w11, w13.
- **Phạm Gia Bách (C):** sửa prelabel OMS w11–w20; gán lần 2 OMS w08 và pose w08, w13, w20.

Chạy từ gốc fork, trong `.venv`. Trên Windows nếu bị chặn `Activate.ps1` thì thay `python` bằng `.\.venv\Scripts\python.exe`. Tôi chạy pytest với `--basetemp` vì máy lab chặn ghi vào thư mục tạm mặc định.

```text
python -m pip install -r requirements.txt
python -m pytest -q
python -m oms_lab preflight --config config/lab.yaml
python -m oms_lab install-pack --pack "../class-a-student"
python -m oms_lab normalize --input data/prelabels/work_noisy.xml --manifest work/images.jsonl --out work/noisy
python -m oms_lab check --input work/noisy --out reports/noisy --config config/lab.yaml
python -m oms_lab normalize --input exports/before --manifest work/images.jsonl --out work/before
python -m oms_lab check --input work/before --out reports/before --config config/lab.yaml
python -m oms_lab normalize --input exports/after --manifest work/images.jsonl --out work/after
python -m oms_lab check --input work/after --out reports/after --config config/lab.yaml
python -m oms_lab compare --before reports/before --after reports/after --out reports/compare
python -m oms_lab strip-metadata
python -m oms_lab verify-submission
```

Bản before lấy từ commit `279a55d`. Trên PowerShell nên ghi ra UTF-8:

```text
git show 279a55d:exports/after/oms.xml | Out-File -Encoding utf8 exports/before/oms.xml
git show 279a55d:exports/after/pose.xml | Out-File -Encoding utf8 exports/before/pose.xml
```

Công cụ bonus ([`src/README.md`](../../src/README.md)):

```text
python -m pytest src -q
python src/oms_pair_diff.py --a exports/before/oms.xml --b exports/after/oms.xml --out reports/pair/oms_before_after.csv
python src/oms_pair_diff.py --a exports/before/pose.xml --b exports/after/pose.xml --pose --out reports/pair/pose_before_after.csv
```

Baseline trên prelabel có 3 ERROR và 1 REVIEW:
- 3 ERROR: wa11 gán ghế S1; wa12 và wa19 thiếu `belt`.
- 1 REVIEW: wa14 có hai box person trùng ở S3.

Checker không phát hiện được các lỗi chỉ nhìn ảnh mới thấy: trẻ bị gán adult, túi wa16 bị gán thành person. Tôi tìm ra các lỗi này khi đối chiếu ảnh.
