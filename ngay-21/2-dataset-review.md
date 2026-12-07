# 2 · Nhật ký soát dataset

Tự giải từng ca trước khi xem ground truth. Ghi rõ ca đã sửa, lý do và kết quả soát chéo theo [Bước 2](../docs/04-dataset.md).

| Mã ca | Ground truth AI đề xuất | Tôi sửa thành | Lý do theo đặc tả |
|---|---|---|---|
| — | — | — | Đã tự giải trước 19 ca mới A07–A25 rồi so với ground truth AI: khớp cả 19, không sửa ca nào. Đã xem lại lần hai các ca có thể tranh luận (A09 `seats` khi hủy vé, A20 `date` khi hỏi lịch, A21 `from`/`to` khi tuyến không có, A22 trích trường khi gửi hàng) và giữ nguyên vì đúng luật "với mọi intent vẫn trích trường khách nói rõ và có giá trị hợp lệ". Các ca mơ hồ được chốt thành luật G8–G10 (bên dưới). |

## Soát chéo 5 ca với bạn cùng bàn

Chưa có kết quả soát chéo với bạn cùng lớp tại thời điểm nộp. Nếu làm bổ sung, ghi ở đây: người soát, 5 mã ca, đáp án hai bên, điểm bất đồng và cách xử lý.

## Quyết định về ca NEEDS_REVIEW và thay đổi đặc tả

- **Thêm luật G8 vào `1-task.md`** (tôi phát hiện khi soát): đặc tả chưa nói cách xử lý giờ không kèm sáng/tối, vd. "chuyến 9h" trên tuyến HN→ĐN (09:00 không có, 21:00 có). Tôi chọn để trống `time` và hỏi lại thay vì tự quy ra 21:00, vì khách có thể thật sự muốn đi buổi sáng mà không biết lịch; nhất quán với A04. Giờ kiểu 24h (13h, 21h) không thuộc luật này. Đã rà lại 25 ca cũ: không ca nào bị ảnh hưởng.
- **Thêm ca A26** (`ambiguous`) để kiểm luật G8.
- **A15 (NEEDS_REVIEW) → giữ, thêm luật G9:** không suy điểm đi từ lịch; `from` trống, `missing = from;date;time;seats`. Lý do: nhất quán với nguyên tắc "khách không nói thì để trống", không đoán thay khách.
- **A18 (NEEDS_REVIEW) → giữ, thêm luật G10:** "tuần sau" tính theo tuần lịch bắt đầu thứ Hai, nên "chủ nhật tuần sau" = 2026-12-20. Lý do: cần một cách tính cố định để hai người chấm ra cùng đáp án.
