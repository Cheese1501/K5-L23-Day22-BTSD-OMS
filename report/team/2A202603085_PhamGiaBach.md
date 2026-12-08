# Báo cáo cá nhân Day 22 OMS

Phạm Gia Bách · 2A202603085 · nhóm BTSD · người gán C

## Phần việc phụ trách

- Sửa prelabel OMS `d22_wa11`–`d22_wa20`. Prelabel lấy từ `work_noisy.xml` và đã được upload vào task CVAT.
- Gán độc lập lần 2: OMS `d22_wa08`; pose `d22_wa08`, `d22_wa13`, `d22_wa20`.

## Đóng góp và kiểm chéo

Các lỗi prelabel tôi đã sửa trên CVAT:

- **wa11:** người bên trái ảnh mang ghế S1, trong khi camera không thấy hàng trước. Tôi đổi sang S3 và thêm người S5 còn thiếu.
- **wa12 và wa19:** box ở S5 (wa12) và S3 (wa19) bị gán person thiếu belt, nhưng thực ra là thùng carton và balo. Tôi đổi thành `item`.
- **wa14:** hai box person gần trùng nhau ở S3. Ảnh chỉ có một người nên tôi xóa box thừa.
- **wa13, wa15, wa17, wa18, wa20:** người nhỏ ngồi trong ghế trẻ hoặc nôi bị gán adult. Tôi đổi `age=child`, bật `can_review=true`, và thêm box person còn thiếu ở những ảnh prelabel chỉ có ghế trẻ.

**Ca tôi giải quyết, `d22_wa16`:** prelabel có một box person adult, `belt=fastened` ở S3. Lần đầu tôi xóa box này vì không thấy người. Reviewer tăng sáng ảnh và chỉ ra đó là túi xách có quai, không phải chỗ trống. Tôi thêm box `item` S3 sát túi. Kết luận rút ra là gặp box prelabel sai lớp thì phải đổi lớp, không xóa hẳn.

Kiểm chéo: tôi gán lại OMS wa08 và pose wa08, wa13, wa20 trong task riêng, không xem bản của người gán đầu.

## Bằng chứng

- Ảnh: wa11–wa20 (OMS); skeleton gán lại wa08, wa13, wa20
- Baseline prelabel: wa11 E_SEAT_LAYOUT, wa12 và wa19 E_SCHEMA thiếu belt, wa14 R_DUP_SEAT
- Review log: các dòng của `d22_wa11.jpg`–`d22_wa20.jpg`; `reports/pair/oms_before_after.csv`
