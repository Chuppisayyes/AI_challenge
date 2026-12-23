# Vấn đề của dữ liệu và metric (phục vụ điểm thưởng)

1. **Mức phản hồi làm lộ nhãn.** Ở 17 mẫu EX02, cả 4 bài Level 1 đều được 10 điểm, còn không bài Level 2/3 nào được 10. Trên 204 bài một câu của tập public, 83/115 bài Level 1 (72%) đạt mọi test của nhóm, so với 13/89 bài Level 2/3 (15%). Ai đưa trường này vào Task 1/2 sẽ có lợi thế không đến từ việc đọc code. Nhóm không dùng nó cho Task 1/2. Đề xuất: gán mức ngẫu nhiên, độc lập với điểm.
2. **Điểm không theo chính sách của đề.** Đề ghi P1 sai thì P2-P4 không được chấm, nhưng EX01-S108, S110, S112 bị ghi lỗi P1 mà vẫn được 6, 7, 9 điểm. Quy 15 bài EX01 ra điểm theo trọng số 1/4/2/3 và chính sách đề (dựa trên nhận xét của giảng viên) thì QWK với điểm thật chỉ là 0.589. Đề xuất: chấm lại hoặc công bố quy tắc rubric thật.
3. **Thiếu tín hiệu phụ.** `compile_log` rỗng và `test_report` là null ở cả 360 mẫu, kể cả bài lỗi biên dịch, trong khi README nói EX02 có 8 test công khai.
4. **Trọng số mâu thuẫn.** `exams.json` của bộ mẫu ghi `max_score` 2.5 cho cả 4 câu EX01, còn đề bài và README ghi 1/4/2/3.
5. **Macro-F1 kém ổn định với nhãn hiếm.** Trong 32 mẫu, "Lỗi edge case" xuất hiện 0 lần và "Lỗi mảng/chuỗi" 1 lần; mỗi nhãn vẫn chiếm 10% điểm. Đề xuất: báo cáo kèm micro-F1 và khoảng tin cậy bootstrap.
6. **Nhãn lỗi nhiễu.** S207 và S213 cùng sai hàm tính luỹ thừa nhưng một bài gắn "Lỗi thuật toán", bài kia gắn "Lỗi hàm" + "Lỗi logic".
7. **Bài nộp nhầm.** EX02-S214 bị comment toàn bộ và khi bỏ comment vẫn sai 13/26 test, nhưng được 10 điểm.
8. **Mô tả Task 3 không nhất quán.** Bộ mẫu cho sẵn nhãn lỗi ở input, còn đề và bộ public yêu cầu tự chẩn đoán.
