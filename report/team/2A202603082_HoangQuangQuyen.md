# Báo cáo cá nhân Day 22 OMS

Hoàng Quảng Quyền · 2A202603082 · nhóm BTSD · người gán A

## Phần việc phụ trách

- Gán OMS từ ảnh trống `d22_wa01`–`d22_wa05`.
- Gán pose 17 trên `d22_wa01`, `d22_wa03`, `d22_wa04`, `d22_wa05`.
- Gán độc lập lần 2: OMS `d22_wa15`, `d22_wa17`.
- Ghi chú calibration c01–c04 cho nhóm.
- Export các task CVAT (CVAT for images 1.1, không kèm ảnh) và đẩy XML lên nhánh `quyen/day22-qc` qua 4 lần: `279a55d` (lần gán đầu), `94942f4` và `d35243c` (sau review), `04c82af` (bản cuối).

## Đóng góp và kiểm chéo

- Phần OMS của tôi gồm người lớn ở wa01, wa02, wa03 (S3 và S5), trẻ ở wa04 và wa05, cùng ghế trẻ ở wa04 và wa05.
- Reviewer chỉ ra các lỗi trong phần của tôi, và tôi đã sửa trên CVAT:
  - trẻ S3 ở wa04 bị gán adult, box quá chật so với thân trẻ;
  - wa05 thiếu box em bé trong nôi S3, box ghế nôi chưa sát;
  - can_review đang bật cho người lớn;
  - belt để mặc định `unknown`.
- **Ca tôi giải quyết, skeleton `d22_wa03` S3:** người này cúi người quay mặt đi nên tôi để cả 5 mốc đầu `outside`. Như vậy skeleton không đạt scope, vì cần ít nhất một mốc đầu. Xem lại ảnh, tôi thấy đầu vẫn nằm trong khung (thấy tóc và má), nên đặt tai ID 4 tại (99,375). Skeleton có 7 điểm visible và đạt scope.
- Ở `d22_wa05`, ảnh quá tối để thấy đầu em bé. Tôi giữ 5 mốc đầu là `outside` theo guideline và ghi lý do không đủ scope. Hai điểm gối (14, 15) bị thành nôi che nên tôi đổi sang `occluded`.
- Kiểm chéo: tôi gán lại OMS wa15 và wa17 trong task riêng, không xem bản của người gán đầu.

## Bằng chứng

- Ảnh: wa01–wa05 (OMS); skeleton wa01 S3, wa03 S3 và S5, wa04 S3, wa05 S3
- Commit: 279a55d, 94942f4, d35243c, 04c82af
- Review log: các dòng của `d22_wa03.jpg`, `d22_wa04.jpg`, `d22_wa05.jpg`; bảng pose trong `report/team/group_report.md`
