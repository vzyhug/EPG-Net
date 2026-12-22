# Đóng góp của nghiên cứu

Bản dùng cho chương Mở đầu và Kết luận. Mỗi đóng góp gắn với câu hỏi nghiên cứu và bằng chứng sẽ dùng để chứng minh.

| # | Đóng góp | Chứng minh bằng | RQ |
|---|---|---|---|
| 1 | **Phương pháp:** mạng dự đoán tham số điện sinh lý từng nút `(a, r, s)` thay vì TMP tự do, kết hợp bộ sinh TMP và lớp thuận `H` khả vi trong vòng huấn luyện | So EPG-Net với baseline dự đoán TMP trực tiếp cùng backbone (SSIM, SO, Dice) | RQ1 |
| 2 | **Học tự giám sát bằng ràng buộc vật lý:** tinh chỉnh trên ECG thực không nhãn qua `L_fwd`, `L_eik`, `L_graph` để thu hẹp khoảng cách sim2real | So trước/sau giai đoạn 2 trên PTB-XL, PTB, PhysioNet 2007 | RQ2 |
| 3 | **Hàm mất mát điện sinh lý tường minh** (eikonal, làm trơn nhận biết biên sẹo) và phân tích đóng góp từng thành phần | Ablation đề cương 5.8 | RQ3 |
| 4 | **Pipeline dữ liệu và mô phỏng mở, tái lập được:** chạy trên laptop, chỉ dữ liệu công khai, có sẹo không xuyên thành và tăng cường sim2real | Mã nguồn, báo cáo kiểm định bộ mô phỏng | — |
| 5 | **Đầu ra giàu thông tin hơn** cho người dùng: bull's-eye 17 đoạn, bản đồ 3D, độ xuyên thành, độ bất định | ECE, ví dụ trực quan | MT5 |

**Không phải đóng góp (giới hạn có chủ đích):** không kiểm định lâm sàng với tiêu chuẩn vàng LGE; nhãn PTB-XL/PTB là nhãn ECG; dùng một lưới tim chuẩn.
