# Chấm điểm và phản hồi tự động cho bài lập trình C++

Repo chính: `C:\VANNH_WorkSpace\AI_challenge`. Phân tích thể lệ, quota, các lỗi
pipeline và điểm đã nộp: [COMPETITION_REVIEW.md](COMPETITION_REVIEW.md).

Baseline nộp ngày 25/12/2026: Task 1 **0.9074**, Task 2 **0.3409**, Task 3 **0.4870**. Bản tốt nhất đến 30/12: **0.9268**, **0.3478**, **0.5861**;
hạng tổng **8/15** tại thời điểm đọc. Điểm 32 mẫu bên dưới là in-sample.

Chạy thử bằng tín hiệu có sẵn trên Windows (không thực thi C++ sinh viên):

```powershell
python -X utf8 src/predict.py data/public_test_release work/signals_test.json out/public
python -X utf8 src/validate.py data/public_test_release out/public
python -X utf8 -m unittest discover -s tests -v
```

Chạy thí nghiệm GPU trên Linux/PyTorch container có CUDA, dữ liệu và tín hiệu:

```bash
python -m pip install -r requirements-gpu.txt
python -u src/gpu_run.py --hours 2.5
```

Script cố định revision model cho toàn lượt chạy, so sánh prompting và QLoRA
2-fold theo nhóm code, lưu log/checkpoint dưới `work/gpu`, tạo ứng viên tại `out/gpu`.
Chưa được coi là chạy thành công cho đến khi có adapter và dự đoán thật.
Script không tự thuê GPU hoặc tự nộp leaderboard; phải đặt giới hạn chi phí phía RunPod.

## Ý tưởng
1. `src/harness.py`: biên dịch và chạy từng bài với bộ test tự sinh (seed 42). Đề một câu có 26-29 test (20 test với Midterm-2); đề nhiều câu có driver riêng cho P1-P4, mỗi câu chạy độc lập trên dữ liệu chuẩn.
2. `src/predict.py`: đổi tín hiệu chạy thành rubric (Task 1), nhãn lỗi (Task 2), nhãn + phản hồi (Task 3). Luật rút từ 32 mẫu có nhãn, không sửa tay bài nào.
3. `src/llm.py`: hai hướng LLM - few-shot + RAG + self-consistency, và QLoRA. `src/fuse.py` gộp với harness.

## Tái lập bản tốt nhất bằng một lệnh

    bash run_best.sh                      # tập public, kết quả ở out/best_public
    bash run_private.sh data/private private && bash run_best.sh data/private private work/v2/private_signals.json

Bước nào đã có file đầu ra trong `work/` thì bỏ qua. Cần Docker cho harness, GPU từ 80 GB cho model 27B và 288 GB cho model 284B
(vllm 0.35.0). Chạy ở nhiều máy thì chép `work/` sang rồi gọi lại đúng lệnh. Thiếu GPU thì phần đó giữ nguyên luật và có cảnh báo;
`STRICT=1` để dừng thay vì cảnh báo. Sinh lại bằng GPU không bảo đảm trùng từng ký tự với file đã nộp.

## Chạy từng phần
    bash run.sh        # CPU, khoảng 9 phút với 2 nhân
    bash run_llm.sh    # GPU >= 24GB, chạy sau run.sh

Mặc định đọc dữ liệu ở `data/public_test_release` và `data/sample_dataset`; có thể truyền hai đường dẫn khác làm tham số.

## Thư mục
| Thư mục | Nội dung | Lên GitHub? |
|---|---|---|
| `src/` | Mã nguồn | Có |
| `data/` | Dữ liệu cuộc thi (tải từ trang cuộc thi, giải nén vào đây) | Không |
| `submissions/` | File dự đoán đã nộp và đã thử; bản tốt nhất ở `submissions/best/` | Có |
| `ket_qua/` | Tín hiệu harness và đầu ra mô hình (đã bỏ phần chữ thô) đủ để dựng lại bản tốt nhất | Có |
| `bao_cao/` | Báo cáo cá nhân bản nộp (Word, PDF) | Có |
| `slide/` | Nội dung slide, bản cá nhân 30/12 | Có |
| `work/`, `out/` | Kết quả trung gian | Không |

Repo phải để riêng tư: mục 9 của đề cấm phát tán dữ liệu và chia sẻ dự đoán giữa các nhóm, còn báo cáo và lời phản hồi có trích vài đoạn code sinh viên.
Dữ liệu gốc bị chặn bởi `.gitignore`.

Dựng lại bản tốt nhất từ `ket_qua/`, không cần GPU hay Docker (cần `data/public_test_release`):

    M=ket_qua/dau_ra_mo_hinh
    python -X utf8 src/build_best.py data/public_test_release ket_qua/tin_hieu/signals_test.json out/best_public --grades $M/t1_motcau.json --votes $M/t2_27b.json $M/t2_motcau.json --feedback $M/fb_27b.json --feedback2 $M/fb2_27b.json --feedback3 $M/nhan.json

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
