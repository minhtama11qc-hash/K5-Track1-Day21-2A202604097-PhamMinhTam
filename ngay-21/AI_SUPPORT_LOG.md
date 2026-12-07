# Nhật ký hỗ trợ AI

Ghi rõ việc AI làm, bạn làm và bạn đã kiểm lại thế nào. Xem [hướng dẫn nộp bài](../docs/08-submission.md).

| Việc | AI làm gì? | Bạn làm gì? | Đã kiểm lại và sửa thế nào? |
|---|---|---|---|
| Bước 1 · Định nghĩa task | Claude Code (Chat Trợ lý) viết nháp `1-task.md`: bảng input/output, ràng buộc, 8 ca biên, 5 giả định G1–G5 | Đề xuất thêm 2 tình huống G6 (khách đòi chỗ cửa sổ), G7 (khách nhờ chọn chuyến kịp 3 tiếng); chốt từng giả định | Tự giải lại 8 ca biên, giữ cả 8. Giữ G1, G2, G5; xóa G3 cho gọn; sửa G4: không suy số vé khi số người mơ hồ (đoán là bịa); G7 chốt `seats` trống theo đúng luật "khách không nói thì để trống" |
| Bước 2 · Dataset | Claude Code sinh 19 ca mới (A07–A25) kèm ground truth, đánh dấu NEEDS_REVIEW cho A15, A18 | Tự giải trước 19 ca rồi so; phát hiện lỗ hổng giờ không kèm sáng/tối → thêm luật G8 và ca A26; chốt A15, A18 thành luật G9, G10 | Khớp 19/19, không sửa ground truth; xem lại lần hai A09, A20, A21, A22 và giữ nguyên; chạy `kiem_dataset.py`: 26 ca, 6 nhóm, hợp lệ |
