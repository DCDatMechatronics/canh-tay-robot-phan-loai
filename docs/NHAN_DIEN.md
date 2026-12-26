# Nhận diện màu và hiệu chuẩn camera

![Ba loại vật: vàng, trắng, xanh lá](assets/ba_mau_vat.jpg)

## Các file

| File | Việc |
| --- | --- |
| `nhandienvatos_gui_green.py` | Mở webcam, chạy YOLO, chọn vật cần gắp, có cửa sổ hiệu chuẩn |
| `gui_bridge.py` | Máy chủ tại `http://127.0.0.1:5000` cho giao diện C# |
| `camera_calib.py` | Tính phép đổi từ pixel sang tọa độ robot |
| `camera_calib.json` | Kết quả hiệu chuẩn đã lưu |
| `yeulanba.pt` | Mô hình YOLO26s đã huấn luyện, 3 lớp: green, white, yellow |

| Địa chỉ | Trả về |
| --- | --- |
| `/detect` | Màu và vị trí của vật có độ tin cậy cao nhất |
| `/pick_target` | Vật được chọn để gắp, hoặc lý do không gắp được |
| `/video_feed` | Hình camera đã vẽ kết quả |
| `/health` | Kiểm tra máy chủ đã chạy |

## Cách chọn vật

- Chỉ nhận vật có độ tin cậy từ 0,4.
- Giao diện báo có vật khi cùng màu và gần như đứng yên trong 3 khung hình mới liên tiếp. Mỗi vật chỉ đếm một lần.
- Khi gắp theo tọa độ, chỉ lấy vật nằm trên băng tải (x từ 16 đến 26 cm). Nếu có nhiều vật, lấy vật có y lớn nhất, tức gần hộp thả nhất, để tay robot không quét qua vật khác.

## Hiệu chuẩn camera

Phải làm lại mỗi khi xê dịch webcam, robot hoặc băng tải. File `camera_calib.json` trong repo chỉ đúng với mô hình của nhóm (5 điểm, sai số trung bình 0,25 cm, lớn nhất 0,37 cm); lắp robot khác thì **xóa file này trước**.

1. Chạy `python nhandienvatos_gui_green.py` rồi mở giao diện C# và kết nối robot.
2. Trong ô X Y Z, nhập một điểm với Z = 9,5, ví dụ `21 0 9.5`, rồi bấm **Đi tới**.
3. Trong cửa sổ Python, gõ đúng X và Y đó, rồi bấm chuột vào giữa hai ngàm kẹp trên ảnh.
4. Lặp lại với 5 điểm rải đều trên băng tải. Gợi ý: (19,5; −2), (19,5; 5), (21,5; −2), (21,5; 5), (23; 2).
5. Bấm **TÍNH & LƯU**. Sai số lớn nhất nên dưới 1 cm; nếu cao hơn, bỏ điểm xấu và làm lại.

Từ 3 đến 4 điểm, chương trình dùng phép biến đổi affine; từ 5 điểm trở lên dùng homography.
