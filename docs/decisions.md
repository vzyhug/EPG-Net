# Nhật ký quyết định kỹ thuật

Mỗi quyết định quan trọng ghi một mục: bối cảnh, các phương án, lựa chọn, lý do. Mục đầu tiên dự kiến là nguồn của ma trận `H`.

## QĐ-001 · Nguồn hình học và ma trận thuận `H`
- **Trạng thái:** đã đọc và kiểm tra được phương án (1), 22/12/2026
- **Phương án:** (1) ma trận chuyển ECGsim · (2) EDL góc khối trên hình học ECGsim · (3) EDL góc khối trên hình học PhysioNet 2007
- **Lựa chọn:** (1), ca `normal_young_male.ECGsimcase` của ECGsim 3.0.1, **1500 nút** (thất trái 767 nút).
- **Lý do:** đọc trực tiếp được lưới, hai buồng tim, ma trận chuyển 300×1500, 9 điện cực và a, r gốc. Tổng mỗi hàng H ≈ 0. Với a, r gốc, ECG qua M6 + M7 khớp ECG lưu trong file ở r = 0,93–0,995 tuỳ chuyển đạo.
- **So với ca bình thường xuất từ ECGsim (22/12/2026):** H trùng nhau (lệch < 1e-8); ECG đạt r = 0,987–0,998 ở cả 12 chuyển đạo (tiêu chí ≥ 0,98), sau khi trừ phần nhĩ. Chạy lại bằng `scripts/compare_ecgsim.py`.
- **Chênh biên độ khoảng 1,25 lần (1,14–1,31) so với ECG ECGsim xuất ra:**
  - Đã đo: lấy chính nguồn và H mà ECGsim xuất, tích của chúng vẫn lớn hơn ECG ECGsim xuất. Ở đoạn ST-T, tỉ lệ là 0,800 ở cả 12 chuyển đạo, sai số vài µV. Vậy file `adaptECG` đã nhân thêm hệ số 0,8 (= 1/1,25), không phải do H, TMP hay mã của dự án.
  - Đã đo: ECG đo thật kèm ca bệnh bằng 1,015 lần tích đó, nên thang của dự án khớp với bản đo. Không sửa công thức.
  - Chưa biết: vì sao ECGsim nhân 0,8. Tài liệu trợ giúp đi kèm bản 3.0.1 không nhắc tới, file ca bệnh không chứa hằng số này. Có thể hỏi nhà phát triển (Peacs).
  - Chưa giải thích được: sau khi bù 0,8, QRS còn lệch khoảng 10% (RMS), bản ECGsim mượt hơn. Đã thử lọc theo thời gian và nội suy thời điểm khử cực trong tam giác, chỉ giảm còn khoảng 9%.
- **Chưa làm:** 9–19 cấu hình còn lại, trong đó có ca sẹo.
- **Lưu ý:** ECGsim 3.0.1 chỉ kèm ca 257 nút và ca 1500 nút, không có lưới 576 nút như đề cương ghi theo [P1]/[P2]. Đổi ca bằng `geometry.case_file` và `n_nodes`.

## QĐ-002 · Trình tự khử cực của nhịp bình thường
- **Trạng thái:** tạm dùng, đổi được bằng `activation.mode`
- **Bối cảnh:** Dijkstra thuần từ 5 ổ với 0,7 và 0,28 m/s cho khử cực dài khoảng 140 ms (yêu cầu QRS 80–110 ms) và biên độ V2 khoảng 10 mV (ECG trong file: 3,7 mV).
- **Lựa chọn:** `template`: a = a của ECGsim, nhân hệ số vận tốc ±20%, cộng độ trễ Dijkstra do sẹo và do lệch ổ khởi phát. `foci` giữ cách làm đúng chữ đề cương.
- **Hệ quả:** a mẫu không tuân theo đúng 0,7/0,28 m/s, cần nhớ khi đặt vận tốc cho `L_eik`.

## QĐ-003 · Nguồn điện của nút sẹo
- **Trạng thái:** ĐÃ CHỐT ngày 22/12/2026: **cách 1 là cách chính**, cách 2 và cách 3 giữ làm thí nghiệm so sánh
- **Lý do chọn cách 1:** đúng công thức đề cương và có bài đã làm đúng như vậy. Wang và cs. 2025 (Eur Heart J Digit Health, [10.1093/ehjdh/ztaf077](https://doi.org/10.1093/ehjdh/ztaf077), đã đọc toàn văn) dựng thư viện nhồi máu bằng ECGsim, giữ vùng nhồi máu cố định ở −85 mV, và thử trên bệnh nhân có trung vị 370 ngày từ lúc nhồi máu đến lúc chụp cộng hưởng từ.
- **Rủi ro chấp nhận khi chọn cách 1:** ST lệch lớn, trung vị 3,66 mV ở sẹo dưới nội tâm mạc, trong khi ST ở sẹo mạn thường gần đẳng điện. Mạng có thể dựa vào ST. Cần kiểm tra bằng cách so phân bố ST với ECG nhồi máu cũ trong PTB-XL, và so kết quả huấn luyện với cách 2, cách 3.
- **Bối cảnh:** công thức đề cương giữ sẹo ở −85 mV trong khi mô lành ở +15 mV suốt pha bình nguyên, tạo dòng tổn thương. Trên 1024 ca thử, |ST| lớn nhất (trung vị): bình thường 0,05 mV, xuyên thành 0,58 mV, dưới nội tâm mạc 3,67 mV. Đề tài xét sẹo mạn, ST gần đẳng điện. Mạng có thể chỉ học ST và không dùng được trên ECG thật.
- **Phương án** (hình `reports/figures/ba_cach_mo_phong_seo.png`):
  1. Giữ công thức đề cương, coi là giống MI cấp.
  2. Sẹo chỉ đổi đường dẫn truyền, vẫn phát điện như mô lành. s không vào M6.
  3. Sẹo mang TMP của mô kề: `û = (1 − s)·u + s·W·û`, W là trung bình có trọng số của các nút kề trên lưới. s vẫn nằm trong M6, vẫn khả vi. Đây là đề xuất của dự án, chưa có trích dẫn, cần giảng viên duyệt.
- **So sánh trên mọi ca có sẹo của bộ 20.000 ca** (bộ sinh lại theo QĐ-005; 8.991 ca dưới nội tâm mạc, 9.038 ca xuyên thành). Mỗi ca đối chiếu với chính quả tim đó khi không có sẹo. Trung vị [5%, 95%], đơn vị mV, lấy chuyển đạo lớn nhất. Đo lại bằng `scripts/compare_scar_models.py`.

| | Cách 1 | Cách 2 | Cách 3 |
|---|---|---|---|
| Độ lệch ST, dưới nội tâm mạc | 3,66 [1,28; 8,18] | 0,02 [0,00; 0,10] | 0,02 [0,00; 0,09] |
| Độ lệch ST, xuyên thành | 0,57 [0,17; 2,45] | 0,02 [0,00; 0,11] | 0,02 [0,00; 0,10] |
| ECG đổi nhiều nhất, dưới nội tâm mạc | 4,08 [1,35; 8,38] | 0,77 [0,00; 6,31] | 0,88 [0,31; 4,79] |
| ECG đổi nhiều nhất, xuyên thành | 1,00 [0,33; 5,50] | 0,00 [0,00; 6,31] | 0,85 [0,28; 4,69] |
| Biên độ đỉnh–đỉnh, dưới nội tâm mạc | 5,81 [3,93; 9,28] | 4,22 [3,11; 11,21] | 4,29 [3,23; 7,53] |
| Biên độ đỉnh–đỉnh, xuyên thành | 4,10 [3,08; 6,78] | 4,23 [3,22; 11,12] | 4,12 [3,14; 7,05] |
| Ca có ECG gần như không đổi (< 0,1 mV), dưới nội tâm mạc / xuyên thành | 0% / 0% | 41% / 54% | 0% / 0,1% |

  1.971 ca bình thường: ST 0,02 [0,00; 0,09], đỉnh–đỉnh 4,19 [3,48; 5,03]. ST là trị trung bình trong 150–170 ms.

- **Dữ liệu:** sinh cả ba. Bộ 20.000 ca trong `data/processed/sim/` dùng chung tham số và nhãn, chỉ khác ECG (`ecg_clamped`, `ecg_detour`, `ecg_neighbor`), nên chênh lệch kết quả chỉ do cách tạo sẹo. `tmp.scar_source` trong `configs/data/simulation.yaml` chọn cách dùng cho M6 (mặc định `clamped`) và phải khớp với ECG đem huấn luyện: cách 1 dùng `ecg_clamped`.

## QĐ-004 · Quy ước nhãn
- Nút lõi sẹo (s ≥ 0,95) bị loại khỏi đồ thị nên không có a thật. a, r của chúng là giá trị sóng sẽ tới nếu mô còn dẫn truyền; loss của a, r phải che các nút này.
- Ngưỡng "≥ 2 nút bất thường" lấy từ lưới 576 nút, được nhân tỉ lệ thành 5 nút trên lưới 1500.
- Nút thành tự do thất phải có `seg_id = 0`, không bao giờ có sẹo.
- Chia tập theo nút gốc như đề cương. Nút gốc của các tập vẫn có thể nằm cạnh nhau, nên tập kiểm tra không độc lập hoàn toàn về vị trí.

## QĐ-005 · QRS và QT của ca bình thường
- **Trạng thái:** đã thu hẹp khoảng tham số và sinh lại bộ 20.000 ca (22/12/2026). Có thể khôi phục.
- Hai mục QRS và QT dưới đây là số đo của bộ đầu tiên (1971 ca bình thường), lý do dẫn tới thay đổi.
- **QRS** (khoảng khử cực): trung vị 97 ms, 5–95% là 81–119 ms; 20% số ca dài hơn 110 ms.
  - Nguyên nhân: hệ số tốc độ ngẫu nhiên ±20%. Trình tự gốc của ECGsim dài 94 ms, nên giảm tốc 20% cho 94 / 0,8 = 118 ms. Bỏ riêng hệ số này thì không còn ca nào trên 110 ms.
  - 94% số ca có hệ số 0,80–0,86 vượt 110 ms, còn ở mức 0,9–1,0 chỉ 4%.
- **QT** (chân sóng T theo tiếp tuyến, trên RMS của 12 chuyển đạo): trung vị 358 ms, 5–95% là 332–389 ms; 38% số ca ngắn hơn 350 ms, không ca nào trên 450 ms. Nếu lấy chuyển đạo có QT dài nhất thì 18% ngắn hơn 350 ms.
  - Hồi quy: QT ≈ APD trung bình + 0,31 · QRS + 104 ms (R² = 0,97).
  - Nguyên nhân: APD gốc 223 ms, dao động ±15% rồi cắt trong 200–300 ms, nên thực tế chỉ có 200–257 ms. Nửa trên của khoảng 200–300 ms trong đề cương không được dùng.
  - Chính ECG đo thật kèm ca ECGsim có QT 345 ms theo cùng cách đo.
- **Thay đổi:** hệ số tốc độ từ 0,80–1,20 thành 0,86–1,20; APD trung bình từ "223 ms ±15%, cắt trong 200–300 ms" thành phân bố đều trong 215–300 ms. **Khoảng tham số được thu hẹp để đạt tiêu chí 80–110 ms và 350–450 ms của đề cương, không phải lấy từ số đo sinh lý mới.** Vì vậy việc QRS và QT đạt tiêu chí không phải bằng chứng độc lập rằng M0 đúng.
- **Áp dụng cho mọi ca, không riêng ca bình thường.** Nếu chỉ đổi ca bình thường, tốc độ chậm và APD ngắn sẽ chỉ còn ở ca có sẹo, và mạng có thể nhận ra sẹo nhờ dấu hiệu giả này.
- **Kết quả trên cùng 1971 ca bình thường:**

| | Bộ đầu: trung vị (5–95%) | Bộ mới: trung vị (5–95%) | Đạt tiêu chí, bộ đầu → bộ mới |
|---|---|---|---|
| QRS (ms) | 97 (81–119) | 94 (81–112) | 77% → 89% |
| QT trên RMS (ms) | 358 (332–389) | 391 (352–430) | 62% → 97% |

  8% số ca vẫn có QRS trên 110 ms, do lệch ngẫu nhiên 0–10 ms ở các ổ khởi phát cộng thêm vào.
- **Giữ nguyên:** seed, vị trí và kích thước sẹo, nhãn, chia tập. Đã so từng ca với bộ đầu, trùng hoàn toàn. Chỉ a, r và ECG thay đổi.
- **Khôi phục:** cấu hình cũ ở `configs/data/simulation_v1.yaml`, đã kiểm tra trên 10 ca: sinh lại đúng từng số của bộ đầu. Bộ đầu còn trên máy tại `data/processed/sim_v1/`. Đo lại bằng `scripts/check_dataset.py`.
