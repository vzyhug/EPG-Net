# ĐỀ CƯƠNG NGHIÊN CỨU

**Tên đề tài (EN):** Electrophysiology-Guided Deep Learning for Myocardial Infarction Localization and Spatial Reconstruction from 12-Lead Electrocardiograms

**Tên đề tài (VI):** Nghiên cứu mô hình học sâu có ràng buộc điện sinh lý nhằm định vị và tái tạo bản đồ tổn thương cơ tim từ tín hiệu điện tâm đồ 12 chuyển đạo

**Lĩnh vực:** Công nghệ thông tin – Khoa học dữ liệu (nghiên cứu phương pháp tính toán, *in-silico*)

**Tài liệu nền tảng:**
- [P1] Lian S., Gao Z., Wang H., et al. *Frequency-Enhanced Geometric-Constrained Reconstruction for Localizing Myocardial Infarction in 12-Lead Electrocardiograms (FGIN).* IEEE TBME, 71(9):2599–2611, 2024. doi:10.1109/TBME.2024.3382050
- [P2] Wang H., Gao Z., Zhang H., et al. *Artificial intelligence–based accurate myocardial infarction mapping using 12-lead electrocardiography (AI-MI-12ECG).* Eur Heart J – Digital Health, 6:939–948, 2025. doi:10.1093/ehjdh/ztaf077

---

## 1. Đặt vấn đề

### 1.1. Bối cảnh lâm sàng
- Xác định **vị trí và mức độ** sẹo/xơ hoá cơ tim sau nhồi máu (MI) quyết định chiến lược tái thông mạch, phân tầng nguy cơ loạn nhịp và tiên lượng.
- **Tiêu chuẩn vàng** là CMR-LGE, nhưng: cần thuốc cản quang gadolinium (chống chỉ định khi suy thận nặng / dị ứng), thời gian chụp dài, đòi hỏi nín thở, chi phí cao, không sẵn có ở tuyến cơ sở.
- **ECG 12 chuyển đạo** rẻ, phổ biến, là xét nghiệm đầu tay — nhưng đọc bằng mắt chỉ định vị được vùng thô (trước/dưới/bên/sau). Theo [P2], độ nhạy của bác sĩ tim mạch với vùng LCX chỉ 0,15, và độ chính xác ở tổn thương 3 nhánh (TVT) chỉ 0,04.
- **ECGi / BSPM** (50–300 điện cực + CT/MRI) cho độ phân giải cao nhưng phức tạp, đắt, chưa vào lâm sàng thường quy.

### 1.2. Bài toán kỹ thuật
Tái tạo phân bố điện thế xuyên màng (TMP) trên bề mặt thất `u ∈ ℝ^{N×T}` (N ≈ 576 nút) từ ECG `y ∈ ℝ^{12×T}` qua quan hệ thuận `y = H·u` là **bài toán ngược ill-posed nghiêm trọng**: 12 kênh ≪ 576 nút; nhiễu bị khuếch đại; nhiều nghiệm cùng giải thích một ECG. Vùng nhồi máu được nhận diện là vùng TMP "phẳng" (≈ −85 mV, không khử cực).

### 1.3. Hai công trình nền tảng đã làm được gì
| | FGIN [P1] (TBME 2024) | AI-MI-12ECG [P2] (EHJ-DH 2025) |
|---|---|---|
| Ý tưởng | Unroll thuật toán FISTA thành mạng: proximal operator = *Frequency-enhanced Feature Attention* (multiwavelet + self-attention) + *Geometric Constraint Embedding* (GAT trên lưới thất) | Phiên bản cải tiến của FGIN: forward matrix từ đặc trưng tổng thể tập huấn luyện, thêm tích chập theo thời gian, 9 vòng lặp |
| Dữ liệu huấn luyện | 8.500 ca mô phỏng (ECGsim, mô hình EDL, 576 nút) | 10.260 ca mô phỏng |
| Kiểm định | Mô phỏng: r = 0,862, RMSE = 0,155, SSIM = 0,799; lâm sàng 50 BN (4 PhysioNet 2007 + 46 Anzhen): Acc 91,6%, SO 88,2% | 182 BN, 3 trung tâm, so với LGE: Acc trung bình theo phân đoạn 91,7%; AUC LAD/RCA/LCX = 0,95/0,95/0,89 |
| Loss | Pseudo-Huber + cực trị vùng nhồi máu + đối xứng Φ/Φ⁻¹ | (như [22] = FGIN) |

### 1.4. Khoảng trống nghiên cứu (research gaps)
1. **Ràng buộc điện sinh lý còn "ngầm".** FGIN dự đoán trực tiếp toàn bộ ma trận TMP 576×T; tính hợp lý sinh lý chỉ được ép gián tiếp qua GAT và Huber. Không có ràng buộc tường minh về *trình tự kích hoạt*, *vận tốc dẫn truyền*, hay *hình thái điện thế hoạt động*.
2. **Khoảng cách mô phỏng → thực tế (sim2real).** Dữ liệu tổng hợp chỉ thêm nhiễu Gauss 20 dB; không mô phỏng trôi nền, nhiễu cơ, lệch vị trí điện cực. [P2] phải loại 7 BN "ECG map unrecognition".
3. **Một lưới tim duy nhất (single template mesh)** cho mọi bệnh nhân.
4. **Đầu ra nhị phân theo phân đoạn**, chưa ước lượng độ xuyên thành (transmurality).
5. **Không định lượng độ bất định.**
6. **Không tận dụng ECG thực không nhãn** (PTB-XL) dù chúng vẫn phải thoả `y ≈ H·u`.
7. **Khả năng tái lập thấp**: dữ liệu lâm sàng riêng, mã nguồn không công khai.

> **Điểm tựa của đề tài:** biến "ràng buộc điện sinh lý" từ ngầm thành **tường minh và khả vi** — mạng không dự đoán TMP tự do mà dự đoán **tham số điện sinh lý** của từng nút (thời điểm khử cực, tái cực, mức độ sẹo), rồi một **bộ sinh TMP + ma trận thuận khả vi** dựng lại TMP và ECG. Nhờ vậy (i) thu hẹp không gian nghiệm, (ii) có thể tự giám sát trên ECG thực không nhãn qua sai số tái tạo ECG, (iii) toàn bộ nghiên cứu tái lập được chỉ với dữ liệu công khai.

---

## 2. Mục tiêu nghiên cứu

### 2.1. Mục tiêu tổng quát
Xây dựng và đánh giá mô hình học sâu có ràng buộc điện sinh lý tường minh (**EPG-Net** – *Electrophysiology-Guided Network*), từ ECG 12 chuyển đạo: (a) **định vị** nhồi máu theo mô hình 17 phân đoạn AHA và (b) **tái tạo bản đồ không gian** TMP / sẹo trên bề mặt thất 3D — toàn bộ thực hiện bằng dữ liệu công khai, phần mềm miễn phí, trên máy tính cá nhân.

### 2.2. Mục tiêu cụ thể
- **MT1.** Xây dựng pipeline mô phỏng ECG–TMP mã nguồn mở bằng Python (mô hình lớp kép tương đương – EDL), chạy được trên laptop, có tăng cường dữ liệu thực tế (nhiễu thực, lệch điện cực, biến thiên sinh lý, độ xuyên thành).
- **MT2.** Thiết kế EPG-Net gồm: bộ mã hoá ECG thời gian–tần số, cầu nối ECG → nút, bộ giải mã đồ thị trên lưới thất, đầu ra tham số điện sinh lý, bộ sinh TMP khả vi và lớp thuận vật lý `H`.
- **MT3.** Đề xuất hàm mất mát điện sinh lý: nhất quán thuận, ràng buộc trình tự kích hoạt kiểu eikonal, làm trơn trên đồ thị có nhận biết biên sẹo.
- **MT4.** Đánh giá trên dữ liệu mô phỏng và dữ liệu ECG công khai; so sánh với baseline cổ điển và học sâu; ablation từng thành phần.
- **MT5 (mở rộng).** Ước lượng độ bất định và độ xuyên thành sẹo.

### 2.3. Câu hỏi nghiên cứu & giả thuyết
- **RQ1:** Tham số hoá đầu ra theo điện sinh lý (thay vì dự đoán TMP tự do) có cải thiện độ chính xác tái tạo và định vị không?
  *H1: EPG-Net đạt SSIM và Segment Overlap cao hơn baseline dự đoán TMP trực tiếp cùng backbone, trên cùng tập kiểm tra mô phỏng.*
- **RQ2:** Tăng cường dữ liệu thực tế + tinh chỉnh tự giám sát bằng forward-consistency trên ECG thực không nhãn có thu hẹp khoảng cách sim2real không?
  *H2: Độ chính xác định vị theo vùng mạch vành trên PTB-XL/PTB tăng so với mô hình chỉ huấn luyện mô phỏng.*
- **RQ3:** Thành phần/ràng buộc nào đóng góp nhiều nhất? (đo bằng ablation)

---

## 3. Đối tượng, phạm vi và điều kiện thực hiện

- **Đối tượng:** nhồi máu cơ tim **mạn/đã lành sẹo** thất trái; tín hiệu ECG 12 chuyển đạo chuẩn.
- **Phạm vi:**
  - Chỉ xét bề mặt thất, một chu kỳ tim (đoạn QRST).
  - Không xét MI cấp, xơ hoá không do thiếu máu, BN đặt máy tạo nhịp, block nhánh (ghi nhận là giới hạn).
  - Đây là **nghiên cứu phương pháp tính toán (in-silico)**: dữ liệu mô phỏng dùng cho huấn luyện và đánh giá định lượng; dữ liệu ECG công khai dùng cho kiểm định ngoài và đánh giá nhãn yếu. **Không** thực nghiệm lâm sàng, **không** thu thập dữ liệu mới, **không** dùng thiết bị đo hay dữ liệu bệnh viện.
- **Điều kiện thực hiện:** một máy tính cá nhân (khuyến nghị RAM 16 GB, SSD trống ~30 GB; GPU NVIDIA là lợi thế nhưng không bắt buộc); toàn bộ dữ liệu tải từ PhysioNet; toàn bộ phần mềm miễn phí/mã nguồn mở.
- **Đạo đức & giấy phép:** chỉ dùng dữ liệu công khai đã ẩn danh (PTB-XL: CC BY 4.0; các bộ PhysioNet khác theo giấy phép ghi trên trang dữ liệu); ECGsim theo GNU GPLv3. Không cần phê duyệt hội đồng đạo đức.

---

## 4. Dữ liệu

| Nguồn | Nội dung | Vai trò | Ghi chú |
|---|---|---|---|
| **Mô phỏng tự sinh** (hình học ECGsim / PhysioNet 2007 + EDL Python) | 15.000–20.000 ca: tham số nút (a, r, s), ECG 12×600, nhãn 17 phân đoạn, độ xuyên thành | Huấn luyện có giám sát; kiểm tra định lượng tái tạo | Sinh trên CPU trong vài phút |
| **PhysioNet/CinC Challenge 2007** (ECGi of MI) | BSPM + hình học tim–thân + nhãn nhồi máu từ MRI theo 17 phân đoạn (4 ca có nhãn) | Kiểm định ngoài với nhãn từ ảnh — so sánh trực tiếp với FGIN (Bảng IV [P1]); nguồn hình học dự phòng | Trích 12 chuyển đạo từ BSPM; cần xác minh vị trí điện cực |
| **PTB-XL** | 21.799 ECG 10 s, 500 Hz; nhãn SCP gồm các phân lớp MI theo vị trí (AMI, ASMI, ALMI, IMI, ILMI, IPMI, IPLMI, LMI, PMI) | (i) ECG thực **không nhãn** cho tinh chỉnh tự giám sát; (ii) kiểm định **nhãn yếu** theo vùng | Nhãn là kết luận ECG, **không phải LGE** |
| **PTB Diagnostic ECG DB** | 549 bản ghi/290 người, 1 kHz, 15 chuyển đạo, nhiều ca MI có ghi vị trí | Kiểm định nhãn yếu thứ hai | |
| **MIT-BIH Noise Stress Test DB** | Nhiễu thực: trôi nền (bw), nhiễu điện cực (em), nhiễu cơ (ma) | Tăng cường dữ liệu sim2real | |

**Ánh xạ phân đoạn → vùng mạch vành** (AHA 2002): LAD ≈ {1, 2, 7, 8, 13, 14, 17}; RCA ≈ {3, 4, 9, 10, 15}; LCX ≈ {5, 6, 11, 12, 16}. Ánh xạ nhãn PTB-XL: AMI, ASMI, ALMI → LAD; IMI → RCA; ILMI, IPLMI → RCA + LCX; LMI, PMI → LCX; nhãn mơ hồ được đánh mask "không chắc" và không tính loss.

---

## 5. Kiến trúc nghiên cứu và phương pháp

### 5.1. Kiến trúc tổng thể: 4 khối, 10 module

```
┌─ KHỐI A · DỮ LIỆU (không học) ───────────────────────────────────────────┐
│ M0 Mô phỏng: hình học + H → Dijkstra (a) → APD (r) → kịch bản sẹo (s)    │
│              → TMP → ECG sạch                                            │
│ A2 Tăng cường: nhiễu NSTDB, trộn lead kề, biên độ, thời gian             │
│ ECG thực: PTB-XL, PTB, PhysioNet 2007 → kiểm tra chất lượng              │
│ M1 Tiền xử lý chung → ECG 12×600 (mV + chuẩn hoá) → kho HDF5             │
└──────────────────────────────────────────────────────────────────────────┘
                                   │
┌─ KHỐI B · MẠNG HỌC ĐƯỢC ─────────▼───────────────────────────────────────┐
│ M2 Bộ mã hoá ECG (thời gian + tần số) → token Z                          │
│ M3 Cầu nối ECG → nút (cross-attention, 576 truy vấn nút) → F             │
│ M4 Giải mã đồ thị (GAT trên lưới thất) → F'                              │
│ M5 Đầu tham số → (a_i, r_i, s_i) mỗi nút                                 │
└──────────────────────────────────────────────────────────────────────────┘
                                   │
┌─ KHỐI C · LÕI VẬT LÝ KHẢ VI (không học) ─▼───────────────────────────────┐
│ M6 Bộ sinh TMP: û = g(a, r, s)                                           │
│ M7 Lớp thuận:   ŷ = H · û   (H cố định 12×576)                           │
└──────────────────────────────────────────────────────────────────────────┘
                                   │
┌─ KHỐI D · ĐẦU RA & HÀM MẤT MÁT ──▼───────────────────────────────────────┐
│ M8 Phân đoạn: gộp s_i theo 17 đoạn → vùng LAD/LCX/RCA                    │
│ M9 Bất định: ensemble 3 mô hình hoặc MC-dropout                          │
│ Loss: L_sup + L_fwd(ŷ, y) + L_eik + L_graph + L_seg                      │
│ Đầu ra: bull's-eye 17 đoạn, bản đồ sẹo 3D, độ xuyên thành, bất định     │
└──────────────────────────────────────────────────────────────────────────┘
```

Chỉ khối B có tham số học. Khối C là công thức vật lý cố định, dùng chung cho cả sinh dữ liệu (M0) lẫn trong mạng — đảm bảo dữ liệu và mô hình dùng đúng một mô hình điện sinh lý.

### 5.2. Khối A — Dữ liệu

**M0 – Bộ mô phỏng**
1. **Hình học & ma trận thuận `H`** (theo thứ tự ưu tiên, đều chỉ cần phần mềm):
   - (a) Lưới thất, lồng ngực và ma trận chuyển lấy từ file dữ liệu đi kèm ECGsim (cần xác minh định dạng trong tuần đầu).
   - (b) Dự phòng: tự tính EDL trong môi trường đồng nhất vô hạn bằng góc khối, không cần BEM: `Φ(x, t) ≈ −(1/4π) · Σ_n Ω_n(x) · V_n(t)`, với `Ω_n(x)` là góc khối mảnh bề mặt quanh nút n chắn từ điện cực x (công thức van Oosterom–Strackee); hình học từ ECGsim hoặc PhysioNet 2007. Sai lệch biên độ do bỏ qua dị biệt độ dẫn được bù bằng hệ số khuếch đại toàn cục.
   - 9 điện cực → 12 chuyển đạo bằng ma trận tổ hợp `L` (12×9), tham chiếu Wilson's Central Terminal: `H = L · A[điện cực, :]`. Kiểm tra: tổng mỗi hàng ≈ 0.
2. **Trình tự kích hoạt:** Dijkstra đa nguồn trên đồ thị lưới (`scipy.sparse.csgraph`); cạnh tiếp tuyến 0,7 m/s, cạnh xuyên thành 0,28 m/s; 3–5 điểm khởi phát nội tâm mạc; nút sẹo bị loại khỏi đồ thị (sóng kích hoạt đi vòng quanh sẹo).
3. **Tái cực:** `r_i = a_i + APD_i`, APD 200–300 ms với gradient đáy–mỏm và nội–thượng tâm mạc.
4. **TMP:** `u_i(t) = (1 − s_i)·[V_rest + A·σ(β_d(t − a_i))·(1 − σ(β_r(t − r_i)))] + s_i·V_rest`, V_rest = −85 mV, 1 kHz, T = 600.
5. **Kịch bản nhồi máu:** vùng LAD/LCX/RCA (~15% đa nhánh, ~10% bình thường); lan từ nút gốc theo khoảng cách địa lý (3–40% thất trái); dưới nội tâm mạc (chỉ nút nội tâm mạc) hoặc xuyên thành (cả hai lớp); vùng viền `0 < s_i < 1`; biến thiên vận tốc ±20%, APD ±15%.
6. **Nhãn:** `s, a, r` (576), nhãn 17 đoạn (≥ 2 nút bất thường, theo [P2]), vùng mạch, độ xuyên thành theo đoạn, % thất trái bị sẹo. Chia 8:1:1 theo *nút gốc và vùng*, không chia ngẫu nhiên từng mẫu.
7. **Kiểm định bộ mô phỏng:** so với ECGsim GUI trên 10–20 cấu hình (r ≥ 0,98); kiểm tra ECG bình thường (QRS 80–110 ms, QT 350–450 ms); so sánh với ECG thực PTB-XL cùng vùng nhồi máu bằng DTW và t-test biên độ/thời gian sóng (như Fig. 4–5 [P1]).

**A2 – Tăng cường (chỉ cho mô phỏng, áp trước M1)**
| Kiểu | Phạm vi | Xác suất |
|---|---|---|
| Nhiễu thực NSTDB (bw, em, ma) | SNR 6–24 dB | 0,8 |
| Nhiễu Gauss trắng | 20–30 dB | 0,5 |
| Nhiễu điện lưới | 50/60 Hz, 0,01–0,05 mV | 0,2 |
| Lệch điện cực trước tim | Trộn tuyến tính lead kề, ví dụ `V2' = 0,85·V2 + 0,15·V3` | 0,5 |
| Biên độ | ×0,8–1,2 toàn cục, ×0,9–1,1 từng lead | 0,5 |
| Thời gian | Dịch ±10 ms, co giãn ±5% | 0,3 |

Với dữ liệu mô phỏng, đích của `L_fwd` là ECG **sạch** (trước khi thêm nhiễu).

**M1 – Tiền xử lý chung (cho cả ECG thực và ECG mô phỏng đã tăng cường)**
Resample 1 kHz → Butterworth high-pass bậc 5, 1 Hz, zero-phase → (notch 50 Hz nếu cần) → low-pass 80–100 Hz → khử nhiễu SWT 6 mức + soft threshold → phát hiện R → median beat (loại nhịp tương quan < 0,9) → căn QRS onset về t ≈ 10 ms, cắt/pad về T = 600 → trừ mức đoạn PR → hai bản: `ecg_mV` (cho `L_fwd`) và `ecg_norm` (đầu vào mạng). Không chuẩn hoá z-score riêng từng lead trước `L_fwd`. Kiểm tra chất lượng: loại lead phẳng, bão hoà, đảo dây chi, < 3 nhịp hợp lệ.

**Lưu trữ:** HDF5; chỉ lưu tham số `(a, r, s)` thay vì TMP (TMP dựng lại bằng M6 trên GPU/CPU khi huấn luyện) → 20.000 ca ≈ 70 MB tham số + ≈ 600 MB ECG.

### 5.3. Khối B — Mạng học được
| Module | Vào → Ra | Thành phần |
|---|---|---|
| **M2 Bộ mã hoá ECG** | `12×T` → `Z ∈ ℝ^{L×d}` (d = 128) | Nhánh thời gian: Conv1D patch 20 ms + Transformer; nhánh tần số: DWT 4 mức; hợp nhất bằng attention |
| **M3 Cầu nối ECG → nút** | `Z` + nhúng nút `E ∈ ℝ^{N×d}` → `F ∈ ℝ^{N×d}` | Nhúng nút = toạ độ 3D + ID phân đoạn + vector riêng Laplacian; cross-attention (Q = nút, K/V = token ECG) |
| **M4 Giải mã đồ thị** | `F` → `F'` | 3–4 lớp GAT trên lưới tam giác, residual + LayerNorm |
| **M5 Đầu tham số** | `F'` → `(a, r, s) ∈ ℝ^{N×3}` | MLP; `a`, `r` softplus với ràng buộc `r > a`; `s` sigmoid |

Kích thước ước tính 1–3 triệu tham số. *(Tuỳ chọn để so sánh: phiên bản unrolled k vòng lặp kiểu FISTA như FGIN.)*

### 5.4. Khối C — Lõi vật lý khả vi
- **M6 Bộ sinh TMP:** cùng công thức với M0 bước 4, cài đặt bằng PyTorch để lan truyền gradient về `(a, r, s)`.
- **M7 Lớp thuận:** `ŷ = H·û`, `H` cố định (12×576), kèm hệ số khuếch đại toàn cục ước lượng theo bản ghi khi áp cho ECG thực.

### 5.5. Khối D — Đầu ra và hàm mất mát
- **M8 Phân đoạn:** gộp `s_i` theo 17 đoạn (mean/attention pooling) → xác suất sẹo từng đoạn → suy ra vùng LAD/LCX/RCA.
- **M9 Bất định:** deep ensemble 3 mô hình (hoặc MC-dropout nếu chỉ có CPU) → bản đồ phương sai trên lưới và độ tin cậy theo đoạn.

```
L = L_sup + λ_f·L_fwd + λ_e·L_eik + λ_g·L_graph + λ_s·L_seg
```
| Thành phần | Công thức (khái quát) | Áp dụng cho |
|---|---|---|
| `L_sup` | Huber(û, u) + BCE/Dice(s, s^GT) + L1(a, a^GT) | Chỉ dữ liệu mô phỏng |
| `L_fwd` | Pseudo-Huber(H·û − y) | Mô phỏng + ECG thực không nhãn |
| `L_eik` | Σ_i ( ‖∇a_i‖·v_i − 1 )² trên lưới | Mọi mẫu |
| `L_graph` | Σ_(i,j) w_ij·(1 − abs(s_i − s_j))·‖a_i − a_j‖² … | Mọi mẫu |
| `L_seg` | BCE đa nhãn 17 phân đoạn | Mô phỏng (+ nhãn vùng yếu PTB-XL nếu dùng) |

### 5.6. Chiến lược huấn luyện
| Giai đoạn | Dữ liệu | Module cập nhật | Loss |
|---|---|---|---|
| 1. Có giám sát | Mô phỏng + tăng cường | M2–M5 | Tất cả |
| 2. Tự giám sát | PTB-XL không nhãn (chia theo `strat_fold`, theo bệnh nhân), trộn ~30% batch mô phỏng | M2–M5 (có thể đóng băng M4) | `L_fwd + L_eik + L_graph` (+ `L_sup` với batch mô phỏng) |
| 3. Ensemble | Lặp 1–2 với 3 seed | — | — |

### 5.7. Phương pháp so sánh (baselines)
- **Cổ điển:** Tikhonov bậc 0/2, Total Variation, ISTA/FISTA (cùng `H`).
- **Học sâu:** (a) CNN/ResNet-1D phân loại 17 phân đoạn trực tiếp; (b) mạng dự đoán TMP trực tiếp 576×T cùng backbone (kiểm chứng RQ1); (c) tái hiện rút gọn FGIN theo mô tả [P1].
- **So sánh văn bản:** kết quả công bố của FGIN và các nghiên cứu trên PhysioNet 2007 (Bảng IV [P1]).

### 5.8. Thí nghiệm ablation (RQ3)
Bỏ lần lượt: nhánh tần số (M2) · cross-attention (M3 → MLP) · GAT (M4) · tham số hoá (M5 + M6 → dự đoán TMP trực tiếp) · `L_fwd` · `L_eik` · `L_graph` · tăng cường sim2real · giai đoạn tự giám sát. Phân tích độ nhạy siêu tham số λ.

### 5.9. Chỉ số đánh giá
| Mức | Chỉ số |
|---|---|
| Tái tạo (mô phỏng) | Pearson r, RMSE, SSIM của TMP; MAE thời điểm kích hoạt; Dice vùng sẹo trên lưới |
| Định vị theo phân đoạn | Accuracy, Sensitivity, Specificity, PPV, NPV, F1, AUC; **Segment Overlap (SO)**; **Centroid Estimates Distance (CED)** |
| Theo vùng mạch vành | Accuracy, F1, AUC cho LAD/LCX/RCA và SVT/DVT/TVT |
| Độ bền | Hiệu năng theo SNR và mức trộn lead |
| Độ bất định | Expected Calibration Error (ECE), tương quan độ bất định – sai số |
| Thống kê | Khoảng tin cậy 95% bằng bootstrap; Wilcoxon signed-rank so sánh cặp mô hình |

### 5.10. Công cụ phần mềm và tài nguyên tính toán
| Hạng mục | Công cụ (miễn phí) | Ước tính trên laptop |
|---|---|---|
| Hình học & kiểm chứng mô phỏng | ECGsim (Windows), `numpy`, `trimesh`/`meshio` | Làm một lần |
| Mô phỏng | `numpy`, `scipy.sparse.csgraph`, `torch` | ~1–5 ms/ca → 20.000 ca trong vài phút (CPU) |
| Đọc dữ liệu PhysioNet | `wfdb` | Tổng vài GB, tải một lần |
| Tiền xử lý | `scipy.signal`, `PyWavelets`, `neurokit2`, `joblib` | PTB-XL ≈ 1–3 giờ CPU, lưu cache |
| Mô hình | `PyTorch`, `PyTorch Geometric` | 1–3 triệu tham số; GPU rời 4–6 GB: vài phút/epoch; chỉ CPU: chậm ~5–10 lần (có thể hạ 500 Hz, T = 300) |
| Lưu trữ | `h5py` | < 1 GB cho dữ liệu mô phỏng |
| Trực quan hoá | `pyvista`/`plotly`, `matplotlib`, ParaView | — |
| Quản lý thí nghiệm | `git`, TensorBoard hoặc MLflow (chạy cục bộ) | — |

*Các ước tính thời gian dựa trên kích thước bài toán, sẽ được đo lại khi cài đặt.*

---

## 6. Đóng góp dự kiến
1. **Phương pháp:** mô hình học sâu với **đầu ra tham số điện sinh lý + bộ sinh TMP và lớp thuận khả vi**, cho phép ràng buộc vật lý tường minh và huấn luyện tự giám sát trên ECG thực — điểm khác biệt chính so với FGIN/AI-MI-12ECG.
2. **Dữ liệu & công cụ:** pipeline mô phỏng ECG–TMP mở bằng Python, chạy trên laptop, có mô phỏng sẹo không xuyên thành và tăng cường sim2real.
3. **Thực nghiệm:** đánh giá tái lập được hoàn toàn trên dữ liệu công khai (PhysioNet 2007, PTB-XL, PTB), kèm ablation và phân tích độ bất định.
4. **Sản phẩm:** mã nguồn, mô hình đã huấn luyện, demo trực quan hoá bull's-eye 17 phân đoạn + bản đồ 3D.

---

## 7. Kế hoạch thực hiện (≈ 16 tuần – HK2 năm 4)

| Tuần | Công việc | Sản phẩm |
|---|---|---|
| 1–2 | Tổng quan tài liệu; **xác minh dữ liệu hình học/ma trận của ECGsim và PhysioNet 2007**; tải dữ liệu PhysioNet | Chương 1–2 nháp; quyết định phương án `H` |
| 3–5 | Khối A–C: `physics/` (lưới, `H`, M6, M7), Dijkstra, kịch bản MI, kiểm chứng với ECGsim | Bộ dữ liệu mô phỏng v1 + báo cáo độ tin cậy (DTW, t-test) |
| 6 | M1 trên PTB-XL, PTB, PhysioNet 2007; ánh xạ nhãn vùng; kho HDF5 | Bộ dữ liệu thực đã chuẩn hoá |
| 7–8 | Baseline cổ điển (Tikhonov, TV, FISTA) + CNN phân loại | Bảng kết quả baseline |
| 9–11 | Khối B + D: huấn luyện EPG-Net (giai đoạn 1), mạng TMP-trực-tiếp, FGIN rút gọn | Kết quả mô phỏng chính |
| 12 | Giai đoạn 2 tự giám sát trên PTB-XL; ensemble / MC-dropout | Kết quả kiểm định ngoài |
| 13 | Ablation, phân tích độ nhạy, độ bền theo nhiễu | Bảng ablation |
| 14–15 | Viết luận văn, hình vẽ, demo | Bản thảo hoàn chỉnh |
| 16 | Chỉnh sửa, chuẩn bị bảo vệ | Slide, mã nguồn công khai |

**Phương án dự phòng (nếu chậm tiến độ):** bỏ MT5 (bất định, xuyên thành) và giai đoạn tự giám sát → vẫn còn đóng góp chính là tham số hoá điện sinh lý + ràng buộc vật lý, đánh giá trên mô phỏng + PhysioNet 2007.

---

## 8. Rủi ro và phương án xử lý

| Rủi ro | Mức | Phương án |
|---|---|---|
| Không trích được hình học / ma trận chuyển từ ECGsim | Cao | Tự tính EDL bằng góc khối trong môi trường đồng nhất (không cần BEM), hình học từ ECGsim hoặc PhysioNet 2007 |
| Không có dữ liệu ECG + LGE để kiểm định tiêu chuẩn vàng | Cao (chấp nhận) | Giới hạn có chủ đích của nghiên cứu in-silico; dùng PhysioNet 2007 (nhãn từ MRI, 4 ca) + nhãn yếu PTB-XL/PTB |
| Nhãn PTB-XL là nhãn ECG, không phải nhãn ảnh | Trung bình | Chỉ dùng làm "mức phù hợp theo vùng"; báo cáo tách riêng |
| `L_fwd` trên ECG thực bị ảnh hưởng do hình học bệnh nhân khác lưới chuẩn | Trung bình | Hệ số khuếch đại toàn cục, loss bền (Pseudo-Huber), λ_f nhỏ, theo dõi trên tập kiểm định |
| Mô hình hội tụ về nghiệm tầm thường (không có sẹo) | Trung bình | Cân bằng lớp, Dice loss, curriculum sẹo lớn → nhỏ |
| Laptop không có GPU / GPU yếu | Trung bình | Mô hình gọn; hạ 500 Hz (T = 300); MC-dropout thay ensemble; mixed precision |

---

## 9. Đánh giá phản biện hai bài nền tảng (để dùng trong chương tổng quan)

- **Tính tự kiểm chứng thấp:** cả hai bài cùng một nhóm tác giả, dùng dữ liệu riêng của BV Anzhen; 46 BN trong FGIN có thể trùng với nhóm 182 BN của [P2]. Mã nguồn không công khai.
- **Chỉ số tương quan R = 0,955 ở [P2]** được tính trên vị trí phân đoạn (Fig. 3) — biểu đồ cho thấy nhiều điểm lệch xa đường chéo; nên bổ sung Dice/SO theo bệnh nhân.
- **Loại trừ 7 BN do "ECG map unrecognition"** có thể gây thiên lệch chọn mẫu — đề tài sẽ báo cáo hiệu năng trên *toàn bộ* mẫu, kể cả ca thất bại.
- **So sánh với bác sĩ** chỉ dùng một bác sĩ đọc, ở mức vùng mạch vành.
- **Một lưới tim chuẩn**, đầu ra nhị phân, chỉ MI mạn — đều được tác giả thừa nhận.

---

## 10. Dự kiến cấu trúc luận văn
1. Mở đầu — bối cảnh, vấn đề, mục tiêu, đóng góp
2. Cơ sở lý thuyết — điện sinh lý tim, TMP, mô hình EDL, bài toán thuận/ngược ECG, mô hình 17 phân đoạn AHA, học sâu trên đồ thị, học có ràng buộc vật lý
3. Tổng quan nghiên cứu liên quan — ECGi cổ điển, AI-ECG phát hiện MI, FGIN & AI-MI-12ECG, phân tích khoảng trống
4. Phương pháp đề xuất — khối A (dữ liệu & mô phỏng), khối B (mạng), khối C (lõi vật lý), khối D (đầu ra & loss), chiến lược huấn luyện
5. Thực nghiệm và kết quả — dữ liệu, baseline, kết quả mô phỏng, kiểm định ngoài, ablation, độ bền
6. Thảo luận — ý nghĩa, giới hạn của nghiên cứu in-silico
7. Kết luận và hướng phát triển

---

## 11. Tài liệu tham khảo chính (khởi điểm)
1. Lian S. et al. FGIN. *IEEE TBME* 2024;71(9):2599–2611.
2. Wang H. et al. AI-MI-12ECG. *Eur Heart J Digit Health* 2025;6:939–948.
3. van Oosterom A., Oostendorp T.F. ECGSIM: an interactive tool for studying the genesis of QRST waveforms. *Heart* 2004;90:165–168.
4. van Oosterom A., Strackee J. The solid angle of a plane triangle. *IEEE TBME* 1983;30(2):125–126.
5. Cerqueira M.D. et al. Standardized myocardial segmentation and nomenclature for tomographic imaging of the heart (AHA 17-segment). *Circulation* 2002;105:539–542.
6. Wagner P. et al. PTB-XL, a large publicly available electrocardiography dataset. *Scientific Data* 2020;7:154.
7. Goldberger A.L. et al. PhysioBank, PhysioToolkit, and PhysioNet. *Circulation* 2000;101:e215–e220.
8. Horáček B.M. et al. Noninvasive electrocardiographic imaging of chronic myocardial infarct scar. *J Electrocardiol* 2015;48:952–958.
9. Wang L. et al. Physiological-model-constrained noninvasive reconstruction of volumetric myocardial transmembrane potentials. *IEEE TBME* 2010;57(2):296–315.
10. Veličković P. et al. Graph attention networks. *ICLR* 2018.
11. Raissi M., Perdikaris P., Karniadakis G.E. Physics-informed neural networks. *J Comput Phys* 2019;378:686–707.
12. Attia Z.I. et al. Application of artificial intelligence to the electrocardiogram. *Eur Heart J* 2021;42:4717–4730.
13. Gillette K. et al. A framework for the generation of digital twins of cardiac electrophysiology from clinical 12-leads ECGs. *Med Image Anal* 2021;71:102080.

> *Cần bổ sung khi làm tổng quan: các nghiên cứu ECGi bằng học sâu (VAE, LISTA, GCN-ISTA), digital twin tim từ 12 chuyển đạo, và PINN/eikonal cho điện sinh lý tim. Cấu trúc dữ liệu PhysioNet 2007 và các file dữ liệu của ECGsim cần được kiểm tra trực tiếp ở tuần 1–2.*
