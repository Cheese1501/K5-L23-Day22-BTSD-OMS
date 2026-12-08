# Báo cáo cá nhân Day 22 OMS

Nguyễn Đăng Mạnh · 2A202603092 · nhóm BTSD · người gán B

## Phần việc phụ trách

- Gán OMS từ ảnh trống `d22_wa06`–`d22_wa10`.
- Gán pose 17 trên `d22_wa08`, `d22_wa09`, `d22_wa13`, `d22_wa20`.
- Gán độc lập lần 2: OMS `d22_wa11`, `d22_wa13`.

## Đóng góp và kiểm chéo

- Phần OMS của tôi:
  - ghế trẻ trống ở wa06 S3 và wa07 S3;
  - trẻ S3 và người lớn S5 ở wa08;
  - người lớn S5 nghiêng ra mép ảnh ở wa09;
  - hai item ở wa10: thùng carton S3 và balo S5.
- Reviewer chỉ ra các lỗi trong phần của tôi, và tôi đã sửa:
  - trẻ wa08 S3 bị gán adult;
  - wa09 thiếu ghế trẻ trống S3;
  - hai box item wa10 rộng hơn vật, IoU ước tính dưới 0,85, nên tôi thu sát lại;
  - người lớn wa08 S5 bị đặt `belt=fastened` mà ảnh không thấy dây, nên đổi về `not_fastened`.
- **Ca tôi giải quyết, pose `d22_wa08` và `d22_wa09`:**
  - Ở wa08, ban đầu cả hai skeleton đều mang `seat=S3`. Tôi đổi skeleton của người lớn bên phải ảnh sang S5 để khớp box.
  - Ở wa09, skeleton để `seat=S3` nhưng các điểm nằm trong box người ngồi S5, vì hông người này đặt trên ghế phải ảnh. Tôi đổi sang S5.
  - Đầu người ở wa09 bị cắt ở mép phải ảnh. Tôi để tai ID 5 visible, các mốc mặt còn lại outside, và cổ chân ra ngoài mép dưới để outside.
- Kiểm chéo: tôi gán lại OMS wa11 và wa13 trong task riêng, không xem bản của người sửa prelabel.

## Bằng chứng

- Ảnh: wa06–wa10 (OMS); skeleton wa08 S3 và S5, wa09 S5, wa13 S3, wa20 S5
- Review log: các dòng của `d22_wa08.jpg`, `d22_wa09.jpg`, `d22_wa10.jpg`
- `reports/pair/pose_before_after.csv`: hai skeleton cùng S3 ở wa08, đổi seat ở wa09
