# Vì sao nhãn lỗi Task 2 lệch với giảng viên

Dữ liệu: 32 bài mẫu có nhãn. Bảng 1 tính trên 21 bài có lỗi, không lỗi biên dịch (11 bài EX01, 10 bài EX02).
Model luôn chấm kiểu bỏ chính bài đang xét. Luật được viết từ chính 32 bài này nên cột luật lạc quan.
Chạy lại: `python src/label_errors.py` và `python src/label_habit.py`.

## 1. Gán thừa và bỏ sót từng nhãn (đúng / thừa / sót)

| Nhãn | Giảng viên | Luật | Qwen3.6-27B | DeepSeek-V4-Flash 284B |
|---|---|---|---|---|
| Logic | 11 | 11 / 5 / 0 | 10 / 6 / 1 | 8 / 7 / 3 |
| Vòng lặp | 5 | 2 / 1 / 3 | 3 / 3 / 2 | 2 / 5 / 3 |
| Hàm | 5 | 5 / 6 / 0 | 1 / 3 / 4 | 3 / 5 / 2 |
| Thuật toán | 4 | 2 / 3 / 2 | 0 / 0 / 4 | 0 / 4 / 4 |
| Nhập/xuất | 2 | 2 / 0 / 0 | 2 / 2 / 0 | 2 / 2 / 0 |
| Hard-code | 2 | 2 / 0 / 0 | 2 / 0 / 0 | 2 / 0 / 0 |
| Mảng/chuỗi | 1 | 1 / 1 / 0 | 0 / 0 / 1 | 1 / 2 / 0 |
| Style | 1 | 0 / 0 / 1 | 0 / 0 / 1 | 0 / 0 / 1 |
| Edge case | 0 | 0 / 1 / 0 | 0 / 0 / 0 | 0 / 1 / 0 |

Nhãn mỗi bài: giảng viên 1.48, luật 2.00, 27B 1.52, 284B 2.10.
Nhầm nhiều nhất: giảng viên gán "thuật toán" hoặc "hàm" còn model gán "logic".

## 2. Thói quen của giảng viên: nhãn đi theo chữ trong lời nhận xét

Trên 28 bài có nhãn. Từ khóa được chọn sau khi đọc dữ liệu nên đây là mô tả, chưa phải kiểm định độc lập.

| Nhãn | Lời nhận xét có từ khóa | Không có từ khóa |
|---|---|---|
| Vòng lặp | 6/6 bài có nhãn | 0/22 |
| Biên dịch | 6/6 | 0/22 |
| Nhập/xuất | 2/2 | 0/26 |
| Style | 2/2 | 0/26 |
| Hard-code | 2/2 | 1/26 |
| Thuật toán | 2/2 | 2/26 |
| Hàm | 5/9 | 0/19 |
| Mảng/chuỗi | 1/2 | 0/26 |
| Logic | 6/10 | 6/18 |

Nhãn phản ánh điều giảng viên chọn nói ra, không phải mọi lỗi có trong code. Model liệt kê đủ lỗi nên bị tính là thừa.

## 3. Nhãn không nhất quán

7 bài EX02 cùng được 7 điểm (S204, S207, S208, S209, S213, S215, S216) có 7 bộ nhãn khác nhau; Jaccard trung bình giữa hai bài bất kỳ là 0.21.
Nhiều bài trong số đó cùng sai ở phần tính lũy thừa. Hệ quả: chỉ nhìn code thì khó đoán trúng bộ nhãn.
Đây là ứng viên cho phần điểm thưởng "chỉ ra vấn đề thật của bộ dữ liệu".

## 4. Kiểm chéo giữa hai đề (macro / micro-F1 trên bài khó)

| Cách gán | EX01 | EX02 |
|---|---|---|
| Luật | 0.497 / 0.824 | 0.235 / 0.564 |
| 27B | 0.257 / 0.643 | 0.213 / 0.514 |
| 284B | 0.305 / 0.588 | 0.190 / 0.390 |
| Ghép a (nhãn model) | như luật | 0.233 / 0.529 |
| Ghép b (đồng thuận) | như luật | 0.263 / 0.595 |
| Ghép e (lọc nhãn thừa) | như luật | 0.268 / 0.600 |
| Ghép g (tối đa 2 nhãn) | như luật | 0.270 / 0.611 |

- Cách tốt nhất trên đề này chỉ đứng thứ 4 đến 5 trong 10 cách trên đề kia.
- Ghép g hơn luật 0.031 micro-F1, khoảng bootstrap 80% từ -0.027 đến 0.080, tức chưa phân biệt được với may rủi.
- Bỏ "logic" khi có "thuật toán" hoặc "hàm", hoặc chỉ giữ nhãn hai model cùng gán: đều kém hơn trên EX02.
- Suy nhãn từ lời model viết cho Task 3: Jaccard EX02 0.478, nhãn luật 0.475, không khác biệt.

## Kết luận

Chưa có cách gán nào qua được kiểm chéo rõ ràng hơn các bản đang chờ, nên không thêm bản Task 2 mới.
Không đưa lời nhận xét vào Task 1/2 vì luật cấm; phát hiện ở mục 2 chỉ dùng để phân tích.
