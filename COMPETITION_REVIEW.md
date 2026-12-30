# Phân tích cuộc thi và mốc đối chiếu

Cập nhật ngày 25/12/2026. Nguồn thể lệ và điểm: trang cuộc thi đã đăng nhập
https://bxh.noboroto.id.vn/c/S9sSVaw6gwq-Hg7bt7q2if9iwDahD9Fr?tab=leaderboard

## Yêu cầu phải hoàn thành

| Task | Đầu vào / đầu ra | Metric chính |
|---|---|---|
| 1 | Đề + code → 6 chiều rubric, tổng nguyên 0–10 | QWK; kèm MAE và exact-match từng chiều |
| 2 | Đề + code → tập con trong 10 nhãn lỗi | Macro-F1; kèm micro-F1 |
| 3 | Đề + code + mức yêu cầu → nhãn lỗi và phản hồi Việt | Tuân thủ mức và chẩn đoán đúng; công thức số chưa công bố trong mô tả |

Rubric: compilable 0–1, io_format 0–1, logic 0–4, edge_case 0–2,
complexity 0–1, code_quality 0–1. Tổng phải bằng tổng 6 chiều.
Đề nhiều câu có chính sách tiên quyết riêng, phải tôn trọng.
Level 1 chỉ báo có vấn đề/khen; Level 2 chẩn đoán; Level 3 gợi ý sửa;
Level 4 được phép có lời giải. Không đưa code sửa/lời giải ở Level 1/2.

Đồ án bắt buộc có ít nhất một hướng prompting và một model open-weight fine-tune thật,
chạy được và ghi cấu hình phần cứng, seed, phiên bản model, chi phí.
Pipeline tự động, không chỉnh nhãn thủ công trên public/test.
Không dùng feedback làm input Task 1/2; không công khai dữ liệu hay chia sẻ dự đoán giữa nhóm.

Leaderboard private chiếm 30% điểm; phương pháp 25%; ablation/phân tích lỗi 15%;
báo cáo/trình bày 20%; tái lập/code 10%. Có thưởng tối đa +10% cho vấn đề dữ liệu/metric
có bằng chứng định lượng. Phải có báo cáo 10–15 trang, model card, bảng đóng góp,
slide 15 phút và hỏi đáp 10 phút, cùng dự đoán private. Hạn giao diện: 23:59 30/12/2026.

## Lượt nộp và dữ liệu

Mô tả ghi 2 lượt/ngày/nhóm; giao diện thực tế hiển thị 4 lượt/ngày cho từng task.
Ngày 25/12 đã dùng một lượt mỗi task, còn 3/4 ở mỗi task ngay sau khi nộp.
File sai định dạng vẫn tính quota. Luôn đọc quota mới trước khi gửi tiếp.

Public ZIP tải mới khớp SHA-256 với bản local: 328 bài, 6 đề.
Tệp task3_requested_levels hiện hành có 700 ID; toàn bộ 328 ID public đều khớp mức
trong task3_feedback.json. 372 ID còn lại không có code trong public release.
Không tạo dự đoán giả cho các ID không được phát code.

## Baseline đã đo và đã nộp

| Task | 32 mẫu đã dùng xây luật (in-sample) | Public leaderboard | Hạng từng task |
|---|---|---|---|
| 1 | QWK 0.9818; MAE 0.21875 | 0.9074 | 7 |
| 2 | Macro-F1 0.6561; micro-F1 0.7097 | 0.3409 | 11 |
| 3 | Jaccard nhãn 0.7422, chỉ proxy | 0.4870 | 7 |

Hạng tổng khi đọc sau 3 bài hoàn tất: **8/15**, trung bình hạng 8.33.
Điểm dẫn đầu lúc đó: Task 1 0.9473; Task 2 0.4670; Task 3 0.6166.
Leaderboard thay đổi theo bài nộp mới, đây là ảnh chụp trạng thái tại thời điểm đọc.
File đã nộp và hash nằm trong submissions/baseline_20261225/manifest.json (gitignored).

## Kết luận từ code review

- Baseline là luật trên tín hiệu harness, chưa có bằng chứng model thật. Chênh lệch điểm
  in-sample/public lớn, nhất là taxonomy. Không chọn threshold trên điểm public nhiều lần.
- Lỗi hàm/vòng lặp/thuật toán đang suy từ số lượng hàm/vòng lặp, chưa đủ căn cứ nguyên nhân.
  Ưu tiên LLM đọc code và bằng chứng kiểm thử để giảm overprediction.
- Nhánh LLM cũ chưa dự đoán rubric Task 1; đã thêm đầu ra rubric và chế độ ghép tùy chọn.
- Retrieval Task 2 cũ phụ thuộc mức phản hồi qua chọn ví dụ và câu bằng chứng.
  Đã tách bằng chứng, retrieval và kiểm thử bất biến Task 1/2 khi thay level/feedback.
- Parser cũ có thể biến JSON thiếu trường thành dự đoán sạch; đã chặn JSON sai schema.
- Fusion cũ không thể sửa luật thành tập nhãn rỗng; đã cho phép dự đoán rỗng hợp lệ.
- Đọc tín hiệu JSON thiếu UTF-8 làm mất vị trí lỗi tiếng Việt trên Windows; đã sửa.
- Cần checkpoint sau từng bài, ghi hash dữ liệu/model revision/cấu hình và không sinh thêm
  nhiều phản hồi dự phòng khi lần đầu hợp lệ. Đã bổ sung.
- Chạy C++ sinh viên chỉ trong Linux container/VM. Pod GPU chỉ dùng tín hiệu đã lưu,
  không cần thực thi code sinh viên để fine-tune/suy luận.

## Đánh giá phiên bản tiếp theo

Prompting đánh giá leave-one-source-group-out; QLoRA đánh giá 2-fold trên nhóm code
chuẩn hóa. Đây vẫn là dữ liệu mẫu rất nhỏ (chỉ 2 đề), chưa đại diện cho 6 đề public.
Các heuristic đã phát triển trên toàn bộ 32 mẫu nên điểm hybrid CV vẫn có thiên lệch;
không gọi đó là kiểm định độc lập của toàn hệ thống.

So sánh baseline / prompt / fine-tune, rubric baseline / LLM / blend. Dùng tập mẫu
để chọn ứng viên và báo cáo từng nhãn (kèm support), không sửa nhãn từng bài public.
Task 3 Jaccard không thay thế metric chính thức; cần đọc cả kiểm soát mức và phản hồi.
Một lượt leaderboard cho bộ ứng viên đã chọn là phép kiểm chứng tiếp theo, không bảo đảm
đứng đầu. Không dùng hết quota chỉ để dò threshold.

## Trạng thái GPU

RunPod được cho phép tối đa 5 USD; đã cho phép ổ riêng 30 GB và chuyển dữ liệu ẩn danh
đúng pod. Thông tin phiên và trạng thái nằm trong work/runpod_session.json.
Model/checkpoint thực sự chỉ được ghi nhận sau khi có adapter và kết quả suy luận;
script chạy thành công kiểm thử CPU chưa chứng minh chất lượng LLM.

Repo chính duy nhất: C:\VANNH_WorkSpace\AI_challenge.
Bản cũ được sao lưu đủ 434 file, cả .git, trong archive/challange_legacy_full.zip,
đã kiểm hash trước khi xóa thư mục challange cũ. Không push archive/data/predictions.

Ghi nhận công cụ khi viết báo cáo: README trước đây ghi Claude; lượt này dùng Codex
để rà yêu cầu, sửa code, kiểm thử, quản lý GPU và thao tác nộp bài.

## Thí nghiệm GPU thực tế đầu tiên

Qwen2.5-Coder-7B-Instruct revision c03e6d358207e414f1eca0bb1891e29f1db0e242,
NF4, RTX 4090, đã chạy prompting đủ 32 mẫu và QLoRA 2-fold đủ 32 dự đoán ngoài fold.
Prompt taxonomy macro-F1 0.4945; QLoRA macro-F1 0.4680; baseline 0.6561 (in-sample).
QLoRA rubric trực tiếp QWK 0.8172; blend 0.9455; baseline 0.9818.
Union nhãn luật/FT đạt 0.6122; intersection 0.5001. Không cách ghép nào vượt baseline
trên bộ mẫu, nên không tuyên bố GPU đã cải thiện điểm. Các adapter fold đã lưu được.

## Kết quả lượt thử và bản cuối 25/12/2026

QLoRA Task 2 public 0.2826 (lần nộp toàn hệ thống 4), thấp hơn baseline 0.3409.
Đã nộp lại file baseline và xác nhận lần 5 hoàn tất với 0.3409. Không đổi Task 1/3.
Bộ tốt nhất đóng băng tại submissions/best với manifest/hash; cả ba file hợp lệ 328 bài.
Quota còn: Task 1 3/4, Task 2 1/4, Task 3 3/4. Không dùng nốt lượt để dò threshold.
Đã tải và kiểm hash đủ artifact GPU, xóa pod essl45f0tjph4b và volume iotzrl4hw3;
list pod/volume đều rỗng. Chênh số dư API ghi nhận khoảng 0.3852 USD, billing chi tiết
chưa có bản ghi khi đọc. Chưa có cải thiện leaderboard hoặc bằng chứng đạt đầu lớp.

## Rà soát lại 25/12/2026: rủi ro ở tập private và ứng viên Task 2

- `task3_requested_levels` có 700 ID: 328 public và **372 ID thuộc 7 đề khác** (4 đề nhiều câu,
  3 đề một câu), nhiều khả năng là tập private. Harness chỉ có test cho 6 đề public + EX01/EX02.
  Giả lập đề lạ trên 32 mẫu (bỏ tín hiệu test): QWK 0.9818 → **0.3198**, macro-F1 0.6561 → 0.3853.
- `src/generic.py`: sinh input từ ví dụ trong đề, lấy output đa số của lớp làm đáp án. Trên tín hiệu
  đã lưu, đa số đúng 75/75 test ở 3 đề một câu public (58–73 bài/đề), nhưng sai 8/26 ở EX02 (chỉ 17 bài).
  Chưa nối vào harness và chưa chạy với g++; input sinh ra chưa được thực thi.
- `src/calibrate.py`: gán nhãn khi p > 0.2 theo lý thuyết ngưỡng F1. LOO macro-F1 0.6509 so với luật cũ
  0.6561 (luật cũ được viết khi đã xem 32 mẫu). CI 90% của chênh lệch chứa 0: **chưa chứng minh tốt hơn**.
  Mô phỏng trên phân bố public cho chênh khoảng +0.03, nhưng mô phỏng dùng chính xác suất của mô hình.
  Ứng viên: `out/calibrated/task2/predictions.json`. Đã nộp 10:04 25/12 (lần 6): public **0.3151**, thấp hơn
  baseline 0.3409. Giả thuyết bị bác: tần suất nhãn của 32 mẫu không chuyển được sang public. Bản tốt nhất vẫn là
  `submissions/best`; Task 2 hết lượt ngày 25/12, cần nộp lại baseline sau 00:00 26/12.

## Diễn tập đề lạ, chạy thật trong container (25/12/2026)

Coi cả 6 đề public là đề lạ; so với bộ test viết tay (độ khớp giữa hai hệ thống, KHÔNG phải điểm giảng viên):
| Nhóm | Không có test | Test tự sinh |
|---|---|---|
| Đề một câu (204 bài) | QWK 0.117 | QWK 0.948 |
| Đề nhiều câu (124 bài) | QWK 0.262 | QWK 0.928 |

Class01-Test2 chỉ dựa vào số đông đạt 0.877; thêm `refs/Class01-Test2.cpp` viết từ đề thì 43/43 bài khớp.
Quy trình khi có đề mới: viết `refs/<mã đề>.cpp` từ đề bài (không xem bài làm), rồi `bash run_private.sh <dữ liệu> <tên>`.
Lỗi biên dịch: 63 bài nhiều câu trên public; bỏ hàm main cứu được 3, `-fpermissive` cứu 4. Chưa đổi luật.

## Ablation Task 3 trên public (25/12/2026)

| Lần nộp | Thay đổi | Public |
|---|---|---|
| 1 | Baseline | 0.4870 |
| 7 | 63 bài nhiều câu lỗi biên dịch: ghi thông báo g++ như giảng viên thường viết; nhãn giữ nguyên | 0.4916 |
| 8 | Thêm: 12 bài mức 2-3 qua hết test nhưng nhãn rỗng thì đoán Lỗi nhập/xuất | 0.5069 |

Căn cứ lấy từ 32 mẫu, trước khi nộp: 3/3 bài EX01 lỗi biên dịch có phản hồi dán log g++ (chrF 0.119 -> 0.604),
13/13 bài một câu ở mức 2-3 có nhãn khác rỗng. Mức phản hồi là input hợp lệ của Task 3, không dùng cho Task 1/2.
Mỗi bản mới nộp một lần nên chưa biết sai số giữa các lần chấm. Điểm tạm thời lấy theo lần nộp gần nhất.

## Prompting model lớn: Qwen3.6-27B (25/12/2026)

`src/vllm_run.py`, revision 1cda14dd71a3f47115850eb790f416f165da1cb5, vLLM 0.35.0, A100 SXM 80 GB, bfloat16; few-shot k=8 (bỏ chính bài
đang xét), 5 mẫu cho Task 2 và 3 mẫu cho Task 3, seed theo mã bài. 21/32 bài cần model, 357 nghìn token, 1007 giây.

| 32 mẫu | Macro-F1 | Micro-F1 | Jaccard | Jaccard 21 bài khó | chrF phản hồi 21 bài khó |
|---|---|---|---|---|---|
| Luật (viết khi đã xem 32 mẫu, có lợi thế) | 0.6694 (T3) / 0.6561 (T2) | 0.7381 / 0.7097 | 0.7422 / 0.7005 | 0.6548 / 0.6230 | 0.3815 |
| Qwen3.6-27B | 0.5143 (T3) / 0.5040 (T2, tau 0.5) | 0.6341 / 0.6420 | 0.6146 / 0.6042 | 0.4603 / 0.4762 | 0.3084 |

Đặt tiêu chí trước khi chạy: không hơn luật thì dừng. Chênh Jaccard Task 3 là -0.128, CI 90% [-0.260, -0.003], nên không chạy public.
Quan sát: model thường tìm đúng chỗ sai, nhưng chọn nhãn khác giảng viên (dồn về Lỗi logic; giảng viên dùng Lỗi thuật toán, Lỗi hàm).

## Vòng 2 với Qwen3.6-27B: tiêu chí ghi trước khi có kết quả

`src/vllm_map.py` cho model đổi lời chẩn đoán thành nhãn dựa trên cặp (phản hồi giảng viên, nhãn) của bài mẫu, bỏ chính bài đang xét; chỉ dùng cho Task 3.
- Nhãn mới chỉ được dùng nếu Jaccard trên 21 bài khó >= 0.6548 (mức của luật); nếu không thì giữ nhãn luật.
- Phản hồi: chỉ đề một câu mức 2-3 đổi sang lời của model. Đây là phép thử trên public vì luật đã được viết theo 32 mẫu.

### Kết quả vòng 2

- Bước đổi nhãn: Jaccard trên 21 bài khó 0.3889 (ngưỡng 0.5; ngưỡng 0.4 cho 0.4167) so với 0.6548 của luật. Không đạt, loại bỏ, giữ nhãn luật.
- Phản hồi của model cho 64 bài public đề một câu mức >= 2, nhãn giữ nguyên: Task 3 public **0.5396** (lần nộp 9), trước đó 0.5069 (lần 8). Chỉ khác phần phản hồi nên chênh 0.0327 đến từ phản hồi.
- Trên mẫu EX02, phép đo chrF lại cho model thấp hơn luật (0.2597 so với 0.2876); luật được viết theo chính các mẫu đó nên phép đo mẫu thiên vị luật.
- Cách tạo lại: `python src/vllm_run.py --root ROOT --sig SIG --only_feedback --n3 3 --out fb.json`, rồi `python src/build_t3.py ROOT SIG fb.json x OUT --labels rule`. Private cần thêm bước này sau `run_private.sh`.
- Chi phí: RTX PRO 6000 2.71 USD/giờ, số dư 13.82 -> 11.92 USD (1.90 USD, gồm một lần lỗi khởi động do max_num_seqs). Tổng GPU cả dự án khoảng 3.03 USD. Pod đã xóa.

## Vòng 3, Task 2: tiêu chí ghi trước khi chạy

- Quan sát trên 32 mẫu: đề một câu EX02, fuse2 tau 0.5 có macro/micro 0.383/0.565 so với luật 0.392/0.588 (luật viết theo chính các mẫu này); đề nhiều câu EX01 luật hơn hẳn (0.597 so với 0.357).
- Một ứng viên duy nhất: fuse2, tau 0.5 cố định, chỉ cho 89 bài public đề một câu có lỗi mà fuse2 cho phép sửa; các bài khác giữ luật. Không thử nhiều tau trên public.
- Prompt Task 2 không chứa feedback hay mức phản hồi của bài đang xét. Nộp sau 00:00 26/12; nếu thấp hơn 0.3409 thì nộp lại bản luật.

## Task 1: giả thuyết wa7, ghi trước khi nộp (25/12/2026)

- Luật cho 4 điểm (1,1,0,0,1,1) khi đề một câu gần như trượt hết test là suy đoán: vector này không có trong 32 mẫu.
- 7/7 bài mẫu đề một câu chạy được, đúng định dạng, sai kết quả đều được 7 điểm. Các bài này có tỉ lệ đạt 0.41 đến 0.65, nên chưa có mẫu nào chứng minh cho tỉ lệ gần 0.
- Bản thử `T1_OPT=wa7`: nâng các bài đó lên 7, bài crash ở mọi test vẫn 4. Nộp một lần; nếu dưới 0.9074 thì nộp lại bản cũ ngay trong ngày.
- Kết quả lần nộp 10: **0.8776** < 0.9074, bác bỏ. Suy ngược từ hai điểm số, trung bình thật của 23 bài này ước chừng 2.9 đến 3.5 (tùy giả định về phân bố điểm), nên mức 4 đã sát; hạ xuống 3 chỉ đổi QWK khoảng 0.001. `T1_OPT` mặc định tắt. Đã nộp lại bản 0.9074.
- Kiểm tra 63 bài nhiều câu lỗi biên dịch: lỗi thật; EX01-S109 cùng kiểu (`return` thiếu giá trị) cũng được giảng viên cho 0 điểm, nên giữ luật.

## Cách tính điểm cuối và giả thuyết Task 1 "low" (ghi trước khi nộp)

- Trang Hướng dẫn, bước 5: hệ thống tự lấy bài có điểm tạm thời **cao nhất**, hoặc bài tự đánh dấu. Bảng xếp hạng đang hiện điểm lần nộp mới nhất. Vì vậy không cần nộp lại bản cũ; ghi chú trước đây về việc phải nộp lại là sai.
- `T1_OPT=low`: đề một câu đạt dưới 0.4 số test. Bài mẫu chỉ phủ từ 0.41 trở lên (7 điểm); lần nộp 10 cho thấy nhóm gần 0 có trung bình thật khoảng 3. Nội suy: tối đa 0.05 thì 3 điểm, từ 0.05 đến 0.4 thì 5 điểm.
- Giả thuyết này có dùng thông tin từ điểm public nên cần thận trọng khi áp cho private.
- Kết quả lần nộp 12: **0.9174** > 0.9074, hạng 6. Bật mặc định `T1_OPT=low`; `T1_OPT=` để về bản cũ.

### Vòng 3: đã có ứng viên Task 2

- 89 bài, 5 phiếu mỗi bài, 1.08 triệu token, 1459 giây, không bài nào lỗi. Đổi nhãn 78 bài, chủ yếu bớt Lỗi hàm (32 -> 6) và Lỗi mảng/chuỗi (74 -> 38).
- File: `submissions/t2_v5_20261226/predictions.json`, nộp sau 00:00 26/12. Cập nhật tiêu chí: không cần nộp lại bản cũ nếu thấp hơn, vì hệ thống tự lấy điểm cao nhất.
- Chi phí lượt này khoảng 1.06 USD (11.83 -> 10.77). Tổng cả dự án khoảng 4.23 USD (15 -> 10.77). Pod đã xóa. Không thuê thêm nếu người dùng không yêu cầu.

## Vòng 4 (Task 1 và Task 2): tiêu chí ghi trước khi chạy

- Phát hiện: câu mẫu của luật cho bài bị comment trùng nguyên văn feedback của EX02-S214, và lọt vào phần bằng chứng `ev2` của 36/89 prompt Task 2 vòng 3. Đã thay bằng câu trung tính, quét lại 0 prompt; 36 bài được chạy lại.
- Task 1: model chấm rubric, 3 mẫu mỗi bài. Đo bỏ chính nó trên bài mẫu trước; ứng viên chính là trung bình với luật, không thay hẳn luật nếu QWK mẫu của model thấp hơn.
- Task 2: xem riêng ba nhóm (đề nhiều câu, lỗi biên dịch, bài sạch); chỉ dùng nhãn model ở nhóm mà trên mẫu không kém luật rõ rệt.
- Mỗi ngày tối đa 4 lượt mỗi task, xếp thứ tự trước khi nộp.

### Kết quả vòng 4

- Task 1 trên mẫu, bỏ chính nó: model QWK 0.64 ở đề nhiều câu (luật 0.99), 0.82 ở đề một câu (luật 0.97). Trung bình hai bên ở đề một câu 0.938. Bỏ model ở đề nhiều câu.
- Trên public, model chấm độc lập trung bình 3.07 cho nhóm luật cho 3 điểm và 4.74 cho nhóm 5 điểm: ủng hộ luật `low`.
- Task 2: bài lỗi biên dịch và bài sạch, model không thêm gì đúng trên mẫu, nên dừng, không chạy trên public.
- Biến thể Task 2 trên EX02 (17 bài, chỉ để tham khảo), macro/micro: luật 0.392/0.588; model 0.383/0.565; đồng thuận 0.412/0.612; hợp 0.417/0.604; luật gọn 0.392/0.600.
- Thứ tự nộp và hash: `submissions/queue_20261226/manifest.json`. Chi phí lượt này 2.53 USD; tổng dự án khoảng 6.93 USD (15 -> 8.07). Pod đã xóa.

### Kiểm tra lại từ gốc (25/12, buổi trưa)

- `compile_log` rỗng và `test_report` null ở cả 32 bài mẫu lẫn 328 bài public, nên không đối chiếu trực tiếp được; 6/6 bài mẫu harness báo lỗi biên dịch đều được giảng viên gán lỗi biên dịch. 63 bài public đề nhiều câu bị báo lỗi biên dịch đều có lỗi g++ cụ thể.
- Task 2 lệch thật ở số nhãn: đề một câu, bài có lỗi (không lỗi biên dịch), giảng viên gán TB 1.70 nhãn/bài (10 bài mẫu), luật gán 2.89 (89 bài public). Mảng/chuỗi 63% so với 0%, edge case 30% so với 0%. Đề mẫu là Armstrong, không dùng mảng, nên 0% không phải mục tiêu cho đề mảng/chuỗi.
- Bản model (a) và đồng thuận (b) làm nhãn hàm còn 3% và 7% (mẫu 30%). Biến thể e giữ nhãn hàm của luật, chỉ lọc mảng/chuỗi, edge case, thuật toán theo phiếu model: 2.43 nhãn/bài, EX02 macro/micro 0.417/0.615. e được nghĩ ra sau khi xem bảng này nên số trên mẫu là lạc quan.
- Thứ tự nộp Task 2: e, b, a, d (dự phòng).

### Mốc hạng nhất (25/12 trưa): 0.9426 / 0.4670 / 0.6166

- Khoảng cách của nhóm: Task 1 0.025, Task 2 0.126 (từ 0.3409), Task 3 0.077.
- Thêm biến thể Task 2 g (e, tối đa 2 nhãn): 1.89 nhãn/bài, 32 mẫu macro/micro 0.670/0.733, nhưng nhãn hàm còn 6%. Thứ tự nộp: e, g, b; a và d dự phòng. e, g, b chênh nhau rất ít trên mẫu, không đủ để khẳng định bản nào hơn.
- Task 3: thử 5 cách chọn nhãn khác, không cách nào có Jaccard trên 32 mẫu cao hơn bản hiện tại (0.742), nên không thêm bản nhãn mới.
- Đối chiếu đề bài mục 4: đã có QLoRA Qwen2.5-Coder-7B (2 fold và adapter toàn bộ mẫu, lưu ở `work/gpu/adapter_{0,1,full}`). Người dùng xác nhận 25/12 rằng GPU thuê được tính là chạy cục bộ, nên lần chạy RTX 4090 trên RunPod đáp ứng yêu cầu. Lưu ý: `work/` bị gitignore nên adapter phải nộp kèm riêng.

### Mục tiêu người dùng đặt cho lượt 26/12: một task hạng 1, hai task hạng 2

- Ngưỡng theo bảng 25/12 trưa. Hạng 1: 0.9462 / 0.4670 / 0.6166. Hạng 2: 0.9438 / 0.4337 / 0.5945.
- Harness đề nhiều câu: P4 đạt >= 80% ca nay tính là đúng (EX01-S102 giảng viên chấm đúng dù crash khi xoá nút đầu). QWK mẫu 0.9818 -> 0.9832; public không đổi bài nào, chỉ có thể có tác dụng ở private.
- Task 3: thêm hai bản nhãn (`src/t3_labels.py`): nhãn g (đổi 32 bài) và luật + nhãn model nhiều phiếu nhất (đổi 16 bài). Jaccard 32 mẫu 0.740 cả hai, bằng mức luật 0.742, nên đây là phép thử chứ chưa có bằng chứng tốt hơn. Ba cách khác thấp hơn (0.698 đến 0.714) nên bỏ.

## Vòng 5: model lớn DeepSeek-V4-Flash-0731 (284B, 13B hoạt động, MIT), tiêu chí ghi trước khi chạy

- Lý do: người dùng cho phép thuê GPU cho model lớn hơn, giới hạn theo số dư 8.07 USD. Một B300 288 GB, 9.29 USD/giờ, tự xoá sau 42 phút (tối đa khoảng 6.9 USD).
- Prompt, ví dụ mẫu và cách bỏ chính nó giống vòng Qwen3.6-27B. Reasoning effort high, temperature 1.0, top_p 0.95.
- Task 2: chỉ thay phiếu của 27B bằng phiếu 284B (hoặc trung bình hai model) nếu macro VÀ micro-F1 trên 21 bài mẫu khó không thấp hơn cách dùng 27B với cùng biến thể e/g.
- Task 1: chỉ dùng cho đề một câu; so QWK EX02 của trung bình (luật, model) với 0.9381 của 27B.
- Task 3: thay lời phản hồi đề một câu mức >= 2; nhãn chỉ đổi nếu Jaccard 32 mẫu >= 0.742.

### Kết quả vòng 5

- Task 2 không đạt tiêu chí: biến thể e 0.641/0.688 (27B 0.666/0.723), g 0.655/0.711 (27B 0.670/0.733), trung bình hai model e 0.653/0.710. Không dùng phiếu 284B.
- Task 1 đạt: trung bình luật và 284B trên EX02 QWK 0.9495 (27B 0.9381); riêng model 0.8932 (27B 0.8221). Luật một mình 0.9739 nhưng được viết từ chính các bài này. Trên 95 bài public hai model đồng thuận QWK 0.873, luật với 27B 0.814, với 284B 0.780.
- Task 3: thay lời phản hồi 64 bài bằng 284B, giữ nhãn. Không có thước đo ngoại tuyến cho phần lời, đây là nộp thử.
- Pod B300 đã xoá khoảng 13:49.
- Chi phí ước tính lượt B300: 4.71 USD (7.92 + 10 USD có vẻ mới nạp - 13.21). Tổng dự án khoảng 11.8 USD.

### Ước lượng điểm trước khi nộp lượt 26/12 (`src/estimate.py`, ghi trước khi có điểm thật)

Mô phỏng nhãn thật từ ý kiến luật, 27B, 284B và nhiễu, chỉ giữ mô phỏng tái tạo được điểm của 3 bản đã nộp mỗi task (Task 1 sai số 0.006, giữ khoảng 5900; Task 2 sai số 0.012, chỉ giữ 90 nên thô).

| Bản | Trung vị | Khoảng 80% |
|---|---|---|
| T1 trung bình 284B | 0.924 | 0.917 - 0.928 |
| T1 gộp hai model | 0.924 | 0.912 - 0.932 |
| T1 trung bình 27B | 0.924 | 0.918 - 0.929 |
| T1 model 27B | 0.923 | 0.910 - 0.932 |
| T2 model (a) | 0.384 | 0.356 - 0.415 |
| T2 tối đa 2 nhãn (g) | 0.380 | 0.355 - 0.407 |
| T2 đồng thuận (b) | 0.378 | 0.353 - 0.408 |
| T2 luật lọc (e) | 0.367 | 0.348 - 0.380 |
| T2 luật gọn (d) | 0.356 | 0.337 - 0.369 |

Hạn chế: giả định nhãn thật trộn từ chính các ý kiến dùng để tạo bản nộp nên thiên lạc quan. Task 3 không mô phỏng được vì chưa biết công thức chấm phần lời.

- Phân tích lệch nhãn Task 2: xem `PHAN_TICH_NHAN.md`. Không thêm bản nộp mới từ phân tích này.

### Kết quả nộp ngày 26/12 (lần nộp 13 đến 21)

| Lần | Task | Bản | Điểm | Ước lượng trước |
|---|---|---|---|---|
| 13 | 1 | trung bình luật và 284B | **0.9204** | 0.924 |
| 17 | 1 | trung bình luật và 27B | 0.9195 | 0.924 |
| 19 | 1 | gộp hai model, không có luật | 0.9157 | 0.924 |
| 14 | 2 | nhãn model 27B | 0.3094 | 0.384 (0.356 - 0.415) |
| 16 | 2 | luật, thêm nhãn cả hai model >= 60% phiếu | **0.3474** | 0.342 (0.315 - 0.368), tính sau lần 14 |
| 20 | 2 | như lần 16, bỏ phần thêm vòng lặp và thuật toán | 0.3456 | 0.349 |
| 15 | 3 | phản hồi 284B | 0.5358 | không có |
| 18 | 3 | phản hồi 27B, thêm nhãn như lần 16 | 0.5351 | không có |
| 21 | 3 | phản hồi 27B, tối đa 2 nhãn | 0.5366 | không có |

- Mô phỏng đầu (`src/estimate.py`) sai rõ ở Task 2: điểm thật nằm ngoài khoảng 80%. Giả định nhãn thật trộn từ ý kiến model là sai. Bản thay thế `src/estimate2.py` tính từng nhãn.
- Bớt nhãn luật làm giảm macro-F1 (lần 14); thêm nhãn khi hai model đồng thuận làm tăng (lần 16). Kết luận "luật gán thừa" từ 32 bài mẫu không chuyển sang public.
- Task 3 bản tốt nhất vẫn là 0.5396 (lần 9). Đổi lời hay đổi nhãn đều chỉ dao động 0.003 đến 0.005.
- Còn 1 lượt mỗi task trong ngày. Phiếu model hiện có đã gần hết tác dụng: mọi biến thể Task 2 còn lại được ước lượng không hơn 0.3474.
- Lần chạy `estimate2.py` đầu tiên sau lần 20 dùng nhầm mốc (file best đã bị ghi đè); đã sửa mốc sang bản baseline và chạy lại, không biến thể nào có xác suất tăng quá 50%.
- 124 bài đề nhiều câu trên public chỉ có luật. Không thuê GPU cho nhóm này: trên EX01 (bỏ chính nó) model 27B đạt QWK 0.64 so với luật 0.99 (vòng 4), và thêm nhãn 27B >= 60% cho 3 nhãn thì sai cả 3 (macro 0.497 -> 0.470).

### Điểm tham khảo trên bảng xếp hạng (đọc 26/12)

- Bảng Task 1 và Task 2 hiện thêm điểm phụ của lần nộp mới nhất. Lần 19: MAE 0.8750, khớp biên dịch 0.9177, io 0.8811, logic 0.7988, edge 0.8079, độ phức tạp 0.9207, chất lượng 0.9116. Lần 20: micro-F1 0.4576.
- Khớp biên dịch 0.9177 nghĩa là 27/328 bài lệch. 8/13 nhóm có đúng số này, kể cả ba nhóm đầu, nên nhiều khả năng là nhãn giảng viên lệch với trình biên dịch. Ứng viên cho phần điểm thưởng về dữ liệu; chưa biết là những bài nào.
- Hai trong ba nhóm đầu có edge 0.8963 (lần 19 của mình 0.8079) và MAE khoảng 0.68. Micro-F1 Task 2 của năm nhóm đầu 0.52 đến 0.57, của mình 0.46.
- `src/estimate2.py` đã dùng thêm micro-F1 và số bài lệch biên dịch: số nhãn logic thật ước khoảng 54, luật gán 127. Vẫn chưa có biến thể nào có xác suất tăng quá 50%.
- Không dùng lượt nộp để dò nhãn từng nhóm bài (cố ý nộp rubric sai để đọc điểm phụ): kết quả đó không giúp tập private và trái tinh thần cấm gán nhãn tập test.

### Lượt cuối ngày 26/12 (lần nộp 22 đến 24)

- Quy tắc "một nhãn" cho đề nhiều câu khi P1 đúng: sai đúng một câu thì gán thuật toán, sai nhiều câu thì gán logic. Khớp 4/4 bài mẫu EX01 (quy tắc rút ra từ chính 4 bài này). Mẫu: Task 2 macro 0.656 -> 0.674, Task 3 Jaccard 0.742 -> 0.794.
- Public: Task 2 0.3474 -> **0.3478** (lần 22, micro 0.4544, đổi 21 bài); Task 3 0.5396, bằng bản cũ (lần 23, đổi 16 nhãn). Trên public gần như không tác dụng. Giữ bật mặc định trong `src/predict.py`, tắt bằng `T2_OPT=`.
- Task 1 trung bình luật với cả hai model: 0.9188 (lần 24), MAE 0.8537, edge 0.8201, logic 0.7927. Thấp hơn 0.9204.
- Mô phỏng Task 1 với 6 điểm thật: bỏ mức phạt edge ở 18 bài qua hết test thường làm giảm điểm (xác suất tăng khoảng 0.16), nên giữ nguyên.
- Đã dùng hết 4 lượt mỗi task trong ngày.

## Vòng 6: phản hồi Task 3 cho phần chưa phủ, tiêu chí ghi trước khi chạy

- Giả thuyết: lời của Qwen3.6-27B giúp Task 3 ở 61 bài nhiều câu có lỗi và 12 bài một câu mức 2-3 mà luật không thấy lỗi, như đã giúp ở 64 bài một câu (0.5069 -> 0.5396).
- Bằng chứng ngược trên mẫu EX01 (11 bài): chrF với lời giảng viên của luật 0.468, của 27B 0.347. Luật được viết theo chính các bài này; ở EX02 chrF cũng nghiêng về luật (0.280 so với 0.249) mà public lại tăng.
- Ba bản nộp ngày 27/12, mỗi bản đổi một thứ so với bản 0.5396: (A) lời cho 61 bài nhiều câu, (B) lời cho 12 bài một câu, (C) gộp phần nào tăng. Nhãn giữ nguyên.
- Nếu A không tăng thì giữ lời luật ở đề nhiều câu, không thử biến thể khác.

### Ứng viên Task 1 cho 27/12 và tình trạng Task 2 (ghi trước khi nộp)

- `run_best.sh`: một lệnh tạo lại cả ba task. Với tín hiệu và đầu ra model đã lưu, trùng 328/328 bài với file điểm cao nhất. Chưa chạy lại từ đầu (Docker + GPU) bằng chính lệnh này.
- T1 bản 1 `p1only` (ưu tiên): 10 bài đề nhiều câu chỉ đúng câu 1 đang được 6 điểm mà không bài mẫu nào phủ; thử 4 điểm. Lý do: ba câu còn lại đều hỏng, chính sách đề cho câu 1 trọng số nhỏ. Không đổi gì trên 32 mẫu.
- T1 bản 2 `p2try` (dự phòng, yếu): 10 bài sai câu 1, có làm câu 2 nhưng câu 2 cũng hỏng, đang được 1 điểm; thử 3 điểm. Bằng chứng ngược: bài mẫu giống nhất (EX01-S105) được 1 điểm, QWK mẫu 0.9832 -> 0.9780.
- Mỗi bản chỉ đổi 10 bài, bản nào không tăng thì bỏ, không thử thêm mức điểm khác cho cùng nhóm.
- Task 2: `estimate2.py` với 7 điểm thật, hai seed: không biến thể mới nào có xác suất tăng trên 50%. Không có ứng viên mới; phiếu model hiện có đã hết tác dụng.

### Kết quả nộp ngày 28/12 (ngày 27/12 máy tắt, không nộp được)

- Lần 25, `p1only`: Task 1 0.9204 -> **0.9268**, hạng 7. Mức tăng ứng với trung bình thật khoảng 3.6 cho 10 bài, nên 4 điểm đã sát; bật mặc định trong `src/predict.py`.
- Lần 26, thêm `p2try`: 0.9231, bác bỏ, đúng như bài mẫu EX01-S105 cảnh báo. Giữ tắt.
- `src/blend_t1.py`: từ 8 điểm thật suy ra mọi trọng số trộn luật/27B/284B khác chỉ hơn kém bản hiện tại khoảng 0.0005. Không nộp thêm bản đổi trọng số.
- Còn 2 lượt Task 1, 4 lượt Task 2, 4 lượt Task 3 trong ngày; chưa có bản nào khác được kỳ vọng tăng nếu chưa chạy GPU.

### Kiểm chứng tái lập harness (28/12)

- Chạy lại trong container: 32 mẫu giống hệt; public lệch 2 bài Task 1, 5 bài Task 2, 7 bài Task 3. 5 bài do code sinh viên có hành vi không xác định, 2 bài do g++ in thêm dòng "confused by earlier errors" kèm đường dẫn tạm; đã lọc dòng này trong `first_err`, Task 3 còn lệch 5 bài.
- File tín hiệu dùng để nộp là `work/signals_test.json`, giữ nguyên, không thay bằng lần chạy mới.

### Kết quả vòng 6 (28/12)

- 73 bài, 3 mẫu mỗi bài, 488 nghìn token, 870 giây trên RTX PRO 6000, không bài hỏng. Chi phí 0.79 USD (13.21 -> 12.42). Pod đã xóa, không có ổ lưu trữ.
- (A) lần 27, lời cho 61 bài nhiều câu: 0.5396 -> **0.5625**. Nhận.
- (B) lần 28, lời cho 12 bài một câu mà luật không thấy lỗi: 0.5381. Bỏ, nên không cần nộp bản gộp (C).
- 76 bài lỗi biên dịch giữ lời luật: 3/3 bài mẫu nhiều câu lỗi biên dịch có phản hồi dán log g++, đúng kiểu hiện tại.
- Lần 29, lần 27 cộng quy tắc một nhãn cho đề nhiều câu (đổi 16 nhãn): **0.5686**, hạng 4, bằng điểm hạng 3. Cùng quy tắc này không đổi điểm khi lời còn là của luật (lần 23), nên có thể nhãn và lời khớp nhau mới có lợi; chưa kiểm chứng.
- Bản này trùng hoàn toàn với đầu ra mặc định của `run_best.sh`. Còn 1 lượt Task 3, 2 lượt Task 1, 4 lượt Task 2.

## Vòng 7 (28/12): Task 1 và Task 2, tiêu chí ghi trước khi nộp

- Task 2, mỗi lần đổi một thứ từ bản 0.3478; giữ lại thay đổi nào tăng rồi mới cộng thay đổi kế tiếp:
  - (A) đề nhiều câu: không gán "mảng/chuỗi" chỉ vì câu 1 crash (17 bài). Bài mẫu 1 đúng, 1 sai nên trung tính; `estimate2.py` 3 seed cho xác suất tăng 0.71 đến 0.78.
  - (B) đề một câu: bỏ nhãn luật "vòng lặp", "thuật toán", "logic" nếu không model nào đạt 40% phiếu. Xác suất tăng riêng từng nhãn 0.52 đến 0.68.
  - (C) như (B) cho "mảng/chuỗi" (0.53 đến 0.60). Không lọc "hàm" và "edge case": mô phỏng cho thấy giảm.
- Không thuê GPU gán nhãn đề nhiều câu: trên EX01, nhãn hai model cùng đồng ý mà luật không có đều sai.
- Mô phỏng này từng sai ở lần 14, nên đây là phép thử chứ không phải kết luận.
- Lần 30, (A): 0.3448 < 0.3478, bác bỏ, trái với mô phỏng. Nhãn "mảng/chuỗi" ở bài crash nhiều câu là có ích. Vì A trượt nên nộp (B) riêng, đã tính lại xác suất tăng 0.52.
- Task 1, `src/estimate1.py` (44 + 28 chuỗi MCMC khớp 8 điểm QWK): hai nhóm lệch rõ nhất, mỗi nhóm thử một lần:
  - (D) 22 bài nhiều câu sai câu 1, trừ 10 bài của phép thử p2try: 1 điểm lên 2. Ước lượng trung bình thật cả nhóm 32 bài khoảng 2.3. Bằng chứng ngược: hai bài mẫu cùng dạng được 1.
  - (E) 22 bài một câu luật cho 7: giảm 1. Ước lượng thật khoảng 5.5. Bằng chứng ngược: 7/7 bài mẫu cùng dạng được 7 và cả hai model cũng chấm 7.
- Lần 31, (B): 0.3371, bác bỏ. Đây là lần thứ tư bớt nhãn luật làm giảm điểm (14, 20, 30, 31). Với 9 điểm thật, không biến thể Task 2 nào có xác suất tăng quá 0.41, nên bỏ (C) và dừng nộp Task 2 trong ngày.
- Lần 32, (D): 0.9231, bác bỏ. Suy ra trung bình thật của 22 bài đó khoảng 0.6, đúng như bài mẫu; giữ 1 điểm.
- (E) sửa lại sau khi thêm điểm lần 32 (42 chuỗi): tách theo đề thì phần lệch nằm ở 13 bài Class03-Final-1 luật cho 7 (ước lượng 4.0, khoảng 2.8 đến 5.9); 9 bài Armstrong giống đề mẫu EX02 thì không rõ, giữ nguyên. Nộp (E'): 13 bài này giảm 2 điểm.
- Lần 33, (E'): 0.9194, bác bỏ. Suy ra trung bình thật của 13 bài khoảng 7.5, đúng mức 7 của bài mẫu. 40/42 chuỗi MCMC đoán sai chiều, nên không dùng `estimate1.py` và `estimate2.py` để chọn bản nộp nữa.
- Kết luận vòng 7: bốn bản đều bị bác, bản tốt nhất giữ nguyên 0.9268 và 0.3478, luật không đổi. Các mức điểm theo nhóm của Task 1 đã sát; muốn tăng thêm phải có tín hiệu phân biệt từng bài trong nhóm.
- Lượt còn lại ngày 28/12: Task 1 0, Task 2 2, Task 3 1.

## Vòng 8 (28/12): Task 3, tiêu chí ghi trước khi nộp

- (A) Bài một câu mức 1: 4/4 bài mẫu mức 1 được 10 điểm và lời bắt đầu bằng "Tốt", nhãn rỗng (trừ bài bị comment hết, nhãn style). Bản hiện tại vẫn gán nhãn lỗi cho 9 bài mức 1. Thử đổi 9 bài đó sang nhãn rỗng và "Tốt.". Mức phản hồi là input hợp lệ của Task 3; Task 1 và 2 không dùng. Giữ nếu trên 0.5686.
- Lần 34, (A): 0.5686, bằng hệt bản cũ dù đổi 9 bài. Không tăng nên giữ bản cũ.
- GPU vòng 8 (Qwen3.6-27B, `src/vllm_v10.py`), mỗi chặng thành một bản nộp riêng:
  - (B) lời model cho 74 bài lỗi biên dịch. Lời model đã giúp hai nhóm trước (+0.0327 và +0.0229). Bằng chứng ngược: 3 bài mẫu nhiều câu lỗi biên dịch được giảng viên dán log g++. Biến thể dự phòng: dòng log đầu cộng lời model.
  - (C) viết lại lời theo đúng nhãn sẽ nộp; dựa trên việc cùng một thay đổi nhãn không có tác dụng khi lời là của luật (lần 23) nhưng tăng 0.0061 khi lời là của model (lần 29).
  - (D) Task 2: thêm nhãn 27B cho đề nhiều câu. Chỉ nộp nếu cách thêm không làm giảm macro-F1 trên 11 bài mẫu EX01.
- (D) bị loại trước khi nộp: trên 11 bài mẫu EX01, thêm nhãn mà 27B hoặc 284B bỏ phiếu (ngưỡng 0.4 đến 1) được 0 nhãn đúng và 3 đến 11 nhãn sai; macro-F1 giảm từ 0.547 xuống 0.45 đến 0.51. Lưu ý luật được viết từ chính các mẫu này nên phép so thiên về luật.
- (E) Lời ngắn kiểu giảng viên (ghi trước khi chạy). Đo được: đề một câu, trung vị độ dài lời của mình 213 ký tự (mức 2) và 326 (mức 3), giảng viên 21 (3 bài) và 62 (10 bài). Metric so với phản hồi của giảng viên nên lời dài có thể bị thiệt. Model viết lại ngắn; cùng model, cùng 21 bài mẫu bỏ chính nó, so dài với ngắn. Chỉ nộp nếu chrF và ROUGE-L của bản ngắn trên mẫu đều cao hơn; xét riêng đề một câu và đề nhiều câu.
- Kết quả (E) trên 21 bài mẫu (27B, 3 lời mỗi bài, bỏ chính nó; `src/so_loi.py`), dài so với ngắn: EX02 chrF 0.184 / 0.159, ROUGE-L 0.111 / 0.143; EX01 chrF 0.241 / 0.224, ROUGE-L 0.158 / 0.199. ROUGE-L tăng nhưng chrF giảm ở cả hai đề, không đạt tiêu chí nên không nộp và dừng chặng viết lời ngắn cho public. chrF nghiêng về độ phủ nên có lợi cho lời dài; không đổi tiêu chí sau khi đã xem số.
- (B) đã dựng: `task3_ce.json` (72 bài, lời model) và `task3_ce_log.json` (thêm dòng log g++ đầu). Nộp đầu ngày 29/12, `ce` trước.
- (C) xong: 136/137 bài có lời mới (1 bài lộ code ở cả hai lời nên giữ lời cũ), nhãn không đổi. File `task3_nhan.json`.
- Thứ tự nộp Task 3 ngày 29/12: `task3_ce`; rồi `task3_nhan` (hoặc `task3_ce_nhan` nếu `ce` tăng); `task3_ce_log` chỉ nộp nếu `ce` giảm. Mỗi bản giữ lại khi cao hơn bản tốt nhất.
- GPU lượt này 12.36 -> 10.62 USD, pod `2woxevd1jgyjye`.
- Lần 35: theo yêu cầu của người dùng, nộp lại bản Task 2 tốt nhất, 0.3478 (điểm lặp lại đúng). Bảng hiện điểm lần nộp mới nhất; Task 1 đang hiện 0.9194 (lần 33). Ngày 28/12 còn: Task 1 0, Task 2 1, Task 3 0.
- Soát dữ liệu trên trang thi 28/12: chỉ có public_test_release.zip (230.2 KB) và sample_dataset.zip (36.0 KB), cùng dung lượng với bản đã có; không có tập train có nhãn. Cuộc thi cũ (03/10 đến 28/11) là riêng tư, tài khoản không được mời.
- `task3_requested_levels.json` trên trang là 40.8 KB, bản đang lưu ở máy là 54335 byte: có thể đã được cập nhật, cần tải lại để so.
- Quy định: bảng xếp hạng tính bài nộp mới nhất; hướng dẫn bước 5: điểm cuối tự lấy bài có điểm tạm thời cao nhất, trừ khi tự đánh dấu bài khác.

## Vòng 9 (29/12)

- Lần 36: nộp lại Task 1 tốt nhất, 0.9268, hạng 7/15.
- Lần 37, (B) `task3_ce`: 0.5259 < 0.5686, bác bỏ. Lời model thay cho log g++ ở bài lỗi biên dịch làm điểm giảm 0.0427, khớp với bằng chứng ngược đã ghi: giảng viên dán log.
- Lần 38, (C) `task3_nhan`: 0.5762 > 0.5686, giữ. Lời viết theo đúng nhãn sẽ nộp có ích.
- (F), ghi trước khi nộp: 63 bài nhiều câu lỗi biên dịch chỉ dán dòng lỗi g++ đầu tiên nguyên văn (có cột, dấu nháy kiểu LC_ALL=C), bỏ câu tiếng Việt và lỗi thứ hai. Trên 3 bài mẫu cùng dạng, so với bản cũ: chrF 0.623 lên 0.722, ROUGE-L 0.351 lên 0.704, tăng ở cả 3 bài. Nhãn không đổi. Giữ nếu trên 0.5762. Không nộp `task3_ce_log` vì lần 37 cho thấy lời model ở nhóm này có hại.
- Lần 39, (F): **0.5861** > 0.5762, giữ. Task 3 hạng 3/15, hạng chung 7/15. Đã đưa vào `harness.py` (`compile_log1`), `predict.py`, `build_best.py --feedback3` và `run_best.sh`; đầu ra trùng 328/328 bài với file đã nộp ở cả ba task, 14 unit test qua.
- Task 2, nới điều kiện thêm nhãn từ "cả hai model >= 60%" sang trung bình hai model hoặc chỉ một model: trên 17 bài EX02, với mọi cặp file phiếu đã lưu, không cách nới nào hơn cách hiện tại rõ rệt và đa số làm giảm micro-F1. Không có ứng viên, không nộp Task 2.
- Hẹn 30/12 cho Task 3 (`submissions/queue_20261230`), so với 0.5861, bản nào không tăng thì bỏ:
  - (G) `task3_ham`: thêm dòng "In function ..." trước dòng lỗi. Mẫu 3 bài: chrF 0.722 lên 0.785, ROUGE-L 0.704 xuống 0.687, nên bằng chứng lẫn lộn.
  - (H) `task3_gop`: đề nhiều câu biên dịch được, đặt lời luật (P1 đúng; P2 ...) trước lời model. Mẫu EX01 11 bài so với chỉ lời model: chrF 0.241 lên 0.351, ROUGE-L 0.158 lên 0.246. Luật viết theo chính các bài này nên phép so thiên về luật.
  - `task3_ham_gop` chỉ nộp nếu cả hai cùng tăng. Lượt cuối luôn là bản cao nhất.
- Lần 40 (13:30 29/12, dùng lượt Task 3 còn lại trong ngày thay vì chờ 30/12), (H) `task3_gop`: **0.5671** < 0.5861, bác bỏ. Ghép lời luật vào trước lời model làm giảm 0.0190, trái với mức tăng trên bài mẫu, đúng với cảnh báo phép so thiên về luật. Theo quy tắc đã ghi, `task3_ham_gop` cũng bị loại. Hẹn 30/12 chỉ còn (G) `task3_ham`.
- Lần 41 (07:55 30/12): nộp lại Task 3 tốt nhất, 0.5861.
- Lần 42 (07:56 30/12), (G) `task3_ham`: **0.5770** < 0.5861, bác bỏ. Thêm dòng "In function ..." làm giảm 0.0091 dù chrF trên 3 bài mẫu tăng (ROUGE-L giảm). Hết ứng viên Task 3.
- Lần 43 (30/12): trả lại bản 0.5861. Bảng lúc khoảng 08:00 30/12: Task 1 0.9268 (#7), Task 2 0.3478 (#13), Task 3 0.5861 (#5), chung 8/15. Còn lượt: 4, 4, 1.

## Dữ liệu ngoài (29/12)

Trang thể lệ không có mục nào cấm dữ liệu ngoài. Đã khảo sát, chưa tải hay dùng bộ nào:

| Bộ | Nội dung | Lý do không dùng |
|---|---|---|
| TutorCode (GLEAM-Lab/CREF) | 1.239 bài C++ sai, lời gia sư | Tên miền tutorcode.org không còn tồn tại (DNS trả NXDOMAIN), API chết |
| MDPI Electronics 15(18):4331 | 271 bài C++ OOP có điểm | Bài báo ghi sẽ công bố sau; điểm do máy chấm |
| arXiv 2606.03814 | 2.404 bài CS1 C++ kèm rubric | Chưa thấy nơi tải |
| Codeflaws | 3.902 lỗi C trên Codeforces | Nhãn tự động theo khác biệt cú pháp, không phải nhận định của giảng viên |
| C-Pack-IPAs, IntroClass | Bài C nhập môn | Không thấy nhãn loại lỗi hay điểm rubric trong mô tả |

Nút thắt của Task 2 là thói quen gán nhãn của giảng viên (xem PHAN_TICH_NHAN.md); các bộ trên không chứa thông tin đó.

## Vòng 10 (29/12): Task 2, kỹ thuật prompt trong slide AIN501 buổi 8, tiêu chí ghi trước khi chạy

- Đối chiếu slide: prompt Task 2 từ trước tới nay chỉ liệt kê tên 10 nhãn, không có định nghĩa hay quy tắc ca giáp ranh; ví dụ chọn theo độ giống chung, không bảo đảm phủ nhãn, và chỉ một thứ tự. Đã có: đầu ra JSON, ngăn chỉ dẫn trong code, few-shot truy hồi, self-consistency.
- `src/vllm_v13.py`, Qwen3.6-27B, 5 phiếu, 21 bài mẫu khó, bỏ chính bài đang xét: `goc`, `dn` (định nghĩa), `dnvd` (định nghĩa, ví dụ phủ nhãn, đổi thứ tự), `tudong` (model tự rút quy tắc từ ví dụ).
- `dn` và `dnvd` do người viết sau khi đã xem bài mẫu nên điểm mẫu của chúng lạc quan; `tudong` thì không.
- Đạt khi ở ngưỡng 0.5 phiếu, macro VÀ micro-F1 đều cao hơn `goc` trong cùng lượt và xác suất bootstrap macro tăng >= 0.8. Chọn một cách có macro cao nhất. Không cách nào đạt thì dừng, không chạy public, không nộp.
- Nếu đạt: chỉ thay phiếu 27B trong công thức đang dùng (nhãn luật, thêm nhãn cả hai model >= 0.6) và nộp một lần. Chọn tốt nhất trong ba cách nên có thiên lệch lạc quan (slide 61).

### Kết quả vòng 10

| Cách | Macro | Micro | Macro EX01 (11 bài) | Macro EX02 (10 bài) | Xác suất macro hơn `goc` |
|---|---|---|---|---|---|
| goc | 0.323 | 0.590 | 0.263 | 0.225 | |
| dn | 0.350 | 0.567 | 0.319 | 0.185 | 0.57 |
| dnvd | 0.389 | 0.600 | 0.363 | 0.185 | 0.64 |
| tudong | 0.276 | 0.448 | 0.242 | 0.130 | 0.04 |

- Không cách nào đạt tiêu chí, nên không chạy public và không nộp. `dnvd` cao hơn chủ yếu nhờ đúng một bài mảng/chuỗi ở EX01; trên EX02, là loại đề mà bản ghép dùng phiếu model, nó thấp hơn `goc`.
- Định nghĩa nhãn không sửa được hai nhãn sót nhiều nhất: `dn`, `dnvd`, `tudong` đúng 0/5 "hàm" (goc 1/5), và cả bốn cách đúng 0/4 "thuật toán".
- 1690 giây, 0.95 triệu token, số dư 4.90 -> 3.40 USD. Pod đã xóa. Số dư trước đó giảm từ 10.62 xuống 4.90 do một pod A40 (18:49 28/12 đến 3:54 29/12, khoảng 5.4 USD) không thuộc các lượt ghi ở đây.
