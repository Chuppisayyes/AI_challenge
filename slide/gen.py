import json
S={}
def slide(i,html,note,cls='',tr=''):
    S[i]=f'<section id="{i}" lang="vi"{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}>\n{html.strip()}\n<aside>{note}</aside>\n</section>\n'

slide('cover','''
<div style="position:absolute;left:128px;top:200px;width:980px;display:flex;flex-direction:column;gap:40px">
<h1>Chấm điểm và phản hồi tự động cho bài C++ của sinh viên</h1>
<p style="color:#B9C3D3">Đồ án môn Large Language Model</p>
<p>[Tên nhóm]<br>[Họ tên và mã học viên từng thành viên]</p>
</div>
<div style="position:absolute;left:1190px;top:250px;width:602px;box-sizing:border-box;background:#F7F7F2;border-radius:8px;padding:40px;display:flex;flex-direction:column;gap:14px">
<p class="mono" style="font-size:24px;color:#17233A">int tong = 0;</p>
<p class="mono" style="font-size:24px;color:#B8321F;font-weight:700">for (int i = 0; i &lt;= n; i++)</p>
<p class="mono" style="font-size:24px;color:#17233A">&#160;&#160;tong += a[i];</p>
<p class="mono" style="font-size:24px;color:#17233A">cout &lt;&lt; tong;</p>
<hr style="border-top:2px solid #C9D0C8;width:522px;margin:14px 0">
<p style="font-size:24px;color:#B8321F;font-weight:700">Lỗi vòng lặp</p>
<p style="font-size:24px;color:#17233A">Em xem lại điều kiện dừng: mảng có n phần tử thì chỉ số cuối là bao nhiêu?</p>
</div>
<p style="position:absolute;left:1190px;top:740px;width:602px;font-size:24px;color:#B9C3D3">Ví dụ minh họa, không phải bài của sinh viên</p>
''','Chào thầy và các bạn. Nhóm trình bày hệ thống nhận một bài C++ của sinh viên, cho điểm theo rubric, gán nhãn lỗi và viết lời phản hồi tiếng Việt. Đoạn code trên bìa do nhóm tự viết để minh họa.','dark')

def col(t,h,rows): return f'<div class="col"><p class="tag">{t}</p><h3>{h}</h3>'+''.join(f'<p>{r}</p>' for r in rows)+'</div>'
slide('bai-toan','<h2>Mỗi bài nộp cần trả lời ba câu hỏi</h2>\n<p class="lead">Đầu vào chung là đề bài và code. Task 3 có thêm mức phản hồi từ 1 (gợi ý nhẹ) đến 4 (lời giải mẫu).</p>\n<div class="cols">\n'+
 col('Task 1','Được mấy điểm?',['Sáu chiều rubric, tổng từ 0 đến&#160;10','<b>Đo bằng</b> QWK trên tổng điểm'])+'\n'+
 col('Task 2','Sai ở đâu?',['Tập con của 10 nhãn lỗi, có thể rỗng','<b>Đo bằng</b> macro-F1, nên nhãn hiếm nặng bằng nhãn phổ biến'])+'\n'+
 col('Task 3','Nói với sinh viên thế nào?',['Nhãn lỗi và lời phản hồi tiếng Việt','<b>Đo bằng</b> tuân thủ mức và độ đúng của chẩn đoán'])+
 '\n</div>\n<p class="note">Nhóm không dùng lời nhận xét của giảng viên cho Task 1 và 2, không gán nhãn tay bài thi. Nhóm cũng tự cấm dùng mức phản hồi ở hai task này, vì mức đó làm lộ điểm.</p>',
 'Ba task đi từ chấm, đến chẩn đoán, đến giao tiếp với sinh viên. Điểm cần nhớ là macro-F1 cho mọi nhãn trọng số như nhau. Ràng buộc cuối do nhóm tự đặt, lý do nằm ở phần vấn đề dữ liệu.')

def bar(y,w,lab,n,c,extra):
    return f'''<p style="position:absolute;left:128px;top:{y+14}px;width:330px;font-weight:600">{lab}</p>
<div style="position:absolute;left:470px;top:{y}px;width:{w}px;height:72px;background:{c};border-radius:4px"></div>
<p style="position:absolute;left:{470+w+24}px;top:{y+10}px;width:110px;font-size:36px;line-height:1.4;font-weight:700">{n}</p>
<p class="small" style="position:absolute;left:470px;top:{y+82}px;width:1200px">{extra}</p>'''
slide('du-lieu','<h2>Chỉ 32 bài có nhãn, lấy từ hai đề</h2>\n<p class="lead">Nhóm phải dự đoán cho những đề chưa từng thấy bài được chấm.</p>\n'+
 bar(320,95,'Bài mẫu',32,'#B8321F','2 đề, có điểm, nhãn và lời nhận xét của giảng viên')+'\n'+
 bar(480,974,'Tập public',328,'#1F5FA8','6 đề, 76 bài không biên dịch được')+'\n'+
 bar(640,1104,'Còn lại',372,'#8A95A6','7 đề, chưa phát code; nhóm đoán đây là tập private')+
 '\n<p style="position:absolute;left:128px;top:812px;width:1664px">Log biên dịch và báo cáo test đi kèm đều trống ở cả 360 bài, nên nhóm tự biên dịch và tự viết test.</p>',
 'Đây là ràng buộc chi phối mọi quyết định. 32 bài mẫu chỉ thuộc hai đề. Không bài mẫu nào được 4 hoặc 5 điểm, và nhãn edge case không xuất hiện lần nào. Con số 372 lấy từ danh sách mức phản hồi, ban tổ chức chưa xác nhận đó là tập private.')

slide('ket-qua','''<h2>Task 3 tăng nhiều nhất, Task 2 gần như đứng yên</h2>
<p class="lead">Điểm public. Hạng trong 15 nhóm, tính lúc 13:30 ngày 29/12/2026.</p>
<table>
<tr><th style="width:36%">Task</th><th style="width:18%;text-align:right">Chỉ luật</th><th style="width:18%;text-align:right">Bản tốt nhất</th><th style="width:14%;text-align:right">Tăng</th><th style="width:14%;text-align:right">Hạng</th></tr>
<tr><td>1. Chấm điểm (QWK)</td><td>0.9074</td><td><b>0.9268</b></td><td>0.0194</td><td>6</td></tr>
<tr><td>2. Nhãn lỗi (macro-F1)</td><td>0.3409</td><td><b>0.3478</b></td><td>0.0069</td><td>12</td></tr>
<tr><td>3. Phản hồi (điểm ban tổ chức)</td><td>0.4870</td><td><b>0.5861</b></td><td>0.0991</td><td>4</td></tr>
</table>
<div class="cols" style="margin-top:64px">
<div style="flex:1;display:flex;flex-direction:column;gap:12px"><h3>Nhờ đâu</h3><p>Chạy code bằng bộ test cho tín hiệu mạnh nhất. Mô hình giúp rõ nhất khi viết lời phản hồi.</p></div>
<div style="flex:1;display:flex;flex-direction:column;gap:12px"><h3>Vướng ở đâu</h3><p>Luật đạt macro-F1 0.656 trên bài mẫu nhưng chỉ 0.341 trên public.</p></div>
</div>''','Nói kết quả trước để thầy và các bạn nắm. Hạng của Task 3 tính theo bản tốt nhất 0.5861. Xếp hạng chính thức lấy theo tập private nên các con số này chỉ để tham khảo. [Cập nhật điểm và hạng cuối sau 23:59 ngày 30/12]')

def box(x,y,w,h,t,s,bg='#E6EAE4',fg='#17233A',sc='#475167'):
    return f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;background:{bg};border-radius:8px;padding:28px;display:flex;flex-direction:column;gap:10px;justify-content:center"><h3 style="font-size:28px;color:{fg}">{t}</h3><p style="font-size:24px;line-height:1.35;color:{sc}">{s}</p></div>'
def con(a,b,c,d,r='straight'): return f'<x-connector x1="{a}" y1="{b}" x2="{c}" y2="{d}" head="end" route="{r}" style="color:#475167;border-width:3px"></x-connector>'
slide('he-thong','<h2>Chạy code trước, hỏi mô hình sau</h2>\n<p class="lead">Mô hình chỉ được dùng ở những chỗ có bằng chứng là nó giúp được.</p>\n'+'\n'.join([
 box(128,450,250,180,'Bài nộp','Đề và code C++'),
 box(458,430,330,220,'Harness','Biên dịch, chạy test trong container cách ly','#17233A','#F7F7F2','#D5DBE5'),
 box(888,320,430,190,'Luật','Đổi kết quả chạy thành điểm và nhãn'),
 box(888,570,430,190,'Mô hình ngôn ngữ','8 đến 10 ví dụ giống nhất, hỏi 3 đến 5 lần rồi bỏ phiếu'),
 box(1418,430,374,220,'Bộ ghép','Ghép theo từng task, lọc lộ code, kiểm định dạng','#1F5FA8','#FFFFFF','#EAF1F9'),
 con(378,540,458,540),con(788,500,888,415,'elbow'),con(788,580,888,665,'elbow'),con(1318,415,1418,500,'elbow'),con(1318,665,1418,580,'elbow')])+
 '\n<p style="position:absolute;left:128px;top:812px;width:1664px">Mỗi đề một câu có 20 đến 29 test. Đề nhiều câu có chương trình chạy riêng từng câu, để lỗi ở câu 1 không che kết quả các câu sau.</p>',
 'Đi theo chiều mũi tên. Harness biên dịch và chạy từng bài với test do nhóm viết hoặc sinh ra. Kết quả đi vào luật và cũng đi vào prompt làm bằng chứng. Bộ ghép khác nhau theo task: Task 1 lấy trung bình luật và mô hình ở đề một câu, Task 2 giữ nhãn luật rồi thêm nhãn cả hai mô hình đồng ý, Task 3 dùng lời của mô hình cho bài biên dịch được ở mức 2 và 3. Đầu ra hỏng thì quay về luật.')

slide('hai-huong','''<h2>Fine-tune không hơn prompting khi chỉ có 32 bài</h2>
<p class="lead">Cùng mô hình nền Qwen2.5-Coder-7B, đo trên 32 bài mẫu, bài đang chấm không nằm trong ví dụ hay tập huấn luyện.</p>
<table>
<tr><th style="width:34%">Hệ thống</th><th style="width:22%;text-align:right">Task 1, một mình</th><th style="width:22%;text-align:right">Task 1, ghép với luật</th><th style="width:22%;text-align:right">Task 2 macro-F1</th></tr>
<tr><td>Prompting few-shot</td><td>không đo</td><td>0.9450</td><td><b>0.4945</b></td></tr>
<tr><td>QLoRA, kiểm chéo 2-fold</td><td>0.8172</td><td><b>0.9455</b></td><td>0.4680</td></tr>
<tr><td>Luật, đã xem trước bài mẫu</td><td>0.9832</td><td></td><td>0.6745</td></tr>
</table>
<div class="cols" style="margin-top:56px">
<div style="flex:1;display:flex;flex-direction:column;gap:12px"><h3>Cấu hình QLoRA</h3><p>NF4, rank 16, alpha 32, tốc độ học 1e-4, 2 epoch, seed 42, một RTX 4090.</p></div>
<div style="flex:1;display:flex;flex-direction:column;gap:12px"><h3>Cách đọc bảng</h3><p>Luật được viết khi đã xem 32 bài này, nên điểm của luật không phải ước lượng độc lập.</p></div>
</div>''','Đề yêu cầu so sánh ít nhất hai hướng. Hai hướng gần như ngang nhau ở Task 1 sau khi ghép với luật, prompting nhỉnh hơn ở Task 2. Với 32 bài huấn luyện, nhóm không kết luận chung rằng fine-tune kém. Sau đó nhóm đi tiếp với prompting trên mô hình 27B và 284B.')

def dots(rows,lo,hi,ticks,step,y0=310):
    X0,X1=1000,1500; o=[]
    for k,(n,l,v,s) in enumerate(rows):
        y=y0+k*step; x=X0+(v-lo)/(hi-lo)*(X1-X0); c={'giữ':'#1F5FA8','bỏ':'#B8321F','gốc':'#17233A'}[s]
        o.append(f'<p class="small mono" style="position:absolute;left:128px;top:{y}px;width:60px">{n}</p>')
        o.append(f'<p style="position:absolute;left:196px;top:{y-3}px;width:780px;font-size:26px;white-space:nowrap">{l}</p>')
        o.append(f'<div style="position:absolute;left:{X0}px;top:{y+16}px;width:{X1-X0}px;height:2px;background:#C9D0C8"></div>')
        o.append(f'<x-shape kind="ellipse" style="position:absolute;left:{x-11:.0f}px;top:{y+6}px;width:22px;height:22px;background:{c}"></x-shape>')
        o.append(f'<p class="mono" style="position:absolute;left:1540px;top:{y-3}px;width:252px;font-size:26px;white-space:nowrap;color:{c};font-weight:700">{v:.4f} {s}</p>')
    yb=y0+len(rows)*step
    for t in ticks:
        x=X0+(t-lo)/(hi-lo)*(X1-X0)
        o.append(f'<p class="small mono" style="position:absolute;left:{x-50:.0f}px;top:{yb}px;width:100px;text-align:center">{t:.2f}</p>')
    o.append(f'<p class="small" style="position:absolute;left:128px;top:{yb}px;width:800px">Số đầu dòng là lần nộp. Trục không bắt đầu từ 0.</p>')
    return '\n'.join(o)
slide('task1','<h2>Task 1: luật chấm tốt, mô hình chỉ thêm một chút</h2>\n<p class="lead">QWK trên public sau từng thay đổi.</p>\n'+dots([
 (1,'Luật ban đầu',.9074,'gốc'),(10,'Bài trượt gần hết test: từ 4 lên 7 điểm',.8776,'bỏ'),(12,'Điểm giảm dần theo tỉ lệ test đạt',.9174,'giữ'),
 (13,'Trung bình luật và mô hình 284B',.9204,'giữ'),(19,'Chỉ hai mô hình, không có luật',.9157,'bỏ'),
 (25,'10 bài nhiều câu chỉ đúng câu 1: từ 6 xuống 4 điểm',.9268,'giữ'),(26,'10 bài sai câu 1 nhưng làm câu 2: từ 1 lên 3 điểm',.9231,'bỏ')],.87,.93,[.87,.90,.93],74),
 'Lần 10 là một giả thuyết sai nhưng có ích. Cả 7 bài mẫu cùng dạng đều được 7 điểm, nhưng chúng đạt từ 41 đến 65 phần trăm test, nên không đại diện cho bài trượt gần hết. Điểm rơi mạnh dẫn tới luật ở lần 12. Mô hình 284B chỉ thêm 0.003.')
slide('task3','<h2>Task 3: lời của mô hình tạo ra hai mức tăng lớn nhất</h2>\n<p class="lead">Điểm public. Ở bài lỗi biên dịch thì ngược lại: dán đúng dòng lỗi g++ tốt hơn lời mô hình.</p>\n'+dots([
 (1,'Luật ban đầu',.4870,'gốc'),(9,'Qwen3.6-27B viết lời cho 64 bài một câu',.5396,'giữ'),(15,'Đổi 64 lời đó sang mô hình 284B',.5358,'bỏ'),
 (27,'Qwen3.6-27B viết lời cho 61 bài nhiều câu',.5625,'giữ'),(37,'Mô hình viết lời cho 72 bài lỗi biên dịch',.5259,'bỏ'),
 (38,'Mô hình viết lời theo đúng nhãn sẽ nộp',.5762,'giữ'),(39,'Lỗi biên dịch: chỉ dòng lỗi g++ đầu tiên',.5861,'giữ'),(40,'Ghép lời luật vào trước lời mô hình',.5671,'bỏ')],.48,.60,[.48,.54,.60],67),
 'Lần 9 tăng 0.0327 so với bản ngay trước, lần 27 tăng 0.0229. Mô hình lớn gấp khoảng mười lần không viết tốt hơn theo thước đo này. Lần 40 cho thấy thước đo trên bài mẫu có thể đánh lừa: chrF trên 11 bài mẫu tăng từ 0.241 lên 0.351 nhưng điểm public giảm.')
slide('task2','<h2>Task 2: bớt hay thay nhãn của luật đều làm giảm điểm</h2>\n<p class="lead">Macro-F1 trên public. Chỉ thêm nhãn khi hai mô hình cùng đồng ý mới tăng, và tăng rất nhẹ.</p>\n'+dots([
 (1,'Luật ban đầu',.3409,'gốc'),(4,'Nhãn từ QLoRA ở các bài chưa chắc',.2826,'bỏ'),(6,'Chỉnh ngưỡng theo tần suất nhãn của bài mẫu',.3151,'bỏ'),
 (14,'Thay bằng nhãn Qwen3.6-27B ở đề một câu',.3094,'bỏ'),(16,'Giữ luật, thêm nhãn hai mô hình đồng thuận',.3474,'giữ'),
 (22,'Thêm quy tắc một nhãn cho đề nhiều câu',.3478,'giữ'),(31,'Bỏ ba nhãn khi không mô hình nào đạt 40% phiếu',.3371,'bỏ')],.27,.36,[.27,.30,.33,.36],74),
 'Đây là task nhóm yếu nhất. Mọi cách sửa trên diện rộng đều thua luật ban đầu. Mỗi bản chỉ nộp một lần nên chênh lệch vài phần nghìn, như giữa lần 16 và 22, không nên đọc là khác biệt chắc chắn.')

slide('prompt','''<h2>Ba kiểu prompt mới không vượt được tiêu chí đặt trước</h2>
<p class="lead">Task 2, Qwen3.6-27B, 21 bài mẫu có lỗi và biên dịch được, 5 phiếu mỗi bài, bỏ chính bài đang xét.</p>
<table style="margin-top:36px">
<tr><th style="width:44%">Prompt</th><th style="width:13%;text-align:right">Macro-F1</th><th style="width:13%;text-align:right">Micro-F1</th><th style="width:15%;text-align:right">Đề một câu</th><th style="width:15%;text-align:right">P(tăng)</th></tr>
<tr><td>Gốc: tên nhãn, 8 ví dụ giống nhất</td><td>0.323</td><td>0.590</td><td><b>0.225</b></td><td></td></tr>
<tr><td>Thêm định nghĩa nhãn và quy tắc giáp ranh</td><td>0.350</td><td>0.567</td><td>0.185</td><td>0.57</td></tr>
<tr><td>Thêm ví dụ phủ đủ nhãn, đổi thứ tự</td><td><b>0.389</b></td><td><b>0.600</b></td><td>0.185</td><td>0.64</td></tr>
<tr><td>Mô hình tự rút quy tắc từ ví dụ</td><td>0.276</td><td>0.448</td><td>0.130</td><td>0.04</td></tr>
</table>
<div class="cols" style="margin-top:44px">
<div style="flex:1;display:flex;flex-direction:column;gap:12px"><h3>Tiêu chí ghi trước khi chạy</h3><p>Cả macro và micro-F1 cao hơn prompt gốc, xác suất bootstrap từ 0.8 trở lên.</p></div>
<div style="flex:1;display:flex;flex-direction:column;gap:12px"><h3>Vì sao không dùng dòng thứ ba</h3><p>Phần tăng chủ yếu đến từ một bài, và nó kém hơn ở đề một câu, nơi hệ thống dùng nhãn của mô hình.</p></div>
</div>''','Ba kiểu mới lấy từ kỹ thuật thầy dạy ở buổi 8: định nghĩa nhãn kèm quy tắc cho ca giáp ranh, ví dụ phủ đủ nhãn với thứ tự khác nhau ở mỗi phiếu, và để mô hình tự rút quy tắc. Nhóm ghi tiêu chí trước rồi mới chạy, nên không nộp dù một dòng nhìn cao hơn.')

slide('nhan','''<h2>Mô hình thấy lỗi nhưng gọi tên khác giảng viên</h2>
<p class="lead">Số bài mỗi hệ thống gán đúng nhãn, trên 21 bài mẫu có lỗi và biên dịch được.</p>
<table>
<tr><th style="width:28%">Nhãn của giảng viên</th><th style="width:18%;text-align:right">Số bài</th><th style="width:18%;text-align:right">Luật</th><th style="width:18%;text-align:right">Qwen 27B</th><th style="width:18%;text-align:right">DeepSeek 284B</th></tr>
<tr><td>Logic</td><td>11</td><td>11</td><td>10</td><td>8</td></tr>
<tr><td>Vòng lặp</td><td>5</td><td>2</td><td>3</td><td>2</td></tr>
<tr><td>Hàm</td><td>5</td><td>5</td><td>1</td><td>3</td></tr>
<tr><td>Thuật toán</td><td>4</td><td>2</td><td style="color:#B8321F"><b>0</b></td><td style="color:#B8321F"><b>0</b></td></tr>
</table>
<div class="cols" style="margin-top:48px">
<div style="flex:1;display:flex;flex-direction:column;gap:12px"><h3>Dồn về “logic”</h3><p>Mô hình chọn “logic” ở chỗ giảng viên ghi “thuật toán” hoặc “hàm”.</p></div>
<div style="flex:1;display:flex;flex-direction:column;gap:12px"><h3>Liệt kê quá nhiều</h3><p>Mô hình nêu mọi lỗi tìm thấy, còn giảng viên chỉ gán lỗi họ chọn nói ra.</p></div>
</div>''','Lỗi có thật trong code vẫn bị tính là nhãn thừa nếu giảng viên không nhắc tới. Trên bài mẫu, cả 6 bài có lời nhận xét nhắc chữ lặp đều có nhãn vòng lặp, còn 22 bài không nhắc thì không bài nào có. Từ khóa này được chọn sau khi đọc dữ liệu nên chỉ là mô tả. Cột luật dùng bản đầu tiên.')

def iss(n,h,t,p): return f'<div style="display:flex;gap:32px"><p class="big red" style="width:260px;white-space:nowrap">{n}</p><div style="flex:1;display:flex;flex-direction:column;gap:8px"><h3 style="font-size:30px">{h}</h3><p style="font-size:26px">{t}</p><p class="small"><b>Đề xuất:</b> {p}</p></div></div>'
slide('van-de','<h2>Bốn vấn đề đo được trong dữ liệu</h2>\n<div style="display:grid;grid-template-columns:1fr 1fr;gap:64px 56px;margin-top:64px">\n'+'\n'.join([
 iss('72%','Mức phản hồi làm lộ điểm','72% bài mức 1 qua mọi test của nhóm, so với 15% ở mức 2 và 3.','gán mức độc lập với điểm, hoặc cấm dùng ở Task 1 và 2.'),
 iss('27/328','Nhãn biên dịch lệch với g++','8/13 nhóm cùng khớp đúng 0.9177 ở chiều này, tức cùng lệch 27 bài.','đối chiếu lại với trình biên dịch và công bố phiên bản.'),
 iss('0.21','Nhãn lỗi không nhất quán','Bảy bài cùng 7 điểm có bảy bộ nhãn khác nhau, Jaccard trung bình 0.21.','viết định nghĩa nhãn, cho hai người gán lại một phần.'),
 iss('0.589','Điểm lệch chính sách của đề','QWK giữa điểm thật và điểm tính theo trọng số, chính sách đề EX01.','ghi rõ ngoại lệ khi câu tiên quyết sai.')])+'\n</div>',
 'Phần này nhắm vào điểm thưởng của đề. 72 phần trăm là 83 trên 115 bài mức 1, 15 phần trăm là 13 trên 89 bài mức 2 và 3, tính trên các đề một câu của tập public. Ở nhãn biên dịch, nhiều nhóm độc lập cùng ra một con số nên nguyên nhân nhiều khả năng nằm ở nhãn, nhưng nhóm chưa xác định được đó là bài nào. Ngoài ra, nhãn edge case không có trong bài mẫu mà vẫn chiếm 10 phần trăm điểm macro-F1.')

cost=[('27B, các lượt trên public',5.7),('Mô hình 284B',4.7),('27B viết phản hồi, 28/12',2.6),('27B thử prompt Task 2, 29/12',1.5),('27B trên bài mẫu',.74),('QLoRA và prompting 7B',.39),('Chưa khớp được với lượt nào',.3)]
h=''
for k,(l,v) in enumerate(cost):
    y=320+k*68; w=round(v*78)
    h+=f'<p style="position:absolute;left:128px;top:{y}px;width:430px;font-size:26px;white-space:nowrap">{l}</p>\n<div style="position:absolute;left:570px;top:{y+2}px;width:{w}px;height:36px;background:{"#1F5FA8" if k!=6 else "#8A95A6"};border-radius:4px"></div>\n<p class="mono" style="position:absolute;left:{570+w+16}px;top:{y}px;width:90px;font-size:26px">{v:.2f}</p>\n'
slide('chi-phi','<h2>Cả đồ án tốn khoảng 15.9 USD tiền GPU</h2>\n<p class="lead">USD, suy từ chênh lệch số dư tài khoản thuê máy.</p>\n'+h+'''<div style="position:absolute;left:1210px;top:310px;width:582px;box-sizing:border-box;background:#E6EAE4;border-radius:8px;padding:40px;display:flex;flex-direction:column;gap:18px">
<h3>Phần đáng tiền nhất</h3>
<p style="font-size:26px">Luật và harness chạy trên CPU, khoảng 9 phút cho 328 bài, đã đạt 0.9174 ở Task 1.</p>
<p style="font-size:26px">Mô hình 284B tốn 4.7 USD để thêm 0.003 QWK.</p>
<p style="font-size:26px">Lời phản hồi của mô hình 27B đáng chi nhất.</p>
</div>
<p style="position:absolute;left:128px;top:832px;width:1664px"><b>Tái lập:</b> một lệnh run_best.sh, seed 42, phiên bản mô hình cố định. Từ tín hiệu đã lưu, kết quả trùng 328/328 bài ở cả ba task.</p>''',
 'Nếu triển khai thật, phần CPU gần như đủ cho việc chấm điểm, còn mô hình 27B dùng để viết nháp phản hồi. Khi chạy lại từ đầu, vài bài có thể lệch vì code sinh viên có hành vi không xác định, nên nhóm lưu lại file tín hiệu. [Cần điền: máy A40 tối 28/12, khoảng 5.4 USD, có thuộc đồ án không]')

slide('ket-luan','''<h1 style="font-size:64px;line-height:1.2;width:1500px">Tìm ra lỗi đã khó, đoán giảng viên gọi lỗi đó là gì còn khó hơn</h1>
<div class="cols" style="margin-top:88px">
<div style="flex:1;display:flex;flex-direction:column;gap:16px"><h3>Kết luận</h3><p>Chạy code là tín hiệu mạnh nhất để chấm điểm. Mô hình giúp rõ nhất ở lời phản hồi.</p></div>
<div style="flex:1;display:flex;flex-direction:column;gap:16px"><h3>Hạn chế</h3><p>Chỉ có 32 bài nhãn từ hai đề. Vài quyết định dựa trên điểm public, nên điểm private có thể thấp hơn.</p></div>
<div style="flex:1;display:flex;flex-direction:column;gap:16px"><h3>Bước tiếp theo</h3><p>Thêm bài có nhãn từ nhiều đề và định nghĩa nhãn rõ hơn, trước khi dùng mô hình lớn hơn.</p></div>
</div>
<p style="position:absolute;left:128px;top:850px;width:1500px;color:#B9C3D3">Hệ thống phù hợp làm trợ lý nháp cho giảng viên, chưa nên tự quyết định điểm chính thức.</p>''',
 'Chốt lại ba ý rồi mời câu hỏi. Khi bỏ tín hiệu test để giả lập đề lạ, QWK trên bài mẫu rơi từ 0.98 xuống 0.32, nên đề mới bắt buộc phải có bộ test. [Cập nhật kết quả private nếu đã công bố]','dark')

slide('dong-gop','''<h2>Đóng góp và công cụ đã dùng</h2>
<table>
<tr><th style="width:30%">Thành viên</th><th style="width:42%">Phần việc</th><th style="width:12%">Tỉ lệ</th><th style="width:16%">Xác nhận</th></tr>
<tr><td>[Họ tên, mã học viên]</td><td>[Phần việc]</td><td>[%]</td><td>[Có/Chưa]</td></tr>
<tr><td>[Họ tên, mã học viên]</td><td>[Phần việc]</td><td>[%]</td><td>[Có/Chưa]</td></tr>
<tr><td>[Họ tên, mã học viên]</td><td>[Phần việc]</td><td>[%]</td><td>[Có/Chưa]</td></tr>
</table>
<div class="cols" style="margin-top:64px">
<div style="flex:1;display:flex;flex-direction:column;gap:12px"><h3>Claude</h3><p>Viết mã, phân tích dữ liệu, chạy thí nghiệm GPU, thao tác nộp bài, soạn nháp báo cáo và slide.</p></div>
<div style="flex:1;display:flex;flex-direction:column;gap:12px"><h3>Codex</h3><p>Rà yêu cầu, sửa mã, kiểm thử, quản lý GPU và nộp bài trong giai đoạn đầu.</p></div>
<div style="flex:1;display:flex;flex-direction:column;gap:12px"><h3>[Công cụ khác]</h3><p>[Thành viên nào dùng, dùng cho việc gì]</p></div>
</div>''','Nhóm khai báo công cụ AI đã hỗ trợ theo yêu cầu của đồ án. [Điền bảng đóng góp và xác nhận của cả nhóm, thêm dòng cho đủ thành viên]')

for k,v in S.items(): open(f'project/slides/{k}.html','w',encoding='utf-8',newline='\n').write(v)
sec={'s1':{'description':'Bài toán, dữ liệu và kết quả chính','start':'cover'},'s2':{'description':'Hệ thống và hai hướng tiếp cận','start':'he-thong'},'s3':{'description':'Ablation từng task','start':'task1'},'s4':{'description':'Phân tích lỗi và vấn đề dữ liệu','start':'nhan'},'s5':{'description':'Chi phí, kết luận và đóng góp','start':'chi-phi'}}
f=lambda n,h:{'family':n,'href':'https://fonts.googleapis.com/css2?family='+h+'&display=swap'}
json.dump({'v':5,'createdOnFiles':{'v':1,'at':'2026-12-29T06:32:15Z'},'lists':'css','format':{'v':1,'shared':['project/deck.css']},'title':'Chấm bài C++ tự động: báo cáo đồ án LLM','cover':'cover','order':list(S),'sections':sec,'faces':{'be-vietnam-pro':f('Be Vietnam Pro','Be+Vietnam+Pro:wght@400;600;700'),'roboto-mono':f('Roboto Mono','Roboto+Mono:wght@400;700')},'designSystems':[]},open('project/deck.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(list(S))
# bản xem thử tĩnh
css=open('project/deck.css',encoding='utf-8').read()
pv=css+'\nsection{position:relative;width:1920px;height:1080px;box-sizing:border-box;overflow:hidden}aside{display:none}table{border-collapse:collapse}td,th{padding:.35em .6em;border-bottom:1px solid #C9D0C8;text-align:left}x-shape{display:block;border-radius:50%}body{margin:0}td:not(:first-child){}'
open('xem.html','w',encoding='utf-8').write('<meta charset=utf-8><link rel=stylesheet href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;600;700&family=Roboto+Mono:wght@400;700&display=swap"><style>'+pv+'</style>'+''.join(S.values()))
