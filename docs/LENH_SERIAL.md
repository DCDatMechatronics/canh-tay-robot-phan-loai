# Lệnh Serial

115200 baud, mỗi lệnh một dòng, kết thúc bằng ký tự xuống dòng. Tọa độ tính bằng cm.

| Lệnh | Tác dụng | Ví dụ |
| --- | --- | --- |
| `x y z` hoặc `ik x y z` | Về HOME, chờ 1 giây rồi đưa đầu kẹp tới điểm | `ik 21 0 9.5` |
| `ID,góc` | Quay servo một kênh | `4,30` |
| `ID,góc,%` | Như trên, kèm tốc độ 1–100% | `4,30,80` |
| `pickxy x y góc` | Gắp theo tọa độ, thả ở góc đế đã cho | `pickxy 21 -2 155` |
| `pick góc` | Gắp bằng góc cố định | `pick 155` |
| `pos` | In góc, tốc độ và vị trí đầu kẹp ước lượng | |
| `home` | Về HOME | |
| `stop` | Dừng cánh tay, băng tải vẫn chạy | |
| `b_tien`, `b_lui`, `b_dung` | Băng tải chạy thuận, chạy ngược, dừng | |
| `allstop` | Dừng cả cánh tay và băng tải | |
| `help` | In danh sách lệnh | |

Phản hồi giao diện cần theo dõi:

- `DONE`: xong một chu trình gắp thả.
- `ERR,...`: lệnh gắp bị từ chối hoặc bị hủy, kèm lý do.
- `!! ...`: cảnh báo hoặc lệnh sai cú pháp.

Khi đang gắp, các lệnh chuyển động khác bị từ chối. Gửi `stop`, `allstop` hoặc `home` để hủy. Lệnh `pickxy` cũng dừng băng tải trước khi gắp, nên sau đó phải bấm **Chạy** lại.
