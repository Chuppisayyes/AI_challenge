# Chấm điểm và phản hồi tự động cho bài lập trình C++ của sinh viên

**Môn học:** Large Language Model
**Nhóm:** [CẦN ĐIỀN: tên nhóm]
**Thành viên:** [CẦN ĐIỀN: họ tên, mã học viên]
**Trạng thái:** bản nháp cũ ngày 29/12/2026, giữ để tra số liệu. Bản nộp là `bao_cao/BaoCao_LLM_Challenge_NguyenHoangVan_v2.docx`.

## Tóm tắt

Nhóm xây dựng một hệ thống chấm bài C++ nhập môn gồm ba phần: chấm rubric (Task 1), gán nhãn lỗi (Task 2) và viết phản hồi tiếng Việt theo mức (Task 3). Hệ thống chạy từng bài nộp trong môi trường cách ly với bộ test tự viết, đổi tín hiệu chạy thành dự đoán bằng luật, rồi kết hợp với mô hình ngôn ngữ ở những chỗ có bằng chứng là mô hình giúp được.

Điểm public tốt nhất đến ngày 29/12/2026:

| Task | Metric | Bản đầu (chỉ luật) | Bản tốt nhất | Hạng sáng 29/12 |
|---|---|---|---|---|
| 1 | QWK | 0.9074 | **0.9268** | 7 |
| 2 | Macro-F1 | 0.3409 | **0.3478** | 11 |
| 3 | Điểm số của ban tổ chức | 0.4870 | **0.5861** | 3 |

Ba kết luận chính:

1. Với 32 bài mẫu từ hai đề, luật dựa trên kết quả chạy mạnh hơn cả prompting lẫn fine-tune. Mô hình có ích nhất khi viết lời phản hồi, ở mức vừa phải khi lấy trung bình điểm với luật, và gây hại khi thay hẳn nhãn của luật.
2. Điểm trên bài mẫu dự báo rất kém điểm public ở Task 2: 0.656 trên mẫu, 0.341 trên public.
3. Bộ dữ liệu có các vấn đề đo được, đáng kể nhất là mức phản hồi làm lộ điểm, nhãn lỗi không nhất quán, và 27/328 bài mà nhãn "biên dịch được" lệch với trình biên dịch ở nhiều nhóm cùng lúc.

## 1. Bài toán và ràng buộc

| Task | Đầu vào | Đầu ra | Metric chính |
|---|---|---|---|
| 1 | Đề và code | 6 chiều rubric, tổng 0 đến 10 | QWK trên tổng điểm |
| 2 | Đề và code | Tập con của 10 nhãn lỗi, có thể rỗng | Macro-F1 |
| 3 | Đề, code và mức phản hồi | Nhãn lỗi và lời phản hồi tiếng Việt | Tuân thủ mức và độ đúng của chẩn đoán |

Các ràng buộc nhóm tuân theo khi thiết kế:

- Không dùng trường `feedback` làm đầu vào cho Task 1 và Task 2.
- Không gán nhãn thủ công cho bất kỳ bài nào của tập public hay private. Không sửa tay dự đoán của từng bài.
- Seed và phiên bản mô hình được cố định.
- Dữ liệu sinh viên không đưa lên kho công khai.
- Nhóm tự đặt thêm một ràng buộc: không dùng mức phản hồi làm đầu vào cho Task 1 và Task 2, vì mức này làm lộ điểm (mục 7.1).

## 2. Dữ liệu và phân tích khám phá

### 2.1. Quy mô

| Tập | Số bài | Số đề | Có nhãn |
|---|---|---|---|
| Bài mẫu | 32 | 2 (EX01: 15 bài, EX02: 17 bài) | Có |
| Public | 328 | 6 | Không |
| Còn lại trong danh sách mức phản hồi | 372 | 7 | Không, chưa phát code |

EX01 là đề nhiều câu, EX02 là đề một câu. Trong 328 bài public có 124 bài thuộc ba đề nhiều câu và 204 bài thuộc ba đề một câu. File mức phản hồi có 700 mã bài, 328 mã trùng với tập public. Nhóm suy đoán 372 mã còn lại là tập private; ban tổ chức chưa xác nhận.

### 2.2. Phân bố điểm và nhãn trên bài mẫu

| Điểm | 0 | 1 | 2 | 3 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|
| Số bài | 3 | 6 | 3 | 1 | 1 | 8 | 1 | 4 | 5 |

Không bài mẫu nào được 4 hoặc 5 điểm. Tổng điểm luôn bằng tổng 6 chiều rubric ở cả 32 bài.

| Nhãn | Số bài | Nhãn | Số bài |
|---|---|---|---|
| Lỗi logic | 12 | Lỗi hard-code | 3 |
| Lỗi biên dịch | 6 | Lỗi nhập/xuất | 2 |
| Lỗi vòng lặp | 6 | Lỗi style | 2 |
| Lỗi hàm | 5 | Lỗi mảng/chuỗi | 1 |
| Lỗi thuật toán | 4 | Lỗi edge case | 0 |

Trung bình mỗi bài có 1.28 nhãn, 4 bài không có nhãn. Macro-F1 cho mỗi nhãn trọng số bằng nhau, nên ba nhãn hiếm nhất (style, mảng/chuỗi, edge case) chiếm 30% điểm Task 2 mà cộng lại chỉ có 3 ví dụ.

### 2.3. Kết quả chạy trên tập public

| Nhóm | Không biên dịch được | Biên dịch được |
|---|---|---|
| Đề nhiều câu | 63 | 61 |
| Đề một câu | 13 | 191, trong đó 119 bài qua hết test chính, 96 bài qua cả test biên và đúng định dạng |

Mức phản hồi yêu cầu trên public: mức 1 có 115 bài, mức 2 có 163 bài, mức 3 có 50 bài, không có mức 4.

Hai trường phụ mà đề bài hứa cung cấp đều không có thông tin: `compile_log` rỗng và `test_report` là null ở cả 360 bài. Vì vậy nhóm phải tự biên dịch và chạy.

## 3. Hệ thống

### 3.1. Tổng quan

```
code sinh viên + đề
      |
      v
harness (biên dịch, chạy test, trong container)  -->  tín hiệu
      |                                                  |
      v                                                  v
luật (predict.py)                          mô hình ngôn ngữ (few-shot, bỏ phiếu)
      |                                                  |
      +---------------------> bộ ghép <------------------+
                                 |
                                 v
                  kiểm hợp lệ (validate.py) --> predictions.json
```

### 3.2. Harness

`src/harness.py` biên dịch bằng g++ với chuẩn C++11 rồi chạy từng bài với bộ test do nhóm tự viết hoặc tự sinh, seed 42.

- Đề một câu có 26 đến 29 test, riêng một đề có 20 test.
- Đề nhiều câu có chương trình điều khiển riêng cho từng câu P1 đến P4. Mỗi câu chạy độc lập trên dữ liệu chuẩn, để lỗi ở câu đầu không che kết quả các câu sau.

Tín hiệu gồm: biên dịch được hay không và thông báo lỗi, tỉ lệ test đạt, lỗi định dạng, vượt thời gian, crash, câu nào làm và câu nào đúng, dấu hiệu gán cứng.

### 3.3. Luật

`src/predict.py` đổi tín hiệu thành dự đoán cho cả ba task. Luật được rút từ 32 bài mẫu. Một số luật tiêu biểu:

- Đề nhiều câu không biên dịch được thì 0 điểm; đề một câu không biên dịch được thì 1 điểm.
- Đề nhiều câu có câu tiên quyết sai thì các câu sau thường không được tính, với ngoại lệ quan sát được trên mẫu.
- Đề một câu trượt gần hết test thì 3 điểm, đạt dưới 40% test thì 5 điểm, còn lại 7 điểm nếu sai kết quả.
- Đề nhiều câu có câu 1 đúng: sai đúng một câu thì gán "thuật toán", sai nhiều câu thì gán "logic".

### 3.4. Hướng 1: prompting

Mỗi prompt gồm đề, code, bằng chứng chạy test, và 8 đến 10 ví dụ lấy từ bài mẫu theo độ giống. Khi đánh giá trên bài mẫu, chính bài đang xét và các bài có code trùng đều bị loại khỏi ví dụ. Mỗi bài được hỏi nhiều lần (3 đến 5 mẫu) rồi lấy đa số phiếu hoặc trung vị điểm.

| Mô hình | Vai trò | Phần cứng |
|---|---|---|
| Qwen2.5-Coder-7B-Instruct | Prompting ban đầu, nền cho fine-tune | RTX 4090 24 GB |
| Qwen3.6-27B | Nhãn, điểm, phản hồi | A100 80 GB, RTX PRO 6000 96 GB |
| DeepSeek-V4-Flash-0731 (284B, MoE) | Thử mô hình lớn hơn | B300 288 GB |

### 3.5. Hướng 2: fine-tune

Nhóm fine-tune Qwen2.5-Coder-7B-Instruct bằng QLoRA:

- Lượng tử hóa NF4, tính toán BF16; LoRA rank 16, alpha 32, dropout 0.1.
- AdamW, tốc độ học 1e-4, tích lũy gradient 4 bước, 2 epoch, seed 42.
- Ba dạng đầu ra huấn luyện chung: rubric, nhãn lỗi, phản hồi theo mức.
- Đánh giá 2-fold theo nhóm code, sau đó huấn luyện adapter cuối trên cả 32 bài.

Loss giảm từ 0.8123 xuống 0.5413 ở fold 0, từ 0.7587 xuống 0.4771 ở fold 1, và từ 0.6676 xuống 0.4434 ở adapter cuối. Mô hình chạy trên GPU thuê (RTX 4090).

### 3.6. Bộ ghép ở phiên bản tốt nhất

| Task | Cách ghép |
|---|---|
| 1 | Đề nhiều câu: luật. Đề một câu có lỗi: trung bình của luật và trung vị điểm từ mô hình 284B |
| 2 | Nhãn luật, thêm nhãn mà cả Qwen3.6-27B và DeepSeek 284B đều có ít nhất 60% phiếu ở đề một câu |
| 3 | Nhãn luật; lời phản hồi của Qwen3.6-27B, viết theo đúng nhãn sẽ nộp, cho bài biên dịch được mức 2 và 3; dòng lỗi g++ đầu tiên cho 63 bài nhiều câu lỗi biên dịch; lời của luật cho phần còn lại |

Lời của mô hình ở mức 1 và 2 phải qua bộ lọc lộ code. Đầu ra sai định dạng bị loại và hệ thống quay về dự đoán của luật.

## 4. Thiết kế thí nghiệm

Tập có nhãn quá nhỏ để tách riêng một phần kiểm tra. Nhóm dùng ba biện pháp:

1. **Đánh giá bỏ chính nó** cho prompting và 2-fold theo nhóm code cho fine-tune.
2. **Ghi tiêu chí trước khi chạy.** Từ vòng 2 với mô hình 27B, điều kiện để một thay đổi được dùng được ghi vào nhật ký trước khi có kết quả.
3. **Nộp thử có kiểm soát.** Phần lớn các bản nộp chỉ đổi một thành phần so với bản trước.

Điểm của luật trên 32 bài mẫu **không phải ước lượng độc lập**, vì luật được viết khi đã xem chính các bài này. Mọi so sánh giữa luật và mô hình trên bài mẫu đều thiên về phía luật.

## 5. Kết quả và ablation

### 5.1. Trên 32 bài mẫu

| Hệ thống | Task 1 QWK | Task 2 macro-F1 | Task 2 micro-F1 |
|---|---|---|---|
| Luật, bản đầu (có lợi thế đã xem mẫu) | 0.9818 | 0.6561 | 0.7097 |
| Luật, bản hiện tại (có lợi thế đã xem mẫu) | 0.9832 | 0.6745 | 0.7416 |
| Prompting Qwen2.5-Coder-7B | 0.9450 (đã ghép với luật) | 0.4945 | |
| QLoRA Qwen2.5-Coder-7B, 2-fold | 0.8172 | 0.4680 | 0.5250 |
| QLoRA ghép với luật | 0.9455 | | |
| Prompting Qwen3.6-27B | | 0.5040 | 0.6420 |

Fine-tune không hơn prompting trên cùng mô hình nền (0.4680 so với 0.4945). Với 32 bài huấn luyện, kết quả này không đủ để kết luận chung về fine-tune.

Ablation prompt Task 2 với Qwen3.6-27B, chạy cùng một lượt trên 21 bài mẫu khó (có lỗi, biên dịch được), 5 phiếu, bỏ chính bài đang xét. Tiêu chí ghi trước: cả macro và micro-F1 cao hơn prompt gốc, xác suất bootstrap macro tăng từ 0.8 trở lên.

| Prompt | Macro-F1 | Micro-F1 | Macro đề một câu | Xác suất macro tăng |
|---|---|---|---|---|
| Gốc: tên nhãn, 8 ví dụ giống nhất | 0.323 | 0.590 | 0.225 | |
| Thêm định nghĩa nhãn và quy tắc ca giáp ranh | 0.350 | 0.567 | 0.185 | 0.57 |
| Như trên, ví dụ phủ đủ nhãn, đổi thứ tự mỗi phiếu | 0.389 | 0.600 | 0.185 | 0.64 |
| Mô hình tự rút quy tắc từ ví dụ (kiểu APE) | 0.276 | 0.448 | 0.130 | 0.04 |

Không prompt nào đạt tiêu chí nên không được dùng. Phần tăng của dòng thứ ba chủ yếu đến từ một bài. Cả bốn prompt đều không bắt được nhãn "thuật toán" (0/4), khớp với phân tích ở mục 6.1: nhãn phụ thuộc cách giảng viên gọi tên lỗi, không chỉ phụ thuộc định nghĩa.

Task 1 trên riêng từng loại đề, mô hình chấm kiểu bỏ chính nó:

| Cách chấm | Đề nhiều câu (EX01) | Đề một câu (EX02) |
|---|---|---|
| Luật | 0.99 | 0.974 |
| Qwen3.6-27B | 0.64 | 0.822 |
| DeepSeek 284B | | 0.893 |
| Trung bình luật và 27B | | 0.938 |
| Trung bình luật và 284B | | 0.950 |

Vì vậy mô hình chỉ được dùng cho điểm ở đề một câu.

### 5.2. Task 1 trên public

| Lần nộp | Thay đổi | QWK |
|---|---|---|
| 1 | Luật ban đầu | 0.9074 |
| 10 | Nâng bài trượt gần hết test từ 4 lên 7 điểm | 0.8776 |
| 12 | Điểm giảm dần theo tỉ lệ test đạt (3, 5, 7) | 0.9174 |
| 13 | Trung bình luật và 284B | 0.9204 |
| 17 | Trung bình luật và 27B | 0.9195 |
| 19 | Chỉ hai mô hình, không có luật | 0.9157 |
| 24 | Trung bình luật và cả hai mô hình | 0.9188 |
| 25 | Như lần 13, 10 bài nhiều câu chỉ đúng câu 1: từ 6 xuống 4 điểm | **0.9268** |
| 26 | Như lần 25, 10 bài sai câu 1 nhưng có làm câu 2: từ 1 lên 3 điểm | 0.9231 |
| 32 | Như lần 25, 22 bài còn lại sai câu 1: từ 1 lên 2 điểm | 0.9231 |
| 33 | Như lần 25, 13 bài đề chuỗi sai một phần: giảm 2 điểm | 0.9194 |

Lần 10 là một giả thuyết sai nhưng có ích. Cả 7 bài mẫu cùng dạng đều được 7 điểm, song chúng đạt 41% đến 65% số test, nên không đại diện cho các bài gần như trượt hết. Điểm giảm mạnh cho thấy nhóm bài này thực tế được điểm thấp, và dẫn tới luật ở lần 12.

### 5.3. Task 2 trên public

| Lần nộp | Thay đổi | Macro-F1 |
|---|---|---|
| 1 | Luật ban đầu | 0.3409 |
| 4 | Nhãn từ QLoRA ở các bài chưa chắc | 0.2826 |
| 6 | Hiệu chỉnh ngưỡng theo tần suất nhãn của bài mẫu | 0.3151 |
| 14 | Thay bằng nhãn Qwen3.6-27B ở đề một câu | 0.3094 |
| 16 | Giữ nhãn luật, thêm nhãn cả hai mô hình đồng thuận | 0.3474 |
| 20 | Như lần 16, bỏ phần thêm "vòng lặp" và "thuật toán" | 0.3456 |
| 22 | Như lần 16, thêm quy tắc một nhãn cho đề nhiều câu | **0.3478** |
| 30 | Như lần 22, đề nhiều câu không gán "mảng/chuỗi" khi crash (17 bài) | 0.3448 |
| 31 | Như lần 22, bỏ "vòng lặp", "thuật toán", "logic" khi không mô hình nào đạt 40% phiếu (23 bài) | 0.3371 |

Mọi cách bớt hoặc thay nhãn của luật trên diện rộng đều làm giảm điểm. Thêm nhãn khi hai mô hình khác nhau cùng đồng ý thì tăng nhẹ.

### 5.4. Task 3 trên public

| Lần nộp | Thay đổi | Điểm |
|---|---|---|
| 1 | Luật ban đầu | 0.4870 |
| 7 | Bài nhiều câu lỗi biên dịch: dùng thông báo g++ | 0.4916 |
| 8 | Thêm: 12 bài mức 2 và 3 không thấy lỗi thì đoán "nhập/xuất" | 0.5069 |
| 9 | Thêm: lời của Qwen3.6-27B cho 64 bài một câu | 0.5396 |
| 15 | Đổi 64 lời đó sang mô hình 284B | 0.5358 |
| 18 | Như lần 9, thêm nhãn hai mô hình đồng thuận | 0.5351 |
| 21 | Như lần 9, tối đa 2 nhãn | 0.5366 |
| 23 | Như lần 9, quy tắc một nhãn cho đề nhiều câu | 0.5396 |
| 27 | Như lần 9, thêm lời của Qwen3.6-27B cho 61 bài nhiều câu biên dịch được | 0.5625 |
| 28 | Như lần 9, thêm lời của Qwen3.6-27B cho 12 bài một câu qua hết test chính | 0.5381 |
| 29 | Như lần 27, quy tắc một nhãn cho đề nhiều câu | 0.5686 |
| 34 | Như lần 29, 9 bài một câu mức 1: bỏ nhãn lỗi, lời "Tốt." | 0.5686 |
| 37 | Như lần 29, 72 bài lỗi biên dịch dùng lời của mô hình | 0.5259 |
| 38 | Như lần 29, 136 bài biên dịch được: mô hình viết lời theo đúng nhãn sẽ nộp | 0.5762 |
| 39 | Như lần 38, 63 bài nhiều câu lỗi biên dịch: chỉ dòng lỗi g++ đầu tiên | **0.5861** |
| 40 | Như lần 39, 61 bài nhiều câu biên dịch được: ghép lời luật trước lời mô hình | 0.5671 |
| 42 | Như lần 39, 63 bài lỗi biên dịch: thêm dòng "In function" trước dòng lỗi | 0.5770 |

Lời của mô hình đóng góp hai mức tăng lớn nhất (0.0327 ở lần 9 và 0.0229 ở lần 27). Nó không giúp ở 12 bài mà harness không thấy lỗi, có thể vì khi thiếu bằng chứng thì mô hình phải đoán nguyên nhân. Trên bài mẫu, độ giống chrF với lời giảng viên lại nghiêng về luật (0.468 so với 0.347 ở đề nhiều câu), nên chrF trên mẫu không dự báo được điểm này. Lần 40 xác nhận: ghép lời luật vào trước lời mô hình làm chrF trên 11 bài mẫu tăng từ 0.241 lên 0.351, nhưng điểm public giảm 0.0190. Đổi sang mô hình lớn gấp khoảng mười lần không giúp thêm.

**Bài lỗi biên dịch.** Đây là nhóm mà lời của mô hình gây hại: thay thông báo g++ bằng lời giải thích của mô hình làm điểm giảm 0.0427 (lần 37). Ở cả 3 bài mẫu nhiều câu lỗi biên dịch, giảng viên dán thông báo của trình biên dịch. Khi hệ thống chỉ đưa đúng dòng lỗi đầu tiên, độ giống với lời giảng viên trên 3 bài này tăng (chrF 0.623 lên 0.722, ROUGE-L 0.351 lên 0.704) và điểm public tăng 0.0099 (lần 39).

**Lời ngắn hay lời dài.** Ở đề một câu, lời của hệ thống có trung vị 213 ký tự (mức 2) và 326 ký tự (mức 3), còn 13 lời giảng viên ở các mức này có trung vị 21 và 62. Nhóm cho Qwen3.6-27B viết cả hai kiểu trên 21 bài mẫu, mỗi bài 3 lời, bỏ chính bài đó khỏi ví dụ, và đặt trước tiêu chí: chỉ dùng lời ngắn nếu cả chrF và ROUGE-L cùng tăng.

| Đề mẫu | chrF, dài / ngắn | ROUGE-L, dài / ngắn |
|---|---|---|
| EX02, một câu (10 bài) | 0.184 / 0.159 | 0.111 / 0.143 |
| EX01, nhiều câu (11 bài) | 0.241 / 0.224 | 0.158 / 0.199 |

Hai thước đo cho kết luận trái ngược, nên nhóm giữ lời dài. Kết quả này cũng cho thấy chọn metric nào sẽ quyết định kiểu phản hồi được thưởng.

### 5.5. Kích thước mô hình

| Việc | Qwen3.6-27B | DeepSeek 284B | Kết quả |
|---|---|---|---|
| Điểm Task 1, đề một câu, public | 0.9195 | 0.9204 | Gần như bằng nhau |
| Nhãn Task 2, biến thể e trên mẫu (macro/micro) | 0.666 / 0.723 | 0.641 / 0.688 | 27B hơn |
| Phản hồi Task 3, public | 0.5396 | 0.5358 | Gần như bằng nhau |

Mỗi bản chỉ nộp một lần nên nhóm không biết sai số giữa các lần chấm. Các chênh lệch vài phần nghìn không nên được đọc là khác biệt chắc chắn.

## 6. Phân tích lỗi

### 6.1. Vì sao nhãn lỗi lệch với giảng viên

Bảng dưới tính trên 21 bài mẫu có lỗi và biên dịch được, dạng đúng / thừa / sót.

| Nhãn | Giảng viên | Luật (bản đầu) | 27B | 284B |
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

- Mô hình dồn về nhãn "logic" ở chỗ giảng viên ghi "thuật toán" hoặc "hàm". Cả hai mô hình đều không tìm đúng nhãn "thuật toán" nào trong 4 bài.
- Nhãn của giảng viên bám theo điều họ viết trong lời nhận xét. Trên 28 bài có nhãn, cả 6 bài có lời nhận xét nhắc "lặp" đều có nhãn vòng lặp, còn 22 bài không nhắc thì không bài nào có. Từ khóa được chọn sau khi đọc dữ liệu nên đây là mô tả, không phải kiểm định.
- Mô hình liệt kê mọi lỗi tìm thấy, còn giảng viên chỉ gán lỗi họ chọn nói ra. Lỗi có thật trong code vẫn bị tính là nhãn thừa.

### 6.2. Bài mẫu không đại diện cho tập public

- Macro-F1 của luật giảm từ 0.656 xuống 0.341.
- Tần suất nhãn của 32 bài mẫu không chuyển được sang public (lần nộp 6).
- Kiểm chéo giữa hai đề: cách gán tốt nhất trên đề này chỉ đứng thứ 4 đến 5 trong 10 cách trên đề kia.
- Nhóm từng kết luận từ bài mẫu rằng luật gán thừa nhãn. Bản bớt nhãn (lần 14) lại giảm điểm.

### 6.3. Một dự báo sai của nhóm

Trước lượt nộp 26/12, nhóm mô phỏng nhãn thật bằng cách trộn ý kiến của luật và hai mô hình, rồi giữ các mô phỏng tái tạo được điểm đã biết. Mô phỏng dự báo lần 14 đạt 0.384, khoảng 80% từ 0.356 đến 0.415. Điểm thật là 0.3094. Giả định rằng nhãn thật nằm trong ý kiến của các mô hình là sai. Bản mô phỏng sau tính riêng từng nhãn và dùng điểm thật làm ràng buộc.

Bản sau cũng không đáng tin. Ngày 28/12 nhóm dùng mô phỏng ràng buộc bởi điểm thật để chọn bốn thay đổi, và cả bốn đều làm giảm điểm (lần 30 đến 33). Với Task 1, 40/42 chuỗi mô phỏng cho rằng nên hạ 13 bài đề chuỗi, trong khi điểm thật cho thấy mức 7 rút từ bài mẫu đã đúng. Vài điểm tổng không đủ để suy ra nhãn của từng nhóm bài.

### 6.4. Kiểu bài hệ thống còn sai

- **Bài qua hết test chính của nhóm nhưng giảng viên vẫn thấy lỗi.** Có 12 bài public thuộc mức 2 và 3 mà harness không thấy lỗi nào.
- **Đề nhiều câu có câu 1 sai.** Luật cho 32 bài public 1 điểm, trong khi trên mẫu điểm của nhóm này dao động từ 1 đến 9.
- **Chiều edge_case.** Bản nộp lần 24 khớp 82.0% số bài, trong khi hai trong ba nhóm đầu bảng khớp 89.6%.
- **Nhãn hiếm.** Hệ thống không có tín hiệu riêng cho "style".

## 7. Vấn đề của dữ liệu và metric

### 7.1. Mức phản hồi làm lộ điểm

Trên EX02, cả 4 bài mức 1 đều được 10 điểm và không bài mức 2 hay 3 nào được 10. Trên 204 bài một câu của tập public, 83/115 bài mức 1 (72%) qua mọi test của nhóm, kể cả test biên và định dạng, so với 13/89 bài mức 2 và 3 (15%). Hệ thống dùng trường này cho Task 1 hoặc 2 sẽ có lợi thế không đến từ việc đọc code.

**Đề xuất:** gán mức phản hồi độc lập với điểm, hoặc cấm rõ việc dùng trường này ở Task 1 và 2.

### 7.2. Nhãn "biên dịch được" lệch với trình biên dịch

Trên bảng Task 1 sáng 26/12, 8/13 nhóm có bài nộp, kể cả ba nhóm đầu, có cùng độ khớp chiều `compilable` là 0.9177, tức lệch 27/328 bài. Bản nộp của nhóm dựa vào g++ cũng cho đúng con số này. Nhiều nhóm độc lập cùng ra một con số cho thấy nguyên nhân nhiều khả năng nằm ở nhãn, không ở hệ thống. Nhóm chưa xác định được đó là những bài nào, vì nhãn public không công bố.

**Đề xuất:** ban tổ chức đối chiếu chiều `compilable` với kết quả biên dịch thật và công bố phiên bản trình biên dịch.

### 7.3. Nhãn lỗi không nhất quán

Bảy bài EX02 cùng được 7 điểm có bảy bộ nhãn khác nhau. Độ trùng Jaccard trung bình giữa hai bài bất kỳ trong nhóm là 0.21. Hai bài cùng sai ở hàm tính lũy thừa, một bài mang nhãn "thuật toán", bài kia mang nhãn "hàm" và "logic".

**Đề xuất:** viết định nghĩa phân biệt bốn nhãn logic, thuật toán, hàm và vòng lặp, và cho hai người gán lại một phần để đo độ đồng thuận.

### 7.4. Điểm không theo chính sách của đề

Đề EX01 ghi câu 1 sai thì các câu sau không được chấm. Ba bài mẫu bị nhận xét sai câu 1 vẫn được 6, 7 và 9 điểm. Khi quy 15 bài EX01 ra điểm theo trọng số và chính sách trong đề, dựa trên nhận xét của giảng viên, QWK với điểm thật chỉ là 0.589.

### 7.5. Macro-F1 với nhãn hiếm

Trong bài mẫu, "edge case" không xuất hiện lần nào và "mảng/chuỗi" xuất hiện một lần, nhưng mỗi nhãn chiếm 10% điểm. Một hai bài đúng hay sai ở nhãn hiếm có thể đổi thứ hạng.

**Đề xuất:** công bố kèm micro-F1, số bài của từng nhãn và khoảng tin cậy bootstrap.

### 7.6. Các điểm khác

- `compile_log` rỗng và `test_report` null ở cả 360 bài.
- `max_score` trong `exams.json` của bộ mẫu là 2.5 cho cả bốn câu EX01, còn đề bài ghi 1/4/2/3.
- Một bài EX02 bị comment toàn bộ, bỏ comment vẫn sai 13/26 test của nhóm, nhưng được 10 điểm.
- Bộ mẫu Task 3 cho sẵn nhãn lỗi ở đầu vào, trong khi đề và tập public yêu cầu tự chẩn đoán.

## 8. Chi phí và khả năng triển khai

| Lượt | GPU | Chi phí ước tính (USD) |
|---|---|---|
| Fine-tune QLoRA và prompting 7B | RTX 4090 | 0.39 |
| Đánh giá 27B trên bài mẫu | A100 SXM | 0.74 |
| Các lượt 27B trên public | RTX PRO 6000 | 5.7 |
| Mô hình 284B | B300 | 4.7 |
| 27B viết phản hồi cho đề nhiều câu, 28/12 | RTX PRO 6000 | 0.8 |
| 27B viết phản hồi cho bài lỗi biên dịch và theo nhãn, thử lời ngắn, 28/12 | RTX PRO 6000 | 1.8 |
| Ablation prompt Task 2 bằng 27B, 29/12 | RTX PRO 6000 | 1.5 |
| Chưa khớp được với lượt nào | | 0.3 |
| **Tổng, theo số dư tài khoản** | | **khoảng 15.9** |

Các con số suy từ chênh lệch số dư tài khoản, không phải hóa đơn chi tiết. [CẦN ĐIỀN: tài khoản còn có một máy A40 chạy từ tối 28/12 đến sáng 29/12, khoảng 5.4 USD, chưa rõ dùng cho việc gì.]

Phần luật và harness chạy trên CPU, khoảng 9 phút cho 328 bài với 2 nhân. Phần này đạt 0.9174 ở Task 1, tức gần bằng bản tốt nhất. Phần mô hình 284B tốn khoảng 4.7 USD để thêm 0.003 QWK, nên không đáng dùng trong thực tế. Lời phản hồi của mô hình 27B là phần đáng chi tiền nhất.

Hệ thống phù hợp làm trợ lý cho giảng viên: xếp nhóm bài, gợi ý điểm và nháp phản hồi. Nhóm không khuyến nghị dùng nó để quyết định điểm chính thức.

## 9. Hạn chế

- Tập có nhãn chỉ có 32 bài từ 2 đề. Mọi kết luận trên bài mẫu đều yếu.
- Một số quyết định dựa trên điểm public, ví dụ luật điểm ở lần 12 và ngưỡng thêm nhãn ở lần 16. Điểm private có thể thấp hơn.
- Harness cần bộ test cho từng đề. Khi bỏ tín hiệu test để giả lập đề lạ, QWK trên bài mẫu giảm từ 0.9818 xuống 0.3198. Bộ sinh test tự động cho đề mới khớp với test viết tay ở mức QWK 0.948 cho đề một câu và 0.928 cho đề nhiều câu. Đây là độ khớp giữa hai hệ thống của nhóm, không phải với giảng viên.
- Công thức chấm lời phản hồi của Task 3 chưa công bố, nên nhóm không đo được chất lượng lời trước khi nộp.
- Bộ lọc lộ code dựa trên biểu thức chính quy, không bảo đảm tuân thủ mức về mặt sư phạm.

## 10. Tái lập

```bash
bash run_best.sh   # một lệnh: harness, hai mô hình, ghép, kiểm định dạng
bash run.sh        # chỉ harness và luật, CPU
bash run_llm.sh    # QLoRA và prompting 7B, GPU từ 24 GB
bash run_private.sh <thư mục dữ liệu> <tên>   # đề mới
```

- Code sinh viên chỉ chạy trong container cách ly (`run_docker.sh`).
- Seed 42 cho harness, huấn luyện và vLLM; seed theo mã bài cho từng lần lấy mẫu.
- `src/validate.py` kiểm định dạng trước khi nộp. `tests/` có 14 kiểm thử.
- Với tín hiệu và đầu ra mô hình đã lưu, `run_best.sh` cho dự đoán trùng 328/328 bài với file đã nộp ở cả ba task. Khi sinh lại bằng GPU, kết quả có thể lệch nhẹ.
- Chạy lại harness từ đầu trong container ngày 28/12: 32 bài mẫu cho dự đoán giống hệt. Trên 328 bài public, 2 bài lệch ở Task 1 và 5 bài lệch ở Task 2 và Task 3, vì code sinh viên có hành vi không xác định (ví dụ đọc biến chưa khởi tạo) nên mỗi lần chạy lỗi một kiểu. Vì vậy nhóm lưu file tín hiệu đã dùng để nộp. [CẦN LÀM: chạy lại phần GPU từ đầu]

| Mô hình | Phiên bản |
|---|---|
| Qwen/Qwen2.5-Coder-7B-Instruct | `c03e6d358207e414f1eca0bb1891e29f1db0e242` |
| Qwen/Qwen3.6-27B | `1cda14dd71a3f47115850eb790f416f165da1cb5` |
| deepseek-ai/DeepSeek-V4-Flash-0731 | `7872f01b1d1fe23eabc4c98b48bffcef5a386062` |

## 11. Kết luận

Trên bài toán này, chạy code và đọc kết quả là nguồn tín hiệu mạnh nhất cho việc chấm điểm. Mô hình ngôn ngữ giúp rõ nhất ở lời phản hồi. Khó khăn lớn nhất không phải là tìm lỗi trong code, mà là đoán giảng viên sẽ gọi lỗi đó bằng nhãn nào, khi chính các nhãn chưa nhất quán. Hướng tiếp theo có giá trị nhất là thêm dữ liệu có nhãn từ nhiều đề hơn và định nghĩa nhãn rõ hơn, trước khi dùng mô hình lớn hơn.

[CẦN ĐIỀN: kết quả private sau khi công bố]

## Phụ lục A. Bảng đóng góp

| Thành viên | Phần việc | Tỉ lệ | Xác nhận |
|---|---|---|---|
| [CẦN ĐIỀN] | [CẦN ĐIỀN] | [CẦN ĐIỀN] | [CẦN ĐIỀN] |

## Phụ lục B. Công cụ LLM đã dùng để hỗ trợ

- **Claude:** viết mã, phân tích dữ liệu, chạy thí nghiệm GPU, thao tác nộp bài, soạn bản nháp báo cáo này.
- **Codex:** rà yêu cầu, sửa mã, kiểm thử, quản lý GPU và thao tác nộp bài trong giai đoạn đầu.
- [CẦN ĐIỀN: công cụ khác mà thành viên đã dùng]
