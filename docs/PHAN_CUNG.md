# Phần cứng

## Bảng chân Arduino Uno

| Chân | Nối tới | Ghi chú |
| --- | --- | --- |
| A4, A5 | SDA, SCL của PCA9685 | Địa chỉ I2C 0x40 |
| 6, 7 | 2 cảm biến IR ở vị trí hất | Mức LOW là có vật |
| 8 | Cảm biến IR cuối băng tải | Mức LOW là có vật |
| 9, 10 | 2 servo hất vật | |
| 11, 12 | IN1, IN2 của mạch cầu H | Động cơ băng tải |
| GND | GND chung | Arduino, PCA9685, cảm biến, cầu H và nguồn servo |

## Servo cánh tay

| Trục trên giao diện | Kênh PCA9685 (ID) | Vai trò | Xung 0°–180° (µs) | Góc HOME |
| :---: | :---: | --- | --- | :---: |
| 1 | 0 | Đế | 544–2400 | 40° |
| 2 | 1 | Vai | 544–2400 | 160° |
| 3 | 3 | Khuỷu | 544–2400 | 45° |
| 4 | 4 | Cổ tay | 600–2400 | 30° |
| 5 | 5 | Kẹp | 600–2400 | 60° |

Kênh 2 để trống. Tốc độ 100% tương ứng khoảng 66,7°/s; mặc định khi bật nguồn là 50%.

> Khi cấp điện, firmware coi như cánh tay đang ở HOME và xuất ngay góc HOME. Nếu tay đang ở tư thế khác, servo sẽ quay nhanh về đó, nên cần để trống khu vực xung quanh.

## Kích thước cánh tay

![Bản vẽ cạnh, đơn vị mm](assets/ban_ve_canh.png)

## Nguồn

- Servo dùng nguồn riêng 5–6 V. Không lấy từ chân 5V của Arduino.
- Nối chung GND giữa mọi nguồn.

## Băng tải

- Chạy thuận gặp vật ở cảm biến cuối thì dừng. Khi cảm biến trống liên tục 1 giây, băng tải tự chạy lại.
- Khi đảo chiều, động cơ nghỉ 300 ms trước khi chạy hướng mới.

## Cơ cấu hất vật

Mỗi cảm biến IR ở chân 6 và 7 điều khiển một servo. Có vật thì servo quay ra 85°, giữ 4 giây rồi thu về 0°. Phần này chạy độc lập với cánh tay.
