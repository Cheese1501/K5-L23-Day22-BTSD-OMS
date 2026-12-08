# Báo cáo cá nhân Day 22 OMS

Hoàng Kim Chi · 2A202603172 · nhóm BTSD · trưởng nhóm và reviewer (D)

## Phần việc phụ trách

Tôi là trưởng nhóm và reviewer, không trực tiếp gán nhãn. Phần việc của tôi:

- **Setup:** tạo `.venv`, chạy pytest và preflight, cài gói `class-a-student` bằng `install-pack`. Tôi kiểm đủ 20 ảnh `d22_wa`, trong đó có 8 ảnh cần pose. Sau đó tôi chạy baseline checker trên prelabel để cả nhóm biết prelabel sai kiểu gì: S1 ở wa11, thiếu belt ở wa12 và wa19, box trùng ở wa14.
- **CVAT:** chuẩn bị checklist tạo task (OMS 4 job, Pose 2 job, task riêng cho lượt gán lần 2), bảng seat map và quy tắc gán gửi cả nhóm.
- **Review:** đối chiếu before/after với ảnh gốc qua hai vòng sửa, chốt `exports/after`, viết phiếu QC, review log, đề xuất quyết định và báo cáo nhóm.
- **Bonus:** viết công cụ `src/oms_pair_diff.py` kèm test.

## Đóng góp và kiểm chéo

- Tôi mở cả 20 ảnh và tăng sáng các ảnh tối (wa05, wa09, wa12, wa16) để kiểm box, ghế theo hông, tuổi, dây an toàn và skeleton của Quyền, Mạnh và Bách.
- Sau mỗi lần export, tôi gửi danh sách sửa theo tên ảnh:
  - 7 trẻ ngồi ghế trẻ bị gán adult;
  - skeleton wa09 để S3 thay vì S5;
  - wa08 có hai skeleton cùng S3;
  - 12 người lớn bật `can_review`;
  - wa08 S5 để `belt=fastened` mà không thấy dây;
  - hai box item wa10 rộng hơn vật;
  - skeleton wa03 S3 thiếu mốc đầu.
- **Ca tôi giải quyết:** ở `d22_wa16`, prelabel gán vật ở S3 thành person adult, lượt sửa đầu xóa luôn box nên S3 trống. Ảnh rất tối. Khi tăng sáng, tôi thấy một vật có quai, thân hình thang, giống túi xách ở wa13, không phải người. Tôi yêu cầu thêm `item` S3, và bản `04c82af` có box [157,312,378,535] khớp với ảnh.
- **Điều tôi rút ra:**
  - Checker chỉ bắt lỗi định dạng và schema. Các lỗi nặng nhất của nhóm (trẻ bị gán adult, vật bị gán thành người) chỉ phát hiện được khi nhìn ảnh.
  - Nhóm nên lưu bản export của lượt gán độc lập ngay khi làm xong. Nhóm tôi không lưu nên không có số bất đồng định lượng giữa hai lượt.

## Bằng chứng

- `qc/qc_form.csv`, `qc/review_log.csv` (21 mục), `report/team/group_report.md`
- `exports/before` (commit 279a55d), `exports/after` (commit 04c82af)
- Checker: before 0 ERROR / 19 REVIEW, after 0 ERROR / 8 REVIEW (8 `R_PENDING` của 8 box trẻ)
- `src/oms_pair_diff.py`, `src/test_oms_pair_diff.py` (9 test đạt)
