# Mã bài làm

Đặt mã công cụ hoặc thí nghiệm bonus trong thư mục này nếu nhóm thực hiện. Ghi lệnh chạy, đầu vào và kết quả có thể tái hiện trong báo cáo.

## Bonus nhóm BTSD: `oms_pair_diff.py`

Công cụ chỉ đọc, dùng để so hai lượt gán CVAT for images 1.1 và xuất bảng bất đồng cho reviewer. Người review mở ảnh và quyết định. Công cụ không sửa nhãn.

### Cách so

**Box OMS**
- Ghép box theo IoU, greedy, ngưỡng ghép 0,5, ghép cả khi khác lớp. Quy tắc này giống `docs/DECISIONS.md`.
- Báo các trường hợp:
  - box chỉ có ở một lượt (thiếu hoặc thừa);
  - khác lớp;
  - khác `seat`, `age`, `belt` hoặc `can_review`;
  - IoU thấp: cạnh ngắn của box từ 20 đến dưới 50 px mà IoU < 0,70, hoặc từ 50 px trở lên mà IoU < 0,85.

**Pose**
- Ghép skeleton theo thuộc tính `seat`.
- Báo các trường hợp:
  - nhiều skeleton cùng seat trong một lượt;
  - skeleton chỉ có ở một lượt;
  - điểm khác trạng thái visible, occluded hoặc outside;
  - điểm cùng trạng thái, không outside, nhưng lệch > 20 px.

### Lệnh

Chạy từ gốc fork, trong `.venv`:

```text
python -m pytest src -q
python src/oms_pair_diff.py --a exports/before/oms.xml --b exports/after/oms.xml --out reports/pair/oms_before_after.csv
python src/oms_pair_diff.py --a exports/before/pose.xml --b exports/after/pose.xml --pose --out reports/pair/pose_before_after.csv
```

Để so bản gán độc lập lần 2, chỉ lấy các ảnh được gán lại:

```text
python src/oms_pair_diff.py --a exports/before/oms.xml --b work/independent/oms2.xml --images d22_wa08.jpg d22_wa11.jpg d22_wa13.jpg d22_wa15.jpg d22_wa17.jpg
python src/oms_pair_diff.py --a exports/before/pose.xml --b work/independent/pose2.xml --pose --images d22_wa08.jpg d22_wa13.jpg d22_wa20.jpg
```

### Test

`test_oms_pair_diff.py` có 9 test cho các tình huống của bài:
- trẻ bị gán adult;
- thiếu hoặc thừa box;
- ghép khác lớp chỉ tính một đơn vị;
- ngưỡng IoU theo cạnh ngắn;
- hai file giống nhau thì không có dòng nào;
- điểm pose đổi trạng thái hoặc lệch quá 20 px;
- skeleton sai ghế;
- hai skeleton cùng ghế;
- chạy CLI trên XML thật.

### Kết quả trên bộ ảnh ca sáng

- **OMS before→after:** 24 bất đồng trên 41 đơn vị.
  - 7 trẻ bị gán adult: wa04, wa08, wa13, wa15, wa17, wa18, wa20.
  - 3 box chỉ có ở bản after: wa05 person S3, wa09 child_seat S3, wa16 item S3.
  - 3 cặp có IoU dưới ngưỡng: wa04, wa05, wa10.
  - Còn lại là đổi `belt` và `can_review`.
- **Pose before→after:** 6 dòng.
  - wa08 có hai skeleton cùng S3.
  - wa09 có skeleton ở S3 thay vì S5.
  - wa03 thêm mốc đầu ID 4.
  - wa05 đổi gối 14 và 15 sang occluded.

Reviewer mở từng ảnh trong bảng để xác nhận trước khi yêu cầu sửa trên CVAT. Chi tiết trong `report/team/group_report.md`.

### Giới hạn

- Công cụ không biết gold. Công cụ chỉ cho biết hai lượt khác nhau ở đâu, không cho biết lượt nào đúng.
- Công cụ không phát hiện lỗi mà hai lượt cùng mắc, ví dụ cả hai cùng bỏ sót một người.
- Ghép skeleton theo `seat` nên khi seat sai, một người sẽ hiện thành hai dòng "chỉ có ở A/B".
- Ngưỡng IoU lấy theo cạnh ngắn của box ở lượt A, không phải box gold.
- Nhóm không lưu bản export của lượt gán độc lập lần 2, nên kết quả ở đây là before→after, không phải hai lượt gán độc lập.
