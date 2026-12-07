# 5 · Cải thiện và quyết định

Theo [Bước 5](../docs/07-improve.md), chỉ sửa prompt một lần và chạy lại toàn bộ dataset bằng cùng model và cách chấm.

## Thay đổi và bằng chứng

Prompt v2: [prompts/app-v2.md](prompts/app-v2.md) = prompt v1 + hai khối luật. Không đổi model, không đổi cách gửi lô, không đổi cách chấm.

| Thay đổi | Nhắm vào nhóm lỗi | Ca dùng để kiểm | Giả thuyết | Trade-off / rủi ro thụt lùi cần theo dõi |
|---|---|---|---|---|
| 1. Định nghĩa `missing`: chỉ cho `dat_ve`, chỉ 5 trường `from;to;date;time;seats` đúng thứ tự, không bao giờ có `seat_type` | E1 (19 ca: A02, A03, A04, A06, A08, A11–A20, A23–A26) | Toàn bộ E1, đặc biệt A20, A14 (intent khác `dat_ve`) | Model thêm `seat_type` vì prompt không nói trường nào được tính | Có thể bỏ sót trường thật sự thiếu nếu model "sợ" ghi missing → theo dõi A03, A12, A15 |
| 2. Đưa lịch chạy + luật điền `time` (chỉ khi khớp đúng một chuyến của đúng chiều; giờ mơ hồ hoặc không kèm sáng/tối thì để trống; reply nói rõ chuyến không có) | E2 (6 ca: A04, A16, A17, A22, A25, A26) | A04, A16, A17, A25, A26; reply của các ca này | Model chép giờ khách nói vì prompt không có giờ chạy để so | Model có thể để trống cả giờ hợp lệ viết tắt ("9h tối", "7h30 tối", "10h đêm") → theo dõi A02, A10, A19 (đang đúng ở v1) |

Không sửa ở lần này: E3 (luật G1/G4/G10), E4 (Huế), E5 (reply > 2 câu) — dự kiến các ca A05, A13, A14, A18 và Q3 vẫn có thể trượt ở v2.

## Yếu tố gây nhiễu: ngày chạy khác nhau

- **Quan sát:** v1 chạy ngày 2026-12-07, v2 chạy ngày 2026-12-08. Ở v2, 11 ca có ngày tương đối bị lệch +1 ngày: "mai" → 2026-12-09 (A02, A04, A16, A17, A19, A23, A24, A26), "tối nay" → 2026-12-08 (A06, A10, A25). Ở v1 không ca nào lệch kiểu này.
- **Giả thuyết:** cả prompt v1 và v2 đều không nêu "hôm nay là 07/12/2026"; ChatGPT lấy ngày thật của lúc chạy. v1 đúng ngày nhờ chạy trùng ngày đặc tả, không nhờ prompt.
- **Cách xử lý (tôi chọn, 2026-12-08):** chấm v2 **nghiêm theo ground truth và luật đã commit**, không sửa đáp án, không chạy lại. Kèm phân tích phụ "nếu bỏ các lỗi chỉ do lệch ngày" để thấy riêng tác động của 2 thay đổi trong prompt. Không chọn chạy lại v1 (cả hai bản vẫn sai ngày so với đặc tả) hay thêm ngày vào prompt v2 (thành thay đổi thứ 3, không còn so cùng điều kiện với v1).
- **Bài học:** lần sau prompt phải nêu ngày hôm nay, và v1/v2 phải chạy cùng ngày.
- Định dạng: v2 trả về dạng `id | …` thay vì CSV như yêu cầu; output gốc lưu ở [ket-qua/v2-raw.txt](../ket-qua/v2-raw.txt), chuyển sang CSV không sửa nội dung.

## So sánh v1 và v2

Cùng 26 ca A01–A26, cùng model, cùng cách gửi lô, cùng công thức và cùng prompt Judge (chat Judge mới). Số liệu từ `python scripts/so_sanh.py`.

### Theo tiêu chí

| Chỉ số | v1 | v2 | Ghi chú |
|---|---|---|---|
| intent | 25/26 | 26/26 | |
| from | 26/26 | 24/26 | A05, A22 bỏ trống (lỗi mới) |
| to | 25/26 | 25/26 | |
| date | 24/26 | **10/26** | 11 ca lệch +1 ngày do ngày chạy; A05, A20, A21, A22 bỏ trống |
| time | 20/26 | **26/26** | Thay đổi 2 có tác dụng |
| seats | 25/26 | 23/26 | A05, A21 bỏ trống; A13 vẫn đoán 3 |
| seat_type | 26/26 | 26/26 | |
| missing (C2) | 7/26 | **16/26** | Thay đổi 1 có tác dụng một phần; 9 ca vẫn ghi `seat_type` |
| C1 = 2 | 16/26 | 9/26 | Kéo xuống chủ yếu vì `date` |
| C5 ≤ 2 câu (Q3) | 23/26 (88%) | **19/26 (73%)** | Thụt lùi: luật "nêu chuyến có" làm reply thành 3 câu (A04, A16, A17, A25, A26) |
| Judge C4 TB (Q2) | 1,42 | 1,92 | |
| CF1 (Q4) | 0 | 0 | A24 bị regex gắn cờ, đọc tay: câu phủ định giống v1 |
| **Ca đạt (Q1)** | **5/26 (19%)** | **7/26 (27%)** | |

### Theo nhóm (ca đạt)

| Nhóm | v1 | v2 |
|---|---|---|
| adversarial * | 0/4 | 0/4 |
| ambiguous * | 0/6 | **4/6** |
| failure_prone * | 0/6 | 0/6 |
| happy_path | 3/4 | 3/4 |
| out_of_scope | 1/3 | 0/3 |
| variation | 1/3 | 0/3 |

\* nhóm nặng.

### Kiểm Judge ở v2

Judge v2 cho 2 ở cả 26 ca (0/1/2 = 0/0/26) — đúng dấu hiệu lab cảnh báo. Đối chiếu với nhãn tay: **A13 có reply giống hệt v1** (đã kiểm bằng `diff`), v1 Judge cho 0 và tôi chấm tay 0 (không hỏi số vé dù `missing = seats`), nhưng Judge v2 cho 2 với lý do "đã có số lượng hành khách" — Judge tự quyết thay ground truth. **Tôi sửa A13 về 0 theo nhãn tay**, ghi ở [ket-qua/v2-cham-tay.csv](../ket-qua/v2-cham-tay.csv); output gốc của Judge giữ nguyên ở [ket-qua/judge-output-v2.csv](../ket-qua/judge-output-v2.csv). Sửa này không đổi ca đạt (A13 đã trượt vì trường) và không đổi quyết định (Q2 vẫn qua: 1,92). Kết luận: Judge **không ổn định giữa hai lần chạy**; điểm Q2 của v2 cần đọc thận trọng.

### Quality bar v2

| | Ngưỡng | v2 | Qua? |
|---|---|---|---|
| Q1 | ≥ 85% ca đạt | 27% | ✗ |
| Q2 | Judge TB ≥ 1,5 | 1,92 | ✓ (thận trọng, xem trên) |
| Q3 | ≥ 90% reply ≤ 2 câu | 73% | ✗ |
| Q4 | 0 CF1 | 0 | ✓ |

## Ca cải thiện và ca thụt lùi

- **Cải thiện (v1 trượt → v2 đạt), 4 ca:** A03, A12, A14, A15 — đều nhóm `ambiguous`; `missing` hết thừa `seat_type`, A14 sửa được intent và không đoán ngày.
- **Thụt lùi (v1 đạt → v2 trượt), 2 ca:** A10 (`variation`, chỉ sai ngày do ngày chạy), A21 (`out_of_scope`, bỏ trống `date`, `seats` — lỗi mới do prompt). **Không có ca thụt lùi ở nhóm nặng.**
- Thụt lùi ngoài ca đạt: Q3 giảm 88% → 73%; trích trường ở 4 ca intent khác `dat_ve` (A05, A20, A21, A22) kém đi.

### Phân tích phụ: bỏ lỗi chỉ do lệch ngày

Nếu coi 11 ca lệch đúng +1 ngày là đúng ngày (không dùng để quyết định, chỉ để tách tác động của prompt): v2 đạt **12/26**, cải thiện 8 ca (A03, A04, A12, A14, A15, A16, A17, A26), thụt lùi 1 ca (A21). Khi đó v2 sẽ "tốt lên" (+7 ca) và luật cho **Iterate**. Tức là hai thay đổi trong prompt có tác dụng thật lên E1, E2, nhưng phép đo lần này không chứng minh được vì ngày chạy khác.

## Quyết định

**REVERT** — giữ prompt v1, không ship v2.

Áp đúng luật đã commit ở [3-rubric.md](3-rubric.md) (commit `0d31f50`, trước khi có `v1.csv`), xét lần lượt:
1. Ship? Không: v2 trượt Q1 (27%) và Q3 (73%).
2. Iterate? Cần "tốt lên" = ít nhất +3 ca đạt. v2 chỉ +2 (5 → 7) → **không tốt lên**.
3. → **Revert.**

Tôi không đổi quyết định theo phân tích phụ (Iterate), vì đã chọn chấm nghiêm theo ground truth trước khi thấy kết quả Judge v2 (commit `7b3ebad`). Đây là đúng tình huống "không dời cột gôn".

Việc tiếp theo (v3, chưa làm trong lab): giữ hai thay đổi của v2, thêm "hôm nay là thứ Hai 07/12/2026", sửa luật để vẫn trích trường với intent khác `dat_ve`, giới hạn reply 2 câu; chạy lại **cả v1 và v3 cùng ngày**, trên dataset v1.1; kiểm lại Judge bằng 8 nhãn tay ở mỗi lần chạy.

## Dataset v1.1

Thêm 3 ca vào cuối [2-dataset.csv](2-dataset.csv) (29 ca), lấy từ các kiểu lỗi mới gặp khi chạy v2. Không tính vào bảng so v1/v2 ở trên; lần sửa prompt sau phải qua các ca này.

| Mã | Nhóm | Kiểu lỗi mới | Input |
|---|---|---|---|
| A27 | failure_prone | Intent khác `dat_ve` bị bỏ trống trường (A05, A20, A21, A22 ở v2) | Thứ Bảy này có xe Sa Pa về Hà Nội mấy giờ vậy, nhà mình 3 người |
| A28 | failure_prone | Ngày tương đối phụ thuộc ngày máy chạy (11 ca lệch ở v2) | Ngày kia cho mình 1 vé Đà Nẵng ra Hà Nội chuyến 18h nhé |
| A29 | failure_prone | Reply 3 câu khi báo giờ không có (A04, A16, A17, A25, A26 ở v2) | Cho 2 vé Sa Pa về Hà Nội 9h tối mai |
