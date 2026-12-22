"""Đọc cấu hình YAML. Mọi siêu tham số nằm trong configs/, không đặt cứng trong mã."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]


def load_config(path):
    path = Path(path)
    if not path.is_absolute():
        path = ROOT / path
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def resolve(path):
    """Đường dẫn tương đối trong cấu hình được tính từ thư mục gốc dự án."""
    path = Path(path)
    return path if path.is_absolute() else ROOT / path
