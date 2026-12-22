# Baseline học sâu

- `cnn_classifier`: ResNet-1D trên `12×T`, đầu ra đa nhãn 17 đoạn.
- `direct_tmp`: M2 + M3 + M4 rồi đầu ra `576×T` trực tiếp (bỏ M5, M6). Dùng cùng loss trừ phần tham số. Baseline chính cho RQ1.
- `fgin_lite`: tái hiện rút gọn FGIN [P1] (unrolled FISTA + multiwavelet attention + GAT).

## File dự kiến
`cnn_classifier.py`, `direct_tmp.py`, `fgin_lite.py`.
