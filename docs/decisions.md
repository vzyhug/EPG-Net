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
  - Cập nhật 24/12/2026: hệ số này khớp với bộ lọc 4 mẫu × 0,2, xem QĐ-007.
  - Chưa có tài liệu nói vì sao ECGsim nhân 0,8. Tài liệu trợ giúp đi kèm bản 3.0.1 không nhắc tới, file ca bệnh không chứa hằng số này. Có thể hỏi nhà phát triển (Peacs).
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
- **So sánh trên mọi ca có sẹo của bộ 20.000 ca** (bộ sinh lại theo QĐ-006; 8.991 ca dưới nội tâm mạc, 9.038 ca xuyên thành). Mỗi ca đối chiếu với chính quả tim đó khi không có sẹo. Trung vị [5%, 95%], đơn vị mV, lấy chuyển đạo lớn nhất. Đo lại bằng `scripts/compare_scar_models.py`.

| | Cách 1 | Cách 2 | Cách 3 |
|---|---|---|---|
| Độ lệch ST, dưới nội tâm mạc | 3,66 [1,28; 8,18] | 0,02 [0,00; 0,10] | 0,02 [0,00; 0,09] |
| Độ lệch ST, xuyên thành | 0,73 [0,19; 2,85] | 0,02 [0,00; 0,11] | 0,02 [0,00; 0,10] |
| ECG đổi nhiều nhất, dưới nội tâm mạc | 4,08 [1,35; 8,38] | 0,77 [0,00; 6,31] | 0,88 [0,31; 4,79] |
| ECG đổi nhiều nhất, xuyên thành | 1,27 [0,37; 5,51] | 0,77 [0,00; 6,54] | 1,16 [0,32; 4,69] |
| Biên độ đỉnh–đỉnh, dưới nội tâm mạc | 5,81 [3,93; 9,28] | 4,22 [3,11; 11,21] | 4,29 [3,23; 7,53] |
| Biên độ đỉnh–đỉnh, xuyên thành | 4,02 [2,95; 6,81] | 4,24 [3,06; 11,29] | 4,05 [3,01; 7,10] |
| Ca có ECG gần như không đổi (< 0,1 mV), dưới nội tâm mạc / xuyên thành | 0% / 0% | 41% / 40% | 0% / 0,1% |

  1.971 ca bình thường: ST 0,02 [0,00; 0,09], đỉnh–đỉnh 4,19 [3,48; 5,03]. ST là trị trung bình trong 150–170 ms. Các dòng dưới nội tâm mạc và bình thường không đổi so với bộ trước; các dòng xuyên thành đổi vì trần sẹo tăng (QĐ-006).

- **Khác biệt với [P1]** (Lian và cs. 2024, [10.1109/TBME.2024.3382050](https://doi.org/10.1109/TBME.2024.3382050)): bài này cũng giữ vùng nhồi máu ở −85 mV và dùng vận tốc 0,7 và 0,28 m/s. Bài còn đổi vận tốc trong vùng nhồi máu tuỳ sẹo có xuyên thành hay không, nhưng không cho con số. M0 không làm vậy: nút có s ≥ 0,95 bị loại khỏi đường dẫn truyền, mọi nút còn lại, kể cả vùng viền, giữ vận tốc bình thường.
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
- **Sau QĐ-006:** đã đo lại trên bộ sinh lần ba. 1971 ca bình thường trùng hoàn toàn với bộ này, nên các số QRS và QT ở trên vẫn đúng.

## QĐ-006 · Trần kích thước sẹo xuyên thành
- **Trạng thái:** ĐÃ CHỐT ngày 22/12/2026, đã sinh lại 20.000 ca cho cả ba cách tạo sẹo.
- **Thay đổi:** `scenarios.lv_fraction` từ 3–40% thành 3–55% thất trái. Sẹo dưới nội tâm mạc giữ 3–20%.
- **Lý do:** trần 40% không bao được sẹo rất lớn.
  - Ca 3 của [PhysioNet 2007](https://physionet.org/content/challenge-2007/1.0.0/gold-standard.txt), thuộc tập kiểm định ngoài của đề tài, có sẹo 52% thất trái.
  - Trung vị là 30% ở 349 người suy tim nặng do thiếu máu (Kwon và cs. 2009, [10.1016/j.jcmg.2008.09.010](https://doi.org/10.1016/j.jcmg.2008.09.010), chỉ đọc tóm tắt).
  - Mức 55% là lựa chọn của đề tài để phủ qua 52%, không lấy từ một bài cụ thể.
- **Kết quả trên 18.029 ca có sẹo** (số đoạn đếm từ `seg17`):

| | Bộ trước (40%) | Bộ mới (55%) | Bệnh nhân |
|---|---|---|---|
| Phần thất trái bị sẹo, trung vị (tứ phân vị) | 14,8% (9,3–21,5%) | 15,9% (9,9–28,8%) | 17,9% (8,0–29,8%), 2.632 người (Stone và cs. 2016, [10.1016/j.jacc.2016.01.069](https://doi.org/10.1016/j.jacc.2016.01.069), chỉ đọc tóm tắt) |
| Riêng sẹo xuyên thành | 21,5% (12,6–30,6%) | 28,7% (16,2–41,7%) | – |
| Riêng sẹo dưới nội tâm mạc | 11,8% (7,6–15,8%) | không đổi | – |
| Số đoạn có sẹo, trung vị (tứ phân vị) | 6 (4–8) | 7 (4–9) | 6 (4–10), bệnh nhân trong [P1] |
| Ca có từ 11 đoạn trở lên | 4,2% | 13,0% | 14%, bệnh nhân trong [P1] |

- Số bệnh nhân của [P1] do đề tài đếm từ Bảng III, cột GT Segments, trang 2608 (50 người; 7 người có từ 11 đoạn trở lên). Bài không tính sẵn các số này.
- **Đơn vị khác nhau:** đề tài tính theo diện tích hai mặt của thất trái, cộng hưởng từ tính theo khối lượng cơ tim.
- **Giữ nguyên:** seed, loại sẹo, nút gốc, vùng mạch, chia tập, hệ số tốc độ và APD. Ca bình thường và ca dưới nội tâm mạc trùng hoàn toàn với bộ trước. Chỉ ca xuyên thành thay đổi.
- **Khôi phục:** cấu hình cũ ở `configs/data/simulation_v2.yaml`, đã kiểm tra trên 10 ca. Bộ trước còn trên máy tại `data/processed/sim_v2/`.

## QĐ-007 · Danh sách 20 ca ECGsim
- **Trạng thái:** đã đổi danh sách ngày 22/12/2026. Bán kính chốt ngày 23/12/2026 sau khi đo ca 10.
- **Căn cứ:** ca 02–17 theo 16 tình huống có sẹo của Li và cs. 2024 ([10.1109/TMI.2024.3367409](https://doi.org/10.1109/TMI.2024.3367409)): 7 vị trí × 2 độ xuyên thành, thêm cỡ nhỏ ở thành bên. Ca 18 (hai sẹo), 19 (APD dài) và 20 (dẫn truyền chậm) do đề tài chọn.
- **Lý do đổi:** danh sách cũ không có ca nào ở vách. Các vòng chọn mới chạm 98% diện tích thất trái và phủ ít nhất nửa diện tích của cả 17 đoạn; nếu chỉ tính vùng sẹo nặng (s ≥ 0,5) thì chạm 86%. Tính trên lưới với bán kính đã chốt, đo men theo bề mặt. Danh sách cũ tính cùng cách chạm 46% và chỉ phủ ít nhất nửa diện tích của 7 đoạn.
- **Đo trên ca 10 (xuất ngày 23/12/2026):** bán kính thật là 50 mm, đo men theo bề mặt tim (`ventricle.dst2d`). Nút xa nhất còn bị đổi cách tâm 49,9 mm, nút gần nhất không bị đổi cách 50,1 mm. Sẹo chiếm 21,1% thất trái khi tính cả phần nhạt dần, 22,9% nếu chỉ tính s ≥ 0,5. M0 khớp ECGsim, r thấp nhất 0,986 ở V4.
- **Sẹo nhạt dần theo đường cong, không theo đường thẳng:** s(d) = tanh(k(R − d)) / tanh(kR) với k ≈ 0,046/mm khớp ca 10. Ước tính 7% trước đây dựa trên giả định nhạt tuyến tính nên sai.
- **Bốn vòng trắng trên tim** ứng với mức s bằng 0,75, 0,5, 0,25 và 0 (suy ra từ hai ảnh chụp, k giữ nguyên khi R đổi). Số vòng luôn là bốn, vòng ngoài cùng là bán kính. Trợ giúp của ECGsim ghi mỗi 10 mm một vòng, không đúng với bản 3.0.1 đang dùng.
- **Bán kính đã chốt, là lựa chọn của đề tài:** 50 mm cho phần lớn ca, 60 mm cho ca 06 và 07, 30 mm cho ca nhỏ (08, 09, 12, 13, 18). Tính theo công thức trên, sẹo xuyên thành khoảng 14–28% thất trái, sẹo mặt trong khoảng 7–16%, ca nhỏ khoảng 3–12%. Vòng 20 mm bị bỏ vì chỉ cho 1–2,5%, thay đổi ECG quá nhỏ để kiểm tra.
- **ECGsim làm thêm hai bước khi tính ECG xuất ra (24/12/2026).** Tìm ra khi ca 04 (mỏm, xuyên thành) chỉ đạt r = 0,951 ở aVL dù thao tác đúng.
  - Dấu hiệu: nguồn × H của chính ECGsim, không qua mã M0, cũng chỉ đạt 0,952 so với ECG mà ECGsim xuất. Sai số ở aVL là 13 µV RMS, bằng ca bình thường, nhưng tín hiệu aVL giảm từ 95 còn 41 µV RMS nên r tụt.
  - Bước 1: pha khử cực của mỗi nút được trải đều theo các cạnh lưới tới nút kề (`spread_upstroke` trong M6). Pha tái cực không đổi.
  - Bước 2: ECG = 0,2 × tổng 4 mẫu liền nhau, từ t − 2 đến t + 1 (`ecgsim_output_filter`). Tổng hệ số 4 × 0,2 = 0,8, đúng bằng tỉ lệ 0,800 đã đo ở QĐ-001 phần so biên độ.
  - Kiểm tra trên nguồn × H của ECGsim, 10 ca đã xuất: thêm hai bước thì r thấp nhất tăng từ 0,952 lên 0,9975; sai số đoạn ST-T còn 0,0–0,1 µV RMS, đoạn QRS còn 8–11 µV RMS (trước đó khoảng 42–49).
  - M0 thêm hai bước: 10/10 ca đạt r ≥ 0,98, thấp nhất 0,994; ca 04 đạt 0,9944. Không thêm hai bước: 9/10 ca. Script in cả hai số.
  - Hai bước không có tham số khớp riêng cho từng ca. Dạng của chúng được chọn khi nhìn ca 01, 04 và 07; các ca 06, 08–13 không dùng để chọn dạng cuối. Các ca xuất sau (05, 14–18) là phép thử độc lập.
  - Cơ sở: Tate và cs. 2019 (FIMH, doi 10.1007/978-3-030-21949-9_17, đồng tác giả có Oostendorp) cho thấy mô hình EDL trên lưới thưa sinh gợn tần số cao trong ECG và nội suy thời điểm khử cực trên từng mặt tam giác làm giảm lỗi này. Bài đó không nói ECGsim cài đặt thế nào.
  - Chưa biết: cách cài đặt thật trong ECGsim (suy ra từ file xuất, chưa có tài liệu xác nhận), và 8–11 µV còn lại ở QRS.
  - Tiêu chí 0,98 giữ nguyên. Hai bước chỉ dùng khi so với ECGsim; dữ liệu 20.000 ca và M7 chưa đổi.
- **Ca nội mạc có thể lấn qua mép đáy tim (24/12/2026).** ECGsim đo vòng chọn theo bề mặt, nên vòng lớn gần đáy đi qua mép ra mặt ngoài dù đã tắt transmural.
  - Đã đo: ca 15 có 11 nút mặt ngoài thất trái và 4 nút thất phải bị đổi, s lớn nhất 0,40, chiếm 1,8% lượng sẹo (diện tích × s). Ca 11 là 0,9%. Vùng xuất ra trùng công thức vòng tính từ tâm ở mặt trong, lệch dưới 0,001.
  - Dự đoán cho ca chưa xuất: ca 03 lấn khoảng 3% (s lớn nhất khoảng 0,5), ca 17 không lấn.
  - Giữ nguyên bán kính. M0 đọc s từng nút từ file xuất nên mô phỏng đúng phần lấn này.
  - `check_export` trước đây báo nhầm ca 15. Nay chỉ báo lỗi khi tâm nằm ở mặt ngoài, hoặc mặt ngoài có sẹo ở nơi vòng tính từ tâm mặt trong không tới được.
- **Ca độc lập với việc tìm hai bước xuất ECG:** 05, 14, 15 xuất sau khi chốt công thức, đều đạt (r thấp nhất 0,9953 · 0,9940 · 0,9967; không có hai bước: 0,9906 · 0,9909 · 0,9963).
- **Sai lệch biên độ của M0 so với ECGsim (24/12/2026, 20 ca, gồm 17 ca có sẹo).** r không phản ánh biên độ nên đo thêm sai số tương đối (RMS sai số / RMS tín hiệu, chung 12 chuyển đạo).
  - Đã đo: 5,5–7,9% ở mọi ca, ca bình thường 6,3%. Ca 02 lệch 362 µV RMS ở V2 vì tín hiệu V2 của ca đó lớn (4774 µV RMS), tức 7,6%; chênh lớn nhất 676 µV tại 207 ms, bằng 6,9% biên độ đỉnh–đỉnh.
  - Ở 17 ca có sẹo, M0 cao hơn ECGsim: QRS 0–1%, đoạn ST 0–16%, sóng T 3–14%.
  - Nguyên nhân: M0 dùng một hàm logistic cho pha tái cực, ECGsim dùng dạng khác, nên TMP mô lành của M0 cao hơn tới khoảng 9 mV trong pha bình nguyên và tái cực. Thay TMP của M0 bằng nguồn của ECGsim thì sai số còn 0,3–2,5% (ca 02 ở V2: từ 362 còn 13 µV).
  - Không đổi công thức TMP. Đây là giới hạn cần nêu trong khoá luận.
- **Kết quả đủ 20 ca (24/12/2026): 20/20 đạt r ≥ 0,98**, thấp nhất 0,9935 (ca 19, V4). Không thêm hai bước xuất ECG: 19/20, ca 04 rớt ở aVL. Mười ca xuất sau khi chốt công thức (02, 03, 05, 14–20) đều đạt, có hay không có hai bước. Sai số biên độ 5,5–7,9%. Sai số QRS còn lại của nguồn × H ở ca 20 là 15 µV, các ca khác 8–11 µV.
- **Ca 18 (hai sẹo):** bán kính trong file là 36 mm ở cả A và C, không phải 30 mm như bảng. Vùng xuất ra trùng hoàn toàn với hai vòng 36 mm tính từ hai điểm, ở cả hai mặt, nhưng mọi nút đều s = 1, không giảm dần ra mép. Chưa rõ vì sao khác chế độ một vùng. Giữ ca này vì M0 đọc s từ file, và 36 mm nằm trong mức cho phép sẵn có (0,55–1,6 lần). Script trước đó báo 6–7 mm vì lấy nhầm nút tâm khi cả vùng cùng s; `zone_center` nay lấy nút sâu nhất.
- Hình vòng ngoài của từng điểm: `reports/figures/ecgsim_ban_kinh.png`.
- Bảng ca: `configs/data/ecgsim_cases.yaml`. 20 ca này kiểm tra cài đặt của M0 so với ECGsim, không phải kiểm định với bệnh nhân.
