# Động học và chu trình gắp

Các công thức dưới đây theo đúng hằng số trong `robot_ik_v2_bangtai.ino`. Đơn vị cm và độ.

## Thông số

| Ký hiệu | Giá trị | Ý nghĩa |
| --- | --- | --- |
| D₁ | 9,7 | Độ cao khớp vai |
| L₂ | 11,8 | Vai tới khuỷu |
| L₃ | 22,7 | Khuỷu tới điểm cổ tay dùng trong động học |
| L₄ | 8,8 | Từ điểm đó tới đầu kẹp |

Đổi từ góc servo q (ID 0, 1, 3, 4) sang góc khớp:

- θ₁ = q₀ − 65,7
- θ₂ = q₁ − 74,0
- θ₃ = −65,2 − 0,511 · q₃
- Hướng kẹp φ = θ₂ + θ₃ − (q₄ − 43,0); φ = −90° là chĩa thẳng xuống

Các hằng số bù này lấy từ hiệu chuẩn bằng 3 điểm đo trên robot thật. Hệ số 0,511 là tỉ lệ giữa góc khuỷu quay thật và góc ra lệnh.

## Động học thuận

```
R = L2·cos(θ2) + L3·cos(θ2+θ3) + L4·cos(φ)
S = L2·sin(θ2) + L3·sin(θ2+θ3) + L4·sin(φ)
x = R·cos(θ1)     y = R·sin(θ1)     z = D1 + S
```

## Động học nghịch

Kẹp luôn cần chĩa thẳng xuống, nên bài toán đưa về điểm cổ tay nằm trên đầu kẹp 8,8 cm.

1. Lấy r = √(x² + y²) và s = z + 8,8 − D₁.
2. D = (r² + s² − L₂² − L₃²) / (2·L₂·L₃). Nếu |D| > 1 thì điểm nằm ngoài tầm với.
3. θ₃ = atan2(−√(1 − D²), D), nhánh khuỷu lên.
4. θ₂ = atan2(s, r) − atan2(L₃·sin θ₃, L₂ + L₃·cos θ₃).
5. θ₁ = atan2(y, x), rồi đổi các góc về góc servo.
6. Góc cổ tay q₄ = 43 + θ₂ + θ₃ + 90 để kẹp thẳng đứng.

Nếu nghiệm vượt giới hạn servo, firmware tìm tư thế hợp lệ gần nhất và in độ lệch.

## Gắp theo tọa độ camera: `pickxy x y góc_thả`

Trước khi chạy, firmware tính cả hai điểm cao và thấp. Nếu đầu kẹp lệch hơn 1 cm hoặc nghiêng quá 5°, lệnh bị từ chối.

| Bước | Việc |
| :---: | --- |
| 0 | Mở kẹp 120° |
| 1 | Tới phía trên vật, Z = 16,5 cm |
| 2 | Hạ xuống Z = 9,5 cm |
| 3 | Đóng kẹp 40°, nghỉ 0,5 giây |
| 4 | Nhấc thẳng lên Z = 16,5 cm |
| 5 | Vai về 160°, giữ khuỷu không quá 35° để không chạm bàn |
| 6 | Quay đế tới góc thả theo màu |
| 7 | Mở kẹp 105° |
| Cuối | Về HOME, in `DONE` |

## Gắp bằng góc cố định: `pick góc_thả`

| Nhóm | Góc |
| :---: | --- |
| 0 | Đế 105° |
| 1 | Kẹp 120°, vai 150°, khuỷu 70°, cổ tay 85° cùng lúc |
| 2 | Kẹp 45°, giữ vật |
| 3 | Vai 170° |
| 4 | Đế tới góc thả |
| 5 | Kẹp 105°, thả vật |
| Cuối | Về HOME, in `DONE` |

## Góc đế khi thả

| Màu | Góc |
| --- | :---: |
| Trắng | 140° |
| Vàng | 155° |
| Xanh lá | 180° |

Sửa ba góc này trong `gui/GUI_DAT_KTLT/ClassifierManager.cs`.
