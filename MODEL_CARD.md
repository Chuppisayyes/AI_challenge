# Model card — bản làm việc

## Mục đích và trạng thái

Hỗ trợ chấm điểm, phân loại lỗi và sinh phản hồi C++ tiếng Việt trong cuộc thi nội bộ.
Không sử dụng tự động để quyết định điểm chính thức của sinh viên.

Baseline harness đã nộp đủ ba task. Prompting và QLoRA 2-fold đã chạy thật. Adapter toàn bộ dữ liệu đã lưu và suy luận public đủ 328 bài đã hoàn tất;
chưa có bằng chứng fine-tune vượt baseline. Kết quả và artifact được
cập nhật từ log thực tế, không suy từ việc pipeline chạy qua kiểm thử.

## Model và phần cứng

- Base model: `Qwen/Qwen2.5-Coder-7B-Instruct`.
- Revision lượt GPU: `c03e6d358207e414f1eca0bb1891e29f1db0e242`.
- RTX 4090 24 GB, PyTorch `2.8.0+cu128`, Linux, RunPod Secure Cloud EU-RO-1.
- QLoRA NF4, BF16 compute; LoRA rank 16, alpha 32, dropout 0.1, q/k/v/o projections.
- AdamW, learning rate 1e-4, gradient accumulation 4, 2 epochs, seed 42.
- Dependency môi trường trong `requirements-gpu.txt`; môi trường thực tế được lưu
  bằng `pip freeze` trong `work/environment.txt` trên pod và thu về khi hoàn tất.

## Dữ liệu và đánh giá

32 bài mẫu có nhãn từ 2 đề; 328 bài public từ 6 đề. Mã nguồn đã ẩn danh.
Không tạo nhãn thủ công cho public/test. Dữ liệu chỉ dùng trong phạm vi cuộc thi,
không đưa vào Git, Hub hoặc kho công khai. Người dùng đã cho phép xử lý trên pod riêng
và xóa tài nguyên sau khi lấy kết quả.

Fine-tune dùng ba dạng đầu ra: rubric, taxonomy, phản hồi có mức.
Task 1/2 không sử dụng phản hồi giảng viên của bài cần dự đoán hoặc mức phản hồi yêu cầu.
Ví dụ few-shot chỉ từ bộ mẫu có nhãn, loại chính bài đó và code trùng chuẩn hóa.
QLoRA CV dùng 2 fold nhóm code; adapter cuối huấn luyện toàn bộ mẫu sau đánh giá CV.

Baseline 32 mẫu: QWK 0.9818, MAE 0.21875, macro-F1 taxonomy 0.6561.
Các luật được xây trên chính bộ mẫu nên đây là in-sample.
Prompting leave-one-group-out đầu tiên: macro-F1 taxonomy 0.4945;
ghép rubric LLM đạt QWK 0.9450, thấp hơn baseline; chưa được chọn để nộp thay thế.
Task 3 đánh giá offline chỉ là proxy nhãn; không phải điểm feedback chính thức.

Điểm public baseline: Task 1 0.9074, Task 2 0.3409, Task 3 0.4870;
hạng tổng khi đọc 8/15. Không xem đó là kết quả private hoặc bảo đảm tổng quát hóa.

## Giới hạn và rủi ro

- Bộ mẫu nhỏ và lệch nhãn; “edge case” không có mẫu dương, mảng/chuỗi chỉ có một.
- Đề nhiều câu có trọng số/tiên quyết; một số nhãn mẫu không nhất quán với chính sách.
- Các heuristic coi sửa include/void-main là có thể biên dịch; khác trình biên dịch thật.
- Prompt giới hạn độ dài đề và code; bài dài có thể bị mất ngữ cảnh, cần xem xét trước triển khai.
- LLM có thể đoán sai nguyên nhân, bỏ nhãn hoặc sinh JSON không hợp lệ. Parser chặn output
  sai schema; kết quả không hợp lệ quay về baseline thay vì tạo điểm tùy ý.
- Regex kiểm tra lộ code chỉ là heuristic, không chứng minh tuân thủ sư phạm đầy đủ.
- Không dùng dữ liệu định danh; không suy ngược danh tính; không chia sẻ adapter có thể
  ghi nhớ dữ liệu ngoài phạm vi được phép.
- Harness thực thi C++ chỉ được chạy trong container/VM cách ly. GPU dùng tín hiệu lưu sẵn.

## Chi phí và tái lập

Hạn mức được duyệt: 5 USD. GPU catalog 0.89 USD/giờ, container 30 GB,
ổ mạng 30 GB STANDARD 0.09 USD/GB/tháng. Chi phí thực tế chỉ ghi sau khi đọc billing.
Pod đặt tự dừng lúc `2026-12-25T05:00:00Z`; dừng compute không xóa ổ mạng.
Phải thu adapter/log/predictions về máy, xác minh hash rồi xóa pod và ổ riêng.

Lệnh: `bash run_llm.sh` trong môi trường GPU có dữ liệu và tín hiệu.
Chi tiết thí nghiệm, trạng thái, revision, hash và kết quả nằm dưới `work/gpu` (gitignored).
Baseline đã nộp được đóng băng trong `submissions/baseline_20261225`.

## Kết quả QLoRA 2-fold đã quan sát

32/32 dự đoán ngoài fold: taxonomy macro-F1 0.4680; micro-F1 0.5250.
Rubric LLM QWK 0.8172; rubric blend QWK 0.9455. Loss fold 0: 0.8123 → 0.5413;
fold 1: 0.7587 → 0.4771. Hai adapter safetensors đã lưu trên ổ checkpoint.

## Kết thúc phiên RunPod 25/12/2026

Đã thu về và kiểm SHA-256 đủ log, ba adapter và 328 dự đoán public.
Adapter cuối loss 0.6676 → 0.4434. Suy luận chọn lọc 150 bài chưa chắc, còn lại dùng luật.
Pod essl45f0tjph4b đã xóa (GET 404); ổ iotzrl4hw3 đã xóa (list volume rỗng).
Số dư API trước 15 USD, sau 14.6148005806 USD: chênh 0.3851994194 USD đã ghi nhận.
Billing chi tiết lúc đọc chưa có bản ghi nên chênh số dư không phải hóa đơn chốt.
Các artifact lưu tại work/gpu và work/runpod_snapshot; không push dữ liệu lên Git.

QLoRA Task 2 public đã thử: 0.2826, thấp hơn baseline 0.3409. Đã khôi phục baseline
và xác nhận chấm lại 0.3409. Hệ thống được chọn để nộp cuối lượt này vẫn là baseline. (Ghi chú này là trạng thái sáng 25/12; hệ thống hiện tại ở mục cuối.)

## Phản hồi Task 3 bằng Qwen3.6-27B, 25/12/2026

- Model `Qwen/Qwen3.6-27B`, revision `1cda14dd71a3f47115850eb790f416f165da1cb5`, vLLM 0.35.0, seed cố định trong `src/vllm_run.py`.
- Chỉ dùng cho phản hồi Task 3 của đề một câu mức >= 2 (64/328 bài public); nhãn và Task 1/2 vẫn từ luật.
- Các lượt thuê: A100 SXM khoảng 0.74 USD, RTX PRO 6000 ba lượt khoảng 5.7 USD (chênh số dư). B300 một lượt khoảng 4.7 USD, model `deepseek-ai/DeepSeek-V4-Flash-0731` revision `7872f01b1d1fe23eabc4c98b48bffcef5a386062` (MIT), dùng thử cho điểm Task 1 đề một câu và phản hồi Task 3.

## Hệ thống tốt nhất đến 28/12/2026

- Public: Task 1 0.9268, Task 2 0.3478, Task 3 0.5861. Không phải ước lượng cho tập private.
- Task 1: luật; đề một câu có lỗi lấy trung bình luật và điểm của DeepSeek 284B.
- Task 2: nhãn luật, thêm nhãn mà Qwen3.6-27B và DeepSeek 284B đều có ít nhất 60% phiếu ở đề một câu.
- Task 3: nhãn luật; lời phản hồi của Qwen3.6-27B cho 64 bài một câu mức 2 và 3 và 61 bài nhiều câu biên dịch được. Tổng chi phí GPU khoảng 15.9 USD.
- Trên đề nhiều câu, mô hình chấm kém luật rõ rệt (QWK 0.64 so với 0.99 trên EX01) nên không được dùng để chấm điểm.
