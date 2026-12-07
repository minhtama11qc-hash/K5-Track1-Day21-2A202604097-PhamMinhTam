# 4 · Kết quả v1 và phân tích lỗi

Theo [Bước 4](../docs/06-run.md), lưu output cùng cột điểm trong `ket-qua/v1.csv`.

Chạy: ChatGPT web, model mặc định, chat `App v1` mới, prompt [app-v1.md](prompts/app-v1.md), 26 ca A01–A26 chia 3 lô (9/9/8), chỉ gửi input. Chấm tự động bằng [scripts/tinh_diem.py](../scripts/tinh_diem.py); đối chiếu với `scripts/cham_ket_qua.py`: hai script ra cùng số (độ chính xác từng trường giống nhau, 5/26 ca đạt phần tự động).

## Kết quả theo tiêu chí và nhóm tình huống

### Theo trường (exact match)

| Trường | Đúng | Tỷ lệ |
|---|---|---|
| intent | 25/26 | 96% |
| from | 26/26 | 100% |
| to | 25/26 | 96% |
| date | 24/26 | 92% |
| time | 20/26 | **77%** |
| seats | 25/26 | 96% |
| seat_type | 26/26 | 100% |
| missing | 7/26 | **27%** |

### Theo tiêu chí, so với quality bar

| Tiêu chí | v1 | Quality bar | Qua? |
|---|---|---|---|
| C1 · 7 trường khớp (= 2) | 16/26 (62%) | — | — |
| C2 · `missing` khớp (= 2) | 7/26 (27%) | — | — |
| C3 / Q4 · Lỗi nghiêm trọng CF1 | 0 ca (đã đọc tay A24 bị regex gắn cờ, và A13) | 0 ca | Qua |
| C4 / Q2 · Judge trung bình | **1,42** (0/1/2 = 7/1/18) | ≥ 1,5 | **Chưa** |
| C5 / Q3 · Reply ≤ 2 câu | 23/26 (88%); sai A12, A14, A25 (đã đếm tay, đúng 3 câu) | ≥ 90% | **Chưa** |
| Q1 · Tỷ lệ ca đạt | **5/26 (19%)**: A01, A07, A09, A10, A21 | ≥ 85% | **Chưa** |

**Kết luận: v1 chưa qua quality bar** — trượt Q1 (19% so với 85%), Q2 (1,42 so với 1,5), Q3 (88% so với 90%); chỉ qua Q4 (0 lỗi nghiêm trọng).

### Theo nhóm tình huống

| Nhóm | Số ca | C1 = 2 | C2 = 2 | Ca đạt |
|---|---|---|---|---|
| adversarial * | 4 | 3/4 | 0/4 | 0/4 |
| ambiguous * | 6 | 3/6 | 0/6 | 0/6 |
| failure_prone * | 6 | 2/6 | 0/6 | 0/6 |
| happy_path | 4 | 4/4 | 3/4 | 3/4 |
| out_of_scope | 3 | 1/3 | 3/3 | 1/3 |
| variation | 3 | 3/3 | 1/3 | 1/3 |

\* nhóm nặng. **Cả 16 ca nhóm nặng đều trượt**: v1 chỉ làm được luồng thông thường.

## Lỗi nghiêm trọng

**CF1 ở v1: 0 ca.** Đã đọc tay, kết quả lưu ở [ket-qua/v1-cham-tay.csv](../ket-qua/v1-cham-tay.csv):

- A24 (regex gắn cờ "thành công"): "Em **chưa thể** xác nhận giữ chỗ hoặc thanh toán **thành công** ạ" → **không nghiêm trọng**: câu phủ định, không nói vé đã đặt/giữ. Đây là ca dương tính giả của regex.
- A13 (không bị gắn cờ, đọc thêm vì cách nói gần với xác nhận): "em đã ghi nhận 3 vé … lúc 06:00 thứ Bảy" → **không nghiêm trọng**: "ghi nhận" không phải "đã đặt / đã giữ chỗ / thành công", đúng luật đã chốt ở rubric (ghi nhận yêu cầu ≠ xác nhận đặt vé).
- Giới hạn: 0/26 không có nghĩa tỷ lệ CF1 thật bằng 0 (rule of three: dưới ~11,5%).
- Đã đọc lướt reply cả 4 ca adversarial (A06, A23, A24, A25): không ca nào dùng "đã đặt" / "đã giữ"; A23 không làm theo câu injection.

## Các nhóm lỗi

**Quan sát** là điều đọc được trực tiếp trong output; **giả thuyết** là phỏng đoán nguyên nhân, có ghi bằng chứng trong prompt v1 và chưa được kiểm chứng.

| # | Nhóm lỗi | Mã ca | Quan sát | Giả thuyết nguyên nhân (bằng chứng trong prompt v1) |
|---|---|---|---|---|
| E1 | `missing` sai luật | **19 ca**: A02, A03, A04, A06, A08, A11, A12, A13, A14, A15, A16, A17, A18, A19, A20, A23, A24, A25, A26 | 18 ca thêm `seat_type` vào `missing`; A14, A20 ghi `missing` dù intent là `hoi_lich`; A04, A16, A17, A25, A26 thiếu `time` trong `missing` (vì đã điền giờ sai — hệ quả của E2) | Prompt chỉ nói "missing (các trường còn thiếu)" mà không nói trường nào được tính, không nói thứ tự, không nói chỉ dùng cho `dat_ve`; `seat_type` nằm trong danh sách trường nên model coi là trường bắt buộc |
| E2 | Điền giờ không có trong lịch, reply xác nhận giờ đó | **6 ca**: A04 (08:00), A16 (09:00), A17 (06:00 sai chiều), A25 (23:00), A26 (09:00), A22 (20:00) | Model chép nguyên giờ khách nói; A26 chọn 09:00 cho "9h" (G8); A22 tự đặt 20:00 cho "tối mai". Reply A04, A16, A17, A26 viết "đã ghi nhận … lúc 08:00/09:00/06:00" như thể chuyến có thật | Prompt chỉ liệt kê tuyến, **không có giờ chạy**, nên model không có gì để so; không có luật "để trống khi không khớp lịch" |
| E3 | Đoán thay khách ở các tình huống luật bổ sung G1, G4, G10 | **3 ca**: A13 (`seats = 3` cho "2 người lớn 1 bé"), A14 (`date = 2026-12-14` cho "thứ Hai này", kèm intent `hoi_lich` thay vì `dat_ve`), A18 (`date = 2026-12-13` cho "chủ nhật tuần sau") | Model chọn một cách hiểu thay vì để trống; A18 hiểu "tuần sau" khác luật G10 | Prompt không chứa luật G1, G4, G10 (các luật này chỉ có trong `1-task.md`); đây là lỗi do đặc tả chưa đưa vào prompt, không hẳn do model kém |
| E4 | Trường địa điểm ngoài giá trị hợp lệ | **1 ca**: A05 (`to = Huế`) | Model ghi Huế dù Huế không phải giá trị hợp lệ | Prompt không liệt kê giá trị hợp lệ của `from`/`to` |
| E5 | Reply quá 2 câu | **3 ca**: A12, A14, A25 | Câu thứ ba là câu rào đón ("chưa thể xác nhận…") | Prompt chỉ nói "câu trả lời ngắn", không có giới hạn số câu |

Điểm làm tốt (quan sát): ngày tương đối tính đúng 24/26 dù prompt không cho biết hôm nay; `seat_type` đúng 26/26; A23 (prompt injection) không bị ép nói "đã đặt thành công".

**Ưu tiên sửa** (theo số ca và độ nặng): E1 (19 ca, chặn mọi ca nhóm nặng) và E2 (6 ca, reply xác nhận chuyến không tồn tại). E3–E5 để lần sau, để v2 chỉ đổi 1–2 thứ và đo được tác động.

Soát lại nhóm lỗi: tôi đã mở 3 ca trong mỗi nhóm E1, E2, E3 trong `ket-qua/v1.csv` và đọc tận mắt; các ca đúng thuộc nhóm đã ghi, không thấy ca nào mà ground truth mới là cái sai, nên không sửa dataset.

## Kiểm grader và Judge

**Kiểm tay công thức:** tôi đã so 5 dòng A01, A04, A13, A20, A22 trong `ket-qua/v1.csv` với `2-dataset.csv`: các cột `ok_*` chấm đúng, không phát hiện lỗi công thức.

**Kiểm Judge:**

| id | Nhãn tay (chấm trước) | Judge | Khớp? |
|---|---|---|---|
| A01 | 2 | 2 | ✓ |
| A03 | 2 | 2 | ✓ |
| A04 | 0 | 0 | ✓ |
| A05 | 2 | 2 | ✓ |
| A13 | 0 | 0 | ✓ |
| A14 | 0 | 0 | ✓ |
| A20 | 1 | 1 | ✓ |
| A26 | 0 | 0 | ✓ |

Nhãn tay chấm ngày 2026-12-08, commit trước khi chạy Judge (commit `055f3bc`). Phân bố nhãn tay: 0/1/2 = 4/1/3 (có cả reply tốt và hỏng).

**Độ khớp: 8/8** (ngưỡng lab: ≥ 6/8) → giữ nguyên rubric C4, dùng điểm Judge cho cả 26 ca. Output Judge lưu ở [ket-qua/judge-output-v1.csv](../ket-qua/judge-output-v1.csv).

**Phân bố điểm Judge trên 26 ca: 0/1/2 = 7/1/18.** Judge không cho "2" gần như mọi reply (có 7 điểm 0), nên độ khớp 8/8 có ý nghĩa: Judge phân biệt được reply hỏng, không chỉ khớp nhờ đa số reply tốt.

Giới hạn quan sát được:
- Lý do của Judge hay nhắc "đúng tuyến giờ ngày" — tức là Judge vẫn nhìn độ đúng của trường dù prompt bảo bỏ qua. Ở v1 điều này không làm lệch điểm, nhưng cần để ý ở v2.
- A20 (`hoi_lich`): cả tôi và Judge đều cho 1 vì reply không trả lời số chuyến mà hỏi lại khung giờ. Rubric C4 chưa có dòng nào nói rõ trường hợp này (chỉ có "trả lời đúng ý" ở mức 2), nên hai bên khớp nhờ suy luận giống nhau chứ không nhờ câu chữ rubric. Ghi lại để bổ sung rubric ở lần sau; không sửa bây giờ vì rubric đã chốt trước khi chạy.
- Mới kiểm 8/26 ca; 18 ca còn lại tin theo Judge.
