# Hướng dẫn cài đặt - Traffic License Plate Detector

## Yêu cầu hệ thống

- **Python**: 3.8 hoặc cao hơn
- **RAM**: Tối thiểu 4GB (khuyến nghị 8GB+)
- **GPU**: Không bắt buộc nhưng khuyến nghị để tăng tốc xử lý
- **Dung lượng ổ cứng**: Đủ để lưu video đầu ra và hình ảnh biển số

## Bước 1: Cài đặt Python

1. Tải Python 3.8+ từ [python.org](https://www.python.org/downloads/)
2. Cài đặt với tùy chọn "Add Python to PATH"
3. Kiểm tra cài đặt:
   ```bash
   python --version
   pip --version
   ```

## Bước 2: Cài đặt các thư viện cần thiết

1. Mở Command Prompt hoặc PowerShell
2. Điều hướng đến thư mục dự án
3. Cài đặt các thư viện:
   ```bash
   pip install -r requirements.txt
   ```

### Cài đặt thủ công (nếu cần):
```bash
pip install ultralytics>=8.0.0
pip install opencv-python>=4.8.0
pip install numpy>=1.24.0
pip install PyYAML>=6.0
pip install Pillow>=9.0.0
```

## Bước 3: Chuẩn bị mô hình YOLO

1. Đặt file mô hình (.pt) vào thư mục `models/`
2. Cập nhật đường dẫn mô hình trong `config/config.yaml`:
   ```yaml
   model:
     path: "models/your_trained_model.pt"
   ```

## Bước 4: Chuẩn bị video đầu vào

1. Đặt video giao thông vào thư mục `data/input/`
2. Hỗ trợ các định dạng: MP4, AVI, MOV, MKV

## Bước 5: Cấu hình ứng dụng

Chỉnh sửa file `config/config.yaml` theo nhu cầu:

### Cấu hình ROI (Vùng quan tâm):
```yaml
roi:
  enabled: true
  x1: 100    # Tọa độ x1
  y1: 100    # Tọa độ y1  
  x2: 800    # Tọa độ x2
  y2: 600    # Tọa độ y2
```

### Cấu hình frame sampling:
```yaml
frame_sampling:
  skip_frames: 5  # Xử lý 1 frame mỗi 5 frames
```

### Cấu hình ngưỡng phát hiện:
```yaml
model:
  confidence_threshold: 0.6  # Ngưỡng tin cậy tối thiểu
  iou_threshold: 0.45        # Ngưỡng IoU cho NMS
```

## Bước 6: Chạy ứng dụng

### Chạy cơ bản:
```bash
python main.py data/input/traffic_video.mp4
```

### Chạy với cấu hình tùy chỉnh:
```bash
python main.py --config config/custom_config.yaml data/input/traffic_video.mp4
```

### Chạy demo kiểm tra:
```bash
python demo_setup.py
```

## Bước 7: Kiểm tra kết quả

Sau khi chạy xong, kiểm tra:

1. **Hình ảnh biển số**: `data/output/cropped_plates/`
2. **Video có chú thích**: `data/output/annotated_video.mp4`

## Xử lý sự cố

### Lỗi "Model not found":
- Kiểm tra file mô hình có tồn tại trong `models/`
- Kiểm tra đường dẫn trong `config/config.yaml`

### Lỗi "Video not found":
- Kiểm tra đường dẫn video đầu vào
- Kiểm tra định dạng video có được hỗ trợ

### Lỗi "Permission denied":
- Kiểm tra quyền ghi trong thư mục `data/output/`
- Chạy với quyền administrator nếu cần

### Lỗi "Module not found":
- Cài đặt lại các thư viện: `pip install -r requirements.txt`
- Kiểm tra Python path

### Hiệu suất chậm:
- Giảm `skip_frames` trong cấu hình
- Sử dụng GPU nếu có
- Giảm kích thước ROI

## Cấu trúc mô hình YOLO

Mô hình phải được huấn luyện với 2 lớp:
- **Class 0**: license_plate
- **Class 1**: car

Ứng dụng chỉ xử lý các phát hiện của class 0.

## Hỗ trợ

Nếu gặp vấn đề, hãy kiểm tra:
1. Log lỗi trong console
2. Cấu hình trong `config/config.yaml`
3. Định dạng video đầu vào
4. Phiên bản Python và các thư viện
