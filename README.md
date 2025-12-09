# BFMC Autonomous Vehicle System

Hệ thống xe tự lái cho cuộc thi **Bosch Future Mobility Challenge (BFMC)**, được thiết kế để chạy trên nền tảng **NVIDIA Jetson Orin Nano**.

## 🎯 Tổng Quan

Dự án triển khai một kiến trúc phần mềm đa tiến trình (multiprocessing) cho xe tự hành, bao gồm 4 layer chính:

- **Input Layer**: Thu thập dữ liệu từ camera
- **Perception Layer**: Xử lý hình ảnh, nhận diện làn đường và vật thể
- **Control Layer**: Ra quyết định điều khiển dựa trên Finite State Machine (FSM)
- **Output Layer**: Thực thi lệnh điều khiển động cơ và servo

## 🏗️ Kiến Trúc Hệ Thống

```
┌─────────────┐         ┌──────────────────┐
│   Camera    │ ──────> │  Input Layer     │
└─────────────┘         └──────────────────┘
                               │ Pipe
                               ▼
                        ┌──────────────────┐         ┌─────────┐
                        │ Perception Layer │ ──────> │  Redis  │
                        └──────────────────┘         └─────────┘
                                                           │
                                                           ▼
                        ┌──────────────────┐         ┌─────────┐
                        │  Control Layer   │ <────── │  Redis  │
                        └──────────────────┘         └─────────┘
                               │ Pipe
                               ▼
                        ┌──────────────────┐
                        │  Output Layer    │
                        └──────────────────┘
                               │
                               ▼
                        ┌──────────────────┐
                        │ Actuators (Motor │
                        │    & Servo)      │
                        └──────────────────┘
```

## 📁 Cấu Trúc Dự Án

```
bfmc_autonomous/
├── main.py                 # Entry point, khởi tạo tất cả processes
├── config.ini             # File cấu hình (đang phát triển)
├── README.md              # Tài liệu dự án
└── src/
    ├── __init__.py
    ├── input_layer.py      # Thu thập dữ liệu camera
    ├── perception_layer.py # Xử lý hình ảnh, nhận diện
    ├── control_layer.py    # FSM và ra quyết định
    ├── output_layer.py     # Điều khiển actuators
    └── utils/
        ├── message_types.py   # Định nghĩa message types (đang phát triển)
        └── redis_handler.py   # Redis utility functions (đang phát triển)
```

## 🔧 Công Nghệ Sử Dụng

- **Python 3.x**: Ngôn ngữ lập trình chính
- **multiprocessing**: Chạy song song các tiến trình
- **Redis**: Database in-memory để chia sẻ dữ liệu giữa các tiến trình
- **NumPy**: Xử lý dữ liệu hình ảnh
- **OpenCV**: Xử lý hình ảnh (sẽ được tích hợp)

## 📦 Cài Đặt

### Yêu Cầu Hệ Thống

- NVIDIA Jetson Orin Nano (hoặc máy tính với GPU để phát triển)
- Python 3.8+
- Redis Server

### Cài Đặt Dependencies

```bash
# Cài đặt Redis
sudo apt-get update
sudo apt-get install redis-server

# Khởi động Redis
sudo systemctl start redis
sudo systemctl enable redis

# Cài đặt Python packages
pip install redis numpy opencv-python
```

## 🚀 Chạy Dự Án

### 1. Khởi động Redis Server

```bash
redis-server
```

### 2. Chạy chương trình chính

```bash
cd /path/to/bfmc_autonomous
python main.py
```

### 3. Dừng chương trình

Nhấn `Ctrl+C` để dừng tất cả processes một cách an toàn.

## 🧩 Chi Tiết Các Layer

### 1. Input Layer (`input_layer.py`)

**Chức năng:**
- Thu thập frames từ camera
- Hiện tại: Giả lập bằng random frames (480x640x3)
- Tương lai: Tích hợp camera thực

**Tần số:** 10 FPS (0.1s/frame)

### 2. Perception Layer (`perception_layer.py`)

**Chức năng:**
- Nhận frames từ Input Layer qua Pipe
- Xử lý hình ảnh để phát hiện:
  - **Lane Status**: `STRAIGHT`, `CURVE_LEFT`, `CURVE_RIGHT`
  - **Object Detection**: `NONE`, `STOP_SIGN`, `PEDESTRIAN`, `VEHICLE_FRONT`
- Lưu kết quả vào Redis

**Redis Keys:**
- `PERCEPTION:lane_status`
- `PERCEPTION:object_detected`

**Thuật toán sẽ triển khai:**
- Lane detection (OpenCV)
- Object detection (YOLO/TensorFlow Lite)
- Traffic sign recognition

### 3. Control Layer (`control_layer.py`)

**Chức năng:**
- Đọc dữ liệu perception từ Redis
- Triển khai Finite State Machine (FSM)
- Ra quyết định về speed và steering angle

**FSM States:**

| State | Trigger | Speed | Steering |
|-------|---------|-------|----------|
| `LANE_KEEPING` | Normal driving | 25 | Theo làn đường |
| `TAILING` | Vehicle ahead | 10 | Bám theo |
| `STOP` | Stop sign/Pedestrian | 0 | Giữ nguyên |

**Tần số:** 20 Hz (0.05s/loop)

### 4. Output Layer (`output_layer.py`)

**Chức năng:**
- Nhận control commands từ Control Layer
- Gửi lệnh đến:
  - Motor controller (speed)
  - Servo controller (steering)
- Hiện tại: In ra console để debug

**Command Format:**
```python
{
    'speed': 25,    # 0-100
    'steer': -15    # -30 to +30 degrees
}
```

## 🔍 Redis Data Flow

```python
# Perception Layer writes:
redis.set('PERCEPTION:lane_status', 'CURVE_LEFT')
redis.set('PERCEPTION:object_detected', 'VEHICLE_FRONT')

# Control Layer reads:
lane_status = redis.get('PERCEPTION:lane_status')
object_detected = redis.get('PERCEPTION:object_detected')
```

## 🛠️ Development Status

### ✅ Completed
- [x] Kiến trúc multiprocessing cơ bản
- [x] Communication giữa các layers (Pipes + Redis)
- [x] FSM logic trong Control Layer
- [x] Dummy data simulation

### 🚧 In Progress
- [ ] Tích hợp camera thực
- [ ] Thuật toán lane detection
- [ ] Object detection với YOLO
- [ ] PID controller cho steering
- [ ] Tích hợp motor/servo hardware

### 📝 TODO
- [ ] Hoàn thiện `config.ini`
- [ ] Triển khai `message_types.py`
- [ ] Triển khai `redis_handler.py`
- [ ] Logging system
- [ ] Error handling và recovery
- [ ] Unit tests
- [ ] Performance optimization
- [ ] Documentation đầy đủ

## 🐛 Debug & Testing

### Kiểm tra Redis

```bash
# Kết nối Redis CLI
redis-cli

# Xem tất cả keys
KEYS *

# Xem giá trị
GET PERCEPTION:lane_status
GET PERCEPTION:object_detected
```

### Monitor Processes

Chương trình sẽ in ra console:
- `[Input]` - Input Layer logs
- `[Perception]` - Perception Layer logs
- `[Output]` - Output Layer logs

## 📚 Tài Liệu Tham Khảo

- [BFMC Official Website](https://boschfuturemobility.com/)
- [Jetson Orin Nano Documentation](https://developer.nvidia.com/embedded/jetson-orin)
- [Redis Python Client](https://redis-py.readthedocs.io/)
- [OpenCV Documentation](https://docs.opencv.org/)

## 👥 Contributors

- Thang - Lead Developer

## 📄 License

This project is developed for BFMC competition purposes.

---

**Last Updated:** December 9, 2025
