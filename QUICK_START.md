# Hướng dẫn nhanh - Traffic License Plate Detector

## 🚀 Bắt đầu nhanh

### Bước 1: Cài đặt
```bash
pip install -r requirements.txt
```

### Bước 2: Chuẩn bị mô hình
1. Đặt file mô hình YOLO (.pt) vào thư mục `models/`
2. Cập nhật đường dẫn trong `config/config.yaml` nếu cần

### Bước 3: Chạy ứng dụng
```bash
python main.py data/input/your_video.mp4
```

## 📁 Cấu trúc dự án

```
traffic_license_plate_detector/
├── src/                    # Mã nguồn
├── models/                 # Mô hình YOLO (.pt)
├── data/
│   ├── input/             # Video đầu vào
│   └── output/            # Kết quả
│       └── cropped_plates/ # Hình ảnh biển số
├── config/
│   └── config.yaml        # Cấu hình
├── main.py               # Chạy ứng dụng
└── requirements.txt      # Dependencies
```

## ⚙️ Cấu hình chính

### ROI (Vùng quan tâm)
```yaml
roi:
  enabled: true
  x1: 100    # Tọa độ x1
  y1: 100    # Tọa độ y1
  x2: 800    # Tọa độ x2
  y2: 600    # Tọa độ y2
```

### Frame Sampling
```yaml
frame_sampling:
  skip_frames: 5  # Xử lý 1 frame mỗi 5 frames
```

### Ngưỡng phát hiện
```yaml
model:
  confidence_threshold: 0.6  # Ngưỡng tin cậy
  iou_threshold: 0.45        # Ngưỡng IoU
```

## 🎯 Kết quả đầu ra

1. **Hình ảnh biển số**: `data/output/cropped_plates/plate_001.jpg`
2. **Video có chú thích**: `data/output/annotated_video.mp4`

## 🔧 Sử dụng nâng cao

### Chạy với cấu hình tùy chỉnh
```bash
python main.py --config config/custom_config.yaml data/input/video.mp4
```

### Xử lý nhiều video
```python
# Xem example_usage.py để biết cách xử lý batch
```

## 🐛 Xử lý sự cố

### Lỗi "Model not found"
- Kiểm tra file .pt trong thư mục `models/`
- Cập nhật đường dẫn trong `config/config.yaml`

### Lỗi "Video not found"
- Kiểm tra đường dẫn video
- Đảm bảo video ở định dạng được hỗ trợ (MP4, AVI, MOV)

### Hiệu suất chậm
- Tăng `skip_frames` trong cấu hình
- Giảm kích thước ROI
- Sử dụng GPU nếu có

## 📋 Yêu cầu mô hình

Mô hình YOLO phải có 2 lớp:
- **Class 0**: license_plate
- **Class 1**: car

Ứng dụng chỉ xử lý class 0 (license_plate).

## 📞 Hỗ trợ

- Đọc `README.md` để biết thêm chi tiết
- Xem `INSTALLATION.md` để hướng dẫn cài đặt đầy đủ
- Chạy `python example_usage.py` để xem ví dụ sử dụng

