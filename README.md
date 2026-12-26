# Cánh tay robot và băng tải phân loại sản phẩm theo màu

Bài tập lớn Kỹ thuật lập trình trong Cơ điện tử, Đại học Bách khoa Hà Nội, học kỳ 2026.1. Webcam nhận diện hộp màu vàng, trắng, xanh lá bằng YOLO; cánh tay robot gắp hộp trên băng tải rồi thả vào vị trí theo màu.

<p align="center">
  <img src="docs/assets/canh_tay.jpg" alt="Cánh tay robot" width="34%">
  <img src="docs/assets/bang_tai.jpg" alt="Băng tải và cơ cấu hất vật" width="62%">
</p>

## Hệ thống gồm những gì

```mermaid
flowchart LR
  W[Webcam USB] --> P[Python: YOLO, OpenCV]
  P -- HTTP cổng 5000 --> G[Giao diện C# WinForms]
  G <-- Serial 115200 --> A[Arduino Uno]
  A --> S[PCA9685: 5 servo cánh tay]
  A --> B[Cầu H: động cơ băng tải]
  A --> H[2 servo hất vật]
  I[3 cảm biến IR] --> A
```

| Thành phần | Chi tiết |
| --- | --- |
| Cánh tay | 4 bậc tự do và 1 kẹp, 5 servo |
| Điều khiển | Arduino Uno, PCA9685, có động học thuận và nghịch |
| Băng tải | Động cơ DC, tự dừng khi cảm biến IR ở cuối thấy vật |
| Nhận diện | Mô hình YOLO26s huấn luyện cho 3 màu, webcam 640 × 480 |
| Giao diện | C# WinForms, .NET Framework 4.7.2 |

## Cấu trúc repo

| Thư mục | Nội dung |
| --- | --- |
| [`firmware/`](firmware/robot_ik_v2_bangtai) | Code Arduino: động học, chuỗi gắp thả, băng tải, hất vật |
| [`python/`](python) | Nhận diện màu, hiệu chuẩn camera, máy chủ gửi dữ liệu cho giao diện, mô hình `yeulanba.pt` |
| [`gui/`](gui) | Giao diện điều khiển C# |
| [`docs/PHAN_CUNG.md`](docs/PHAN_CUNG.md) | Đấu dây, servo, nguồn, băng tải |
| [`docs/DONG_HOC.md`](docs/DONG_HOC.md) | Công thức động học và chu trình gắp |
| [`docs/LENH_SERIAL.md`](docs/LENH_SERIAL.md) | Các lệnh gửi xuống Arduino |
| [`docs/NHAN_DIEN.md`](docs/NHAN_DIEN.md) | Nhận diện màu và hiệu chuẩn camera |

## Cài đặt

**1. Arduino.** Mở [`robot_ik_v2_bangtai.ino`](firmware/robot_ik_v2_bangtai/robot_ik_v2_bangtai.ino), cài thư viện **Adafruit PWM Servo Driver Library** và **Servo**, chọn board **Arduino Uno** rồi nạp.

**2. Python.** Chạy trên Windows, vì camera mở qua DirectShow:

```
cd python
pip install -r requirements.txt
```

Lệnh `python` trong Command Prompt phải trỏ tới bản Python đã cài các thư viện này. Nếu không mở được webcam, đổi `CAM_INDEX` trong `nhandienvatos_gui_green.py` thành 1.

**3. Giao diện.** Mở `gui/GUI_DAT_KTLT.slnx` bằng Visual Studio, chờ khôi phục gói Newtonsoft.Json rồi bấm Start. Giữ nguyên cấu trúc thư mục để giao diện tự tìm được script trong `python/`.

## Vận hành

1. Cấp nguồn riêng 5–6 V cho servo, nối chung GND với Arduino, cắm USB.
2. Đóng Serial Monitor, mở giao diện, chọn cổng COM, bấm **Kết nối** rồi chờ khoảng 2 giây.
3. Bấm **BẬT WEBCAMERA**. Lần đầu mất một lúc để nạp mô hình.
4. Bấm **Chạy** để băng tải chạy.
5. Chọn một trong hai cách gắp:
   - **Chế độ TỰ ĐỘNG**: có vật ổn định là robot gắp bằng chuỗi góc cố định.
   - **GẮP ĐỘNG HỌC**: robot gắp theo tọa độ camera đo được. Cần [hiệu chuẩn camera](docs/NHAN_DIEN.md#hiệu-chuẩn-camera) trước.

> Nút **TẠM DỪNG** chỉ dừng bằng phần mềm. Khi có nguy hiểm, ngắt nguồn servo và động cơ.

![Giao diện điều khiển](docs/assets/giao_dien.png)

Ảnh chụp ở một phiên bản trước. Bản hiện tại có thêm nút GẮP ĐỘNG HỌC.

## Kết quả thử nhận diện

| Màu | Số lần thử | Nhận đúng | Tỉ lệ |
| --- | :---: | :---: | :---: |
| Vàng | 50 | 50 | 100% |
| Trắng | 50 | 48 | 96% |
| Xanh lá | 50 | 49 | 98% |
| **Tổng** | **150** | **147** | **98%** |

Số liệu lấy từ báo cáo bài tập lớn, 12/2026.

## Hạn chế

- Chỉ phân biệt ba màu; kết quả phụ thuộc ánh sáng và dữ liệu huấn luyện.
- Servo không có phản hồi vị trí, nên góc hiện tại là góc đã ra lệnh.
- Chế độ tự động dùng góc cố định, vật phải dừng đúng chỗ ở cuối băng tải.

## Thực hiện

Đào Công Đạt, Nhóm 6. Giảng viên hướng dẫn: Lý Hoàng Hiệp.
