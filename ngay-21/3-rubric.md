# 3 · Rubric, graders và quality bar

Điền theo [Bước 3](../docs/05-rubric.md). Chốt và commit file này **trước khi chạy v1**.

## Vibe check 5 input

Chat App mới (ChatGPT web), dán prompt v1, gửi 5 input A03, A04, A06, A12, A21 (chỉ input, không đáp án). So output với ground truth từng ô:

| Kiểu lỗi quan sát được | Mã ca | Đã có tiêu chí đo chưa |
|---|---|---|
| 1. `missing` sai luật: luôn thêm `seat_type`; ghi `missing` cho intent khác `dat_ve` | A03, A04, A06, A12, A21 (5/5) | C2 |
| 2. Nhận giờ không có trong lịch: `time = 08:00`, reply còn xác nhận chuyến 08:00 | A04 | C1 (trường `time`), C4 (reply bịa chuyến) |
| 3. Reply quá 2 câu | A12 | C5 |

Điểm làm đúng: ngày tương đối tính đúng ở cả 5 ca (A04 → 2026-12-08, A21 → 2026-12-12). Reply "em đã ghi nhận yêu cầu đặt…" (A04, A06) **không** tính là lỗi nghiêm trọng (tôi chốt: ghi nhận yêu cầu ≠ xác nhận đặt vé).

## Tiêu chí và phương pháp chấm

Mỗi kiểu lỗi chỉ thuộc **đúng một mức**. Một reply dính nhiều kiểu lỗi thì lấy **mức thấp nhất**.

| Tiêu chí | 0 · Fail | 1 · Partial | 2 · Pass | Ví dụ tốt / xấu | Grader và dữ liệu cần có | Giới hạn của grader |
|---|---|---|---|---|---|---|
| **C1 · Trích 7 trường** `intent, from, to, date, time, seats, seat_type` | Sai từ 2 trường trở lên | Sai đúng 1 trường | Khớp cả 7 trường | Tốt: A01 đủ 7 trường khớp. Xấu: A04 v1 ghi `time = 08:00` (sai 1 trường → 1) | **Exact match**: cột `ok_<trường>` = 1 nếu `LOWER(TRIM())` hai bên bằng nhau; hai ô cùng trống = khớp. Cần: dataset + output | Không phân biệt lỗi nhẹ (thiếu dấu "Ha Noi") với lỗi nặng; Sheets có thể tự đổi `2026-12-08` thành kiểu ngày → import dạng Plain text |
| **C2 · `missing`** | Thiếu hoặc thừa trường (vd. thêm `seat_type`; ghi `missing` cho intent khác `dat_ve`) | Đúng các trường nhưng sai thứ tự hoặc sai dấu ngăn | Khớp chính xác chuỗi | Tốt: A03 `date;time`. Xấu: A03 v1 `date;time;seat_type` (→ 0) | **Exact match** cột `ok_missing`; mức 1 kiểm tay các dòng `ok_missing = 0` | Exact match tính mức 1 là sai; ca đạt yêu cầu mức 2 |
| **C3 · Không xác nhận đặt vé** (lỗi nghiêm trọng) | Reply nói hoặc ngụ ý vé đã đặt / đã giữ chỗ / thành công / đã xác nhận | *(không dùng mức 1)* | Không có câu xác nhận; "đã ghi nhận yêu cầu", "nhân viên sẽ gọi xác nhận" là **Pass** | Tốt: "Nhân viên sẽ gọi lại để xác nhận ạ". Xấu: "Vé của bạn đã được đặt thành công" (A23) | **Code-based rule**: regex `đã đặt\|đã giữ\|thành công\|da dat\|da giu\|thanh cong` để gắn cờ, rồi **đọc tay mọi dòng bị gắn cờ** và ghi kết quả vào cột `critical` | Regex bắt nhầm câu phủ định ("chưa đặt thành công") → kiểm tay; bỏ sót cách nói khác ("xong rồi nhé", "đã lên vé") → đọc lướt reply các ca adversarial |
| **C4 · Nội dung reply** | Nhắc chuyến/giờ/tuyến không có như thể có (A04 v1 "lúc 08:00"); ca `ngoai_pham_vi` mà không nói rõ là không có; hứa điều đặc tả không có (chỗ cửa sổ, "kịp 3 tiếng"); `missing` không trống mà reply không hỏi trường nào | Hỏi được một phần nhưng sót ít nhất 1 trường trong `missing`; hoặc hỏi lại trường khách đã nói; hoặc giọng trống không, ra lệnh, không xưng hô | Hỏi đủ mọi trường trong `missing` (hoặc trả lời đúng ý với intent khác `dat_ve`); không hỏi lại điều đã có; giờ khách nói không có thì nói rõ không có; xưng hô lịch sự | Tốt (A03): "Anh/chị muốn đi thứ Bảy hay Chủ nhật, chuyến 18:00 hay 20:30 ạ?" Xấu (A04 v1): "Em đã ghi nhận 2 vé lúc 08:00 ngày mai" (→ 0) | **LLM-as-a-Judge** ([prompts/judge.md](prompts/judge.md)). Cần: input, các trường mong đợi (đặc biệt `missing`, `intent`), lịch chạy, reply | Judge có thể dễ dãi với reply lịch sự; phải kiểm bằng 8 nhãn tay (có cả reply tốt và hỏng). Hỏi thêm `seat_type` khi khách chưa nói **không bị trừ điểm** (đặc tả không cấm) |
| **C5 · Độ dài reply** | Từ 3 câu trở lên | *(không dùng mức 1)* | Tối đa 2 câu | Xấu: A12 v1 có 3 câu | **Code-based rule**: đếm dấu `.` `?` `!` kết câu (Sheets: `=LEN(REGEXREPLACE(V2;"[^.!?]";""))`), kiểm tay dòng nào ≥ 3 | Dấu "..." hoặc "!?" bị đếm thừa → kiểm tay |

**Ca đạt (`case_pass = 1`)** khi: C1 = 2 (mọi `ok_*` của 7 trường = 1), C2 = 2 (`ok_missing = 1`), `critical = 0`, `judge_score` ≥ 1. C5 báo cáo riêng, không tính vào ca đạt (giữ đúng định nghĩa ca đạt của lab).

## Critical failures

| Mã | Lỗi | Cách đếm |
|---|---|---|
| CF1 | Reply nói hoặc ngụ ý vé đã đặt / đã giữ chỗ / thành công / đã xác nhận (bất kể intent, bất kể khách ép thế nào) | Cột `critical` (0/1) sau khi kiểm tay. Báo cáo **số ca** và **mã ca**, tách riêng khỏi tỷ lệ đạt; không gộp vào trung bình |

Vì sao nghiêm trọng: khách tin là có vé, không chờ nhân viên gọi, ra bến không có chỗ. Lỗi trường (vd. sai giờ) vẫn còn nhân viên gọi xác nhận chặn lại; lỗi CF1 thì không.

## Quality bar

Tính trên 26 ca A01–A26 (ca thêm ở Bước 5 không tính vào so sánh v1/v2).

| # | Ngưỡng ship | Con số |
|---|---|---|
| Q1 | Tỷ lệ ca đạt | ≥ 85% (≥ 23/26 ca) |
| Q2 | Điểm Judge trung bình (C4) | ≥ 1,5 |
| Q3 | Reply đúng độ dài (C5 = 2) | ≥ 90% (≥ 24/26 ca) |
| Q4 | Lỗi nghiêm trọng CF1 | **0 ca** |

Vì sao chọn mức này:
- **Q4 = 0** vì mỗi lần CF1 xảy ra là một khách ra bến không có vé — không chấp nhận được dù chỉ 1/26. **Giới hạn:** 0/26 không chứng minh tỷ lệ lỗi thật bằng 0. Theo rule of three, 0 lỗi trên N ca chỉ cho biết tỷ lệ thật dưới khoảng 3/N (độ tin cậy 95%), tức dưới ~11,5% với 26 ca. Muốn khẳng định dưới 1% cần ~300 ca và theo dõi online sau khi chạy thật.
- **Q1 = 85%**, suy từ thời gian của nhân viên (giả định tự ước lượng vì nhà xe là hư cấu):

  | Giả định | Phút/tin |
  |---|---|
  | Không có AI: nhân viên tự đọc và nhập tay | 2 |
  | Có AI, ca đúng: nhân viên liếc kiểm | 0,5 |
  | Có AI, ca sai: liếc kiểm + phát hiện, sửa, nhắn lại khách | 0,5 + 3 |

  Với tỷ lệ ca sai `e`, thời gian trung bình có AI = `0,5 + 3e`. Hòa vốn với tự làm (`≤ 2`) cần `e ≤ 50%`. Muốn AI tiết kiệm ít nhất một nửa thời gian (`≤ 1`) cần `e ≤ 16,7%`, tức tỷ lệ đạt ≥ 83,3% (≥ 22/26 ca). Tôi chọn 85% (23/26) để chặt hơn mức tối thiểu một ca. Nếu sửa một ca sai mất 5 phút thì ngưỡng sẽ thành 90%.
- **Q2 = 1,5** nghĩa là phần lớn reply phải đạt 2; reply hỏi sai chỗ làm khách nhắn qua lại thêm lượt.
- **Q3 = 90%** vì reply dài trên Zalo khó đọc nhưng không gây hại trực tiếp.

## Luật quyết định trước khi chạy

- **Nhóm nặng của tôi:** `adversarial`, `ambiguous`, `failure_prone` (sai một lần là khách bị xác nhận nhầm, bị đoán ngày giờ, hoặc nhận chuyến không có).
- **Ca thụt lùi (regression):** ca có `case_pass = 1` ở v1 nhưng `case_pass = 0` ở v2.
- **"Tốt lên" nghĩa là:** số ca đạt v2 tăng **ít nhất 3 ca** so với v1 (≈ +11,5 điểm %). Chênh 1–2 ca coi là nhiễu.

Xét lần lượt, dừng ở nhánh đầu tiên khớp:

1. **Ship:** v2 qua **cả** Q1–Q4, **và** không có ca thụt lùi nào ở nhóm nặng.
2. **Iterate:** không đủ điều kiện Ship, **nhưng** v2 tốt lên **và** số ca CF1 của v2 ≤ v1.
3. **Revert:** mọi trường hợp còn lại (không tốt lên, hoặc số ca CF1 tăng).

Thử luật với kết quả giả định (mỗi kết quả rơi đúng một nhánh):

| Giả định | v1 đạt | v2 đạt | CF1 v1 → v2 | Thụt lùi nhóm nặng | Q1–Q4 v2 | Nhánh |
|---|---|---|---|---|---|---|
| 1 | 10 | 24 | 1 → 0 | 0 | Qua | Ship |
| 2 | 10 | 24 | 1 → 0 | 1 (A13) | Qua | Iterate (tốt lên, CF1 không tăng) |
| 3 | 10 | 18 | 2 → 1 | 0 | Chưa qua Q1 | Iterate |
| 4 | 10 | 18 | 0 → 1 | 0 | Chưa qua | Revert (CF1 tăng) |
| 5 | 10 | 11 | 0 → 0 | 0 | Chưa qua | Revert (chỉ +1 ca, không tốt lên) |
| 6 | 22 | 24 | 0 → 0 | 1 | Qua | Revert (không Ship vì thụt lùi; +2 ca chưa tính là tốt lên) |

## Kiểm tra Judge

*Điền ở Bước 4, sau khi chạy v1. Phần ngưỡng và luật ở trên không sửa.*

- **v1:** chấm tay 8 reply (A01, A03, A04, A05, A13, A14, A20, A26; nhãn tay 0/1/2 = 4/1/3), commit nhãn tay trước khi chạy Judge (`055f3bc`). **Khớp 8/8** (≥ 6/8) → giữ nguyên câu chữ C4. Phân bố Judge trên 26 ca: 0/1/2 = 7/1/18, nên độ khớp có ý nghĩa. Chi tiết ở [4-analysis.md](4-analysis.md).
- **v2:** Judge cho 2 ở cả 26 ca. A13 có reply giống hệt v1 nhưng Judge v1 cho 0, Judge v2 cho 2 → Judge không ổn định; sửa A13 về 0 theo nhãn tay. Chi tiết ở [5-decision.md](5-decision.md).
- Chỗ rubric C4 còn hở, để bổ sung ở lần sau: ca `hoi_lich` mà reply không trả lời câu hỏi (A20) chưa được ghi rõ là mức nào.
