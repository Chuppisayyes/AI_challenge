# Chấm điểm và phản hồi tự động cho bài lập trình C++

## Ý tưởng
1. `src/harness.py`: biên dịch và chạy từng bài với bộ test tự sinh (seed 42). Đề một câu có 26-29 test (20 test với Midterm-2); đề nhiều câu có driver riêng cho P1-P4, mỗi câu chạy độc lập trên dữ liệu chuẩn.
2. `src/predict.py`: đổi tín hiệu chạy thành rubric (Task 1), nhãn lỗi (Task 2), nhãn + phản hồi (Task 3). Luật rút từ 32 mẫu có nhãn, không sửa tay bài nào.
3. `src/llm.py`: hai hướng LLM - few-shot + RAG + self-consistency, và QLoRA. `src/fuse.py` gộp với harness.

## Chạy
    bash run.sh        # CPU, khoảng 9 phút với 2 nhân
    bash run_llm.sh    # GPU >= 24GB, chạy sau run.sh

Mặc định đọc dữ liệu ở `data/public_test_release` và `data/sample_dataset`; có thể truyền hai đường dẫn khác làm tham số.

## Thư mục
| Thư mục | Nội dung | Lên GitHub? |
|---|---|---|
| `src/` | Mã nguồn | Có |
| `data/` | Dữ liệu cuộc thi (tải từ trang cuộc thi, giải nén vào đây) | Không |
| `submissions/` | File dự đoán để nộp | Không |
| `work/`, `out/` | Kết quả trung gian | Không |

Dữ liệu và dự đoán bị chặn bởi `.gitignore` vì mục 9 của đề cấm phát tán dữ liệu và chia sẻ dự đoán giữa các nhóm.

Harness chạy code của sinh viên: chỉ chạy trong container/VM Linux.

## Kết quả trên 32 mẫu có nhãn (chỉ harness + luật)
| Chỉ số | Giá trị |
|---|---|
| Task 1 QWK | 0.9818 |
| Task 1 MAE | 0.219 |
| Task 2 macro-F1 / micro-F1 | 0.656 / 0.710 |
| Task 3 Jaccard nhãn (đo tạm, không phải metric của ban tổ chức) | 0.742 |

**Các số này lạc quan**: luật được viết khi đã xem chính 32 mẫu này. Chỉ điểm leaderboard mới là ước lượng độc lập.

## Trạng thái
- Harness, luật, kiểm tra định dạng: đã chạy trên đủ 360 bài.
- `llm.py`, `fuse.py`: mới chạy thử luồng code bằng model tí hon khởi tạo ngẫu nhiên. Chưa chạy với model thật, chưa thử nhánh 4-bit, chưa có điểm.
- Đã dùng Claude (Claude Opus 5.6) để viết mã và phân tích; cần ghi điều này ở cuối báo cáo theo mục 9 của đề.
- Giữ repo ở chế độ private đến hết cuộc thi.
