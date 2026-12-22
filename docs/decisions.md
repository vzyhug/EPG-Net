# Nhật ký quyết định kỹ thuật

Mỗi quyết định quan trọng ghi một mục: bối cảnh, các phương án, lựa chọn, lý do. Mục đầu tiên dự kiến là nguồn của ma trận `H`.

## QĐ-001 · Nguồn hình học và ma trận thuận `H`
- **Trạng thái:** đã đọc và kiểm tra được phương án (1), 22/12/2026
- **Phương án:** (1) ma trận chuyển ECGsim · (2) EDL góc khối trên hình học ECGsim · (3) EDL góc khối trên hình học PhysioNet 2007
- **Lựa chọn:** (1), ca `normal_young_male.ECGsimcase` của ECGsim 3.0.1, **1500 nút** (thất trái 767 nút).
- **Lý do:** đọc trực tiếp được lưới, hai buồng tim, ma trận chuyển 300×1500, 9 điện cực và a, r gốc. Tổng mỗi hàng H ≈ 0. Với a, r gốc, ECG qua M6 + M7 khớp ECG lưu trong file ở r = 0,93–0,995 tuỳ chuyển đạo.
- **So với ca bình thường xuất từ ECGsim (22/12/2026):** H trùng nhau (lệch < 1e-8); ECG đạt r = 0,987–0,998 ở cả 12 chuyển đạo (tiêu chí ≥ 0,98), sau khi trừ phần nhĩ. Biên độ của dự án lớn hơn khoảng 1,25 lần ECG ECGsim xuất ra (1,14–1,31), nhưng gần với bản đo trong file. Chưa rõ vì sao ECGsim xuất nhỏ hơn. Chạy lại bằng `scripts/compare_ecgsim.py`.
- **Chưa làm:** 9–19 cấu hình còn lại, trong đó có ca sẹo.
- **Lưu ý:** ECGsim 3.0.1 chỉ kèm ca 257 nút và ca 1500 nút, không có lưới 576 nút như đề cương ghi theo [P1]/[P2]. Đổi ca bằng `geometry.case_file` và `n_nodes`.

## QĐ-002 · Trình tự khử cực của nhịp bình thường
- **Trạng thái:** tạm dùng, đổi được bằng `activation.mode`
- **Bối cảnh:** Dijkstra thuần từ 5 ổ với 0,7 và 0,28 m/s cho khử cực dài khoảng 140 ms (yêu cầu QRS 80–110 ms) và biên độ V2 khoảng 10 mV (ECG trong file: 3,7 mV).
- **Lựa chọn:** `template`: a = a của ECGsim, nhân hệ số vận tốc ±20%, cộng độ trễ Dijkstra do sẹo và do lệch ổ khởi phát. `foci` giữ cách làm đúng chữ đề cương.
- **Hệ quả:** a mẫu không tuân theo đúng 0,7/0,28 m/s, cần nhớ khi đặt vận tốc cho `L_eik`.

## QĐ-003 · Nguồn điện của nút sẹo
- **Trạng thái:** CHỜ QUYẾT ĐỊNH, cần xong trước khi sinh bộ 20.000 ca
- **Bối cảnh:** công thức đề cương giữ sẹo ở −85 mV trong khi mô lành ở +15 mV suốt pha bình nguyên, tạo dòng tổn thương. Trên 1024 ca thử, |ST| lớn nhất (trung vị): bình thường 0,05 mV, xuyên thành 0,58 mV, dưới nội tâm mạc 3,67 mV. Đề tài xét sẹo mạn, ST gần đẳng điện. Mạng có thể chỉ học ST và không dùng được trên ECG thật.
- **Phương án:** (1) giữ công thức, giới hạn phạm vi là giống MI cấp · (2) sẹo mang TMP của mô sống kề, chỉ đổi đường dẫn truyền: trên 200 ca có sẹo, |ST| trung vị 0,08 mV. Khi đó s không còn vào M6 trực tiếp, nên `L_fwd` chỉ ràng buộc s qua a và r, và biên độ QRS trung vị gần như không đổi so với bình thường.
- **Lựa chọn:** _

## QĐ-004 · Quy ước nhãn
- Nút lõi sẹo (s ≥ 0,95) bị loại khỏi đồ thị nên không có a thật. a, r của chúng là giá trị sóng sẽ tới nếu mô còn dẫn truyền; loss của a, r phải che các nút này.
- Ngưỡng "≥ 2 nút bất thường" lấy từ lưới 576 nút, được nhân tỉ lệ thành 5 nút trên lưới 1500.
- Nút thành tự do thất phải có `seg_id = 0`, không bao giờ có sẹo.
- Chia tập theo nút gốc như đề cương. Nút gốc của các tập vẫn có thể nằm cạnh nhau, nên tập kiểm tra không độc lập hoàn toàn về vị trí.
