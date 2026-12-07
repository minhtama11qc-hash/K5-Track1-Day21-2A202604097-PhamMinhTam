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

⏳ CHỜ Judge v2. Bảng sinh bằng `python scripts/so_sanh.py` (theo tiêu chí, theo nhóm, CF1, quality bar).

## Ca cải thiện và ca thụt lùi

⏳ CHỜ chạy v2.

## Quyết định

⏳ CHỜ chạy v2. Áp đúng luật đã commit ở [3-rubric.md](3-rubric.md) (commit `0d31f50`, trước khi có `v1.csv`).

## Dataset v1.1

⏳ CHỜ BẠN chọn sau khi so v1/v2: ít nhất 2 kiểu lỗi mới gặp khi chạy → ca mới A27, A28… thêm vào cuối `2-dataset.csv`. Các ca này không tính vào bảng so v1/v2.
