import os
import cv2
import tkinter as tk
from PIL import Image, ImageTk
from datetime import datetime
from ultralytics import YOLO
import gui_bridge   # cầu nối sang giao diện C# (gui_bridge.py để cùng thư mục)
import camera_calib   # hiệu chuẩn camera → toạ độ robot bằng chính robot (camera_calib.py để cùng thư mục)

# ==========================================
# CẤU HÌNH
# ==========================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SAVE_DIR = os.path.join(BASE_DIR, "dataXLA")
MODEL_PATH = os.path.join(BASE_DIR, "yeulanba.pt")

CAM_INDEX = 0   # webcam USB; đổi thành 1 nếu không mở được

# Hiệu chuẩn thật: đọc camera_calib.json (tạo bằng nút "TÍNH & LƯU" ở cuối cửa sổ này)
# Chưa có file → coi là CHƯA HIỆU CHUẨN: C# nhận toạ độ 9999 và từ chối gắp theo camera.
UNCALIBRATED_XY = 9999.0
_H0, _info0 = camera_calib.load()
if _H0 is not None:
    gui_bridge.set_homography(_H0)
    print("Đã nạp %s: %d điểm, sai số RMS %.2f cm, lớn nhất %.2f cm (lưu lúc %s)" % (
        os.path.basename(camera_calib.CALIB_FILE), len(_info0.get("points", [])),
        _info0.get("rms_cm", 0.0), _info0.get("max_cm", 0.0), _info0.get("saved", "?")))
else:
    print("CẢNH BÁO: chưa có camera_calib.json -> CHƯA HIỆU CHUẨN, robot sẽ không gắp theo camera. Hiệu chuẩn ở cuối cửa sổ.")

# Băng tải SONG SONG trục Y, đường giữa cách trục Y 21 cm (x = 21), rộng 6 cm → chiếm x = 18…24 cm.
# Chỉ gắp vật có x nằm trong dải này, nới thêm BELT_MARGIN_CM mỗi bên (vật nhận nhầm ngoài băng tải bị bỏ qua).
BELT_CENTER_X_CM = 21.0
BELT_WIDTH_CM = 6.0
BELT_MARGIN_CM = 2.0
BELT_X_MIN = BELT_CENTER_X_CM - BELT_WIDTH_CM / 2.0 - BELT_MARGIN_CM   # 16
BELT_X_MAX = BELT_CENTER_X_CM + BELT_WIDTH_CM / 2.0 + BELT_MARGIN_CM   # 26

# [OLD] PICK_ORDER = "TOP"
# [NEW] "PLUS_Y" = luôn chọn vật có toạ độ y robot LỚN NHẤT (phía hộp thả, góc đế 140–180° > 65.7°),
#       đúng bất kể webcam xoay hướng nào → gắp trước để khi quay đi thả không quét qua các vật còn lại.
PICK_ORDER = "PLUS_Y"


def class_to_label(name):
    """Đổi tên lớp của model YOLO sang nhãn mà giao diện C# hiểu: 'YELLOW' / 'WHITE' / 'GREEN'.
    Khớp theo chuỗi con (không phân biệt hoa/thường). Tên lớp khác → None (bị bỏ qua)."""
    n = name.strip().lower()
    if any(k in n for k in ("yellow", "vang", "vàng")):
        return "YELLOW"
    if any(k in n for k in ("white", "trang", "trắng")):
        return "WHITE"
    if any(k in n for k in ("green", "xanh")):
        return "GREEN"
    return None


# === CHỌN VẬT GẮP + VẼ LỚP PHỦ =====================================================================
calib_pts = []          # các cặp hiệu chuẩn đang thu thập: (px, py, X_cm, Y_cm)
last_best_px = None     # tâm (pixel) của vật tin cậy nhất ở khung hình vừa rồi → nút "Lấy tâm vật"


def choose_pick_target(objs):
    """objs = [(conf, label, cx_px, cy_px), ...] là MỌI vật thấy được (đã lọc YELLOW/WHITE/GREEN).
    Trong các vật nằm TRONG dải băng tải, chọn vật theo PICK_ORDER ('PLUS_Y' = y robot lớn nhất).
    Trả về (info, top):  info = dict gửi cho C# qua /pick_target;  top = (cy, conf, label, cx, cy, wx, wy) hoặc None."""
    if not objs:
        return {"found": False, "reason": "NO_OBJECT", "shape": "---", "x": 0.0, "y": 0.0, "n": 0}, None
    if not gui_bridge.is_calibrated():
        return {"found": False, "reason": "UNCALIBRATED", "shape": "---", "x": 0.0, "y": 0.0, "n": len(objs)}, None
    cands = []
    for conf, label, cx, cy in objs:
        wx, wy = gui_bridge.to_world(cx, cy)
        if BELT_X_MIN <= wx <= BELT_X_MAX:
            cands.append((cy, conf, label, cx, cy, wx, wy))
    if not cands:
        return {"found": False, "reason": "OUT_OF_BELT", "shape": "---", "x": 0.0, "y": 0.0, "n": len(objs)}, None
    cands.sort(key=(lambda c: c[0]) if PICK_ORDER == "TOP" else (lambda c: -c[6]))
    top = cands[0]
    return {"found": True, "reason": "OK", "shape": top[2], "x": round(top[5], 1), "y": round(top[6], 1),
            "n": len(cands)}, top


def draw_overlay(frame, objs, top):
    """Vẽ lên khung hình: toạ độ robot (cm) cạnh mỗi vật, vòng 'GAP' quanh vật được chọn, dấu + của các điểm hiệu chuẩn."""
    font = cv2.FONT_HERSHEY_SIMPLEX
    calibrated = gui_bridge.is_calibrated()
    if not calibrated:
        cv2.putText(frame, "CHUA HIEU CHUAN CAMERA", (10, 22), font, 0.6, (0, 0, 255), 2, cv2.LINE_AA)
    for conf, label, cx, cy in objs:
        c = (int(cx), int(cy))
        cv2.circle(frame, c, 3, (0, 255, 255), -1)
        if calibrated:
            wx, wy = gui_bridge.to_world(cx, cy)
            cv2.putText(frame, "%.1f,%.1f" % (wx, wy), (c[0] - 32, c[1] + 24), font, 0.45, (0, 255, 255), 1, cv2.LINE_AA)
    if top is not None:
        cv2.circle(frame, (int(top[3]), int(top[4])), 18, (255, 0, 255), 2)
        cv2.putText(frame, "GAP", (int(top[3]) - 14, int(top[4]) - 24), font, 0.55, (255, 0, 255), 2, cv2.LINE_AA)
    for i, (px, py, X, Y) in enumerate(calib_pts):
        cv2.drawMarker(frame, (int(px), int(py)), (0, 0, 255), cv2.MARKER_CROSS, 16, 2)
        cv2.putText(frame, "#%d" % (i + 1), (int(px) + 8, int(py) - 8), font, 0.5, (0, 0, 255), 1, cv2.LINE_AA)


# ==========================================
# TẠO THƯ MỤC NẾU CHƯA CÓ
# ==========================================
os.makedirs(SAVE_DIR, exist_ok=True)

# ==========================================
# TẢI MÔ HÌNH YOLO
# ==========================================
print("Đang tải mô hình YOLO...")
try:
    model = YOLO(MODEL_PATH)
    print("Tải mô hình thành công!")
    print("Các lớp của model:", model.names)
    if not any(class_to_label(n) for n in model.names.values()):
        print("CẢNH BÁO: không lớp nào khớp vàng/trắng/xanh lá -> kiểm tra tên lớp trong class_to_label()")
except Exception as e:
    print(f"Lỗi khi tải mô hình: {e}")
    exit()

# ==========================================
# MỞ CAMERA USB
# ==========================================
cap = cv2.VideoCapture(CAM_INDEX, cv2.CAP_DSHOW)

if not cap.isOpened():
    print("Khong mo duoc webcam USB!")
    print("Hay thu CAM_INDEX = 0 hoac 1.")
    exit()

cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

# ==========================================
# TẠO CỬA SỔ TKINTER
# ==========================================
root = tk.Tk()
root.title("USB Webcam - Nhận diện vật thể YOLO")
root.geometry("760x690")
root.resizable(False, False)


def thoat():
    cap.release()
    cv2.destroyAllWindows()
    root.destroy()


root.bind("q", lambda event: thoat())
root.bind("Q", lambda event: thoat())

# ==========================================
# KHUNG HIỂN THỊ CAMERA
# ==========================================
camera_label = tk.Label(root, bg="black", bd=0, padx=0, pady=0, highlightthickness=0)
camera_label.pack(pady=10)

status_label = tk.Label(root, text="Camera đang hoạt động", font=("Arial", 12))
status_label.pack(pady=5)

# === HIỆU CHUẨN BẰNG ROBOT Ở ĐÚNG CAO ĐỘ GẮP Z = 9.5 cm ============================================
# Cách làm (5 điểm, ~2 phút):
#   1) Trên giao diện C#: ô "X Y Z" nhập  X, Y, 9.5  rồi bấm "Đi tới" → đầu kẹp dừng tại (X, Y, 9.5).
#   2) Ở đây: gõ cùng X, Y (cm) vào 2 ô bên dưới, rồi CLICK CHUỘT đúng vào giữa 2 đầu ngàm kẹp trên ảnh
#      (hoặc đặt vật ngay dưới đầu kẹp và bấm "Lấy tâm vật").
#   3) Lặp lại ở 5 điểm rải đều vùng camera nhìn thấy trên băng tải ở Z = 9.5:
#      gợi ý: (19.5, -2)  (19.5, 5)  (21.5, -2)  (21.5, 5)  (23, 2)  → bấm "TÍNH & LƯU".
calib_frame = tk.Frame(root)
calib_frame.pack(pady=2)
tk.Label(calib_frame, text="Robot đang ở (Z=9.5)  X =").pack(side="left")
ent_x = tk.Entry(calib_frame, width=6)
ent_x.pack(side="left")
ent_x.insert(0, "21")
tk.Label(calib_frame, text="  Y =").pack(side="left")
ent_y = tk.Entry(calib_frame, width=6)
ent_y.pack(side="left")
ent_y.insert(0, "0")
tk.Label(calib_frame, text=" cm  → click vào đầu kẹp trên ảnh").pack(side="left")
calib_frame2 = tk.Frame(root)
calib_frame2.pack(pady=2)
calib_info = tk.Label(root, text="Hiệu chuẩn: chưa có điểm nào.", font=("Arial", 10), fg="blue", wraplength=720)
calib_info.pack(pady=2)


def _calib_msg(text, color="blue"):
    calib_info.config(text=text, fg=color)


def calib_add(px, py):
    """Thêm một cặp (pixel ↔ X,Y cm) đọc từ 2 ô nhập."""
    try:
        X = float(ent_x.get().replace(",", "."))
        Y = float(ent_y.get().replace(",", "."))
    except ValueError:
        _calib_msg("Nhập X, Y (cm) hợp lệ trước khi chọn điểm.", "red")
        return
    calib_pts.append((float(px), float(py), X, Y))
    _calib_msg("Đã thêm #%d: pixel (%.0f, %.0f) ↔ robot (%.1f, %.1f) cm. Hiện có %d điểm (cần ≥ 3, nên 5–6)."
               % (len(calib_pts), px, py, X, Y, len(calib_pts)))


def calib_click(event):
    calib_add(event.x, event.y)


def calib_from_box():
    if last_best_px is None:
        _calib_msg("Chưa thấy vật nào trong khung hình để lấy tâm.", "red")
        return
    calib_add(last_best_px[0], last_best_px[1])


def calib_undo():
    if calib_pts:
        calib_pts.pop()
    _calib_msg("Đã xoá điểm cuối. Còn %d điểm." % len(calib_pts))


def calib_clear():
    del calib_pts[:]
    _calib_msg("Đã xoá hết điểm hiệu chuẩn (file đã lưu vẫn giữ nguyên cho tới khi bấm TÍNH & LƯU).")


def calib_save():
    try:
        H, rms, mx, errs = camera_calib.fit([p[:2] for p in calib_pts], [p[2:] for p in calib_pts])
    except ValueError as e:
        _calib_msg(str(e), "red")
        return
    camera_calib.save(H, calib_pts, rms, mx)
    gui_bridge.set_homography(H)
    worst = max(range(len(errs)), key=lambda i: errs[i])
    ok = mx <= 1.0
    msg = "ĐÃ LƯU %s — %d điểm, sai số RMS %.2f cm, lớn nhất %.2f cm (điểm #%d). %s" % (
        os.path.basename(camera_calib.CALIB_FILE), len(calib_pts), rms, mx, worst + 1,
        "Đạt." if ok else "Sai số còn lớn: xoá/chọn lại điểm xấu (nút 'Xoá điểm cuối') rồi tính lại.")
    top_ok, dx, dy = camera_calib.top_faces_plus_y(H)
    if PICK_ORDER == "TOP" and not top_ok:
        msg += (" CẢNH BÁO: phía TRÊN ảnh KHÔNG phải +y (hướng lên ảnh ≈ x%+.1f, y%+.1f cm) → đổi PICK_ORDER = \"PLUS_Y\".") % (dx, dy)
    _calib_msg(msg, "green" if (ok and (top_ok or PICK_ORDER != "TOP")) else "orange")


camera_label.bind("<Button-1>", calib_click)
tk.Button(calib_frame2, text="Lấy tâm vật", command=calib_from_box).pack(side="left", padx=3)
tk.Button(calib_frame2, text="Xoá điểm cuối", command=calib_undo).pack(side="left", padx=3)
tk.Button(calib_frame2, text="Xoá hết", command=calib_clear).pack(side="left", padx=3)
tk.Button(calib_frame2, text="TÍNH & LƯU", command=calib_save, bg="#2e7d32", fg="white").pack(side="left", padx=8)


# ==========================================
# VÒNG LẶP CẬP NHẬT LUỒNG VIDEO
# ==========================================
def update_frame():
    global last_best_px
    ret, frame = cap.read()
    if ret:
        results = model(frame, conf=0.4, verbose=False)

        detected_objects = []
        for r in results:
            for box in r.boxes:
                cls_id = int(box.cls[0])
                class_name = model.names[cls_id]
                confidence = float(box.conf[0])
                detected_objects.append(f"{class_name}: {confidence:.2f}")

        best = None
        objs = []
        for r in results:
            for box in r.boxes:
                label = class_to_label(model.names[int(box.cls[0])])
                if label is None:
                    continue
                conf = float(box.conf[0])
                cx, cy = [float(v) for v in box.xywh[0][:2]]
                objs.append((conf, label, cx, cy))
                if best is None or conf > best[0]:
                    best = (conf, label, cx, cy)

        annotated_frame = results[0].plot()

        pick_info, pick_top = choose_pick_target(objs)
        last_best_px = (best[2], best[3]) if best is not None else None
        draw_overlay(annotated_frame, objs, pick_top)

        if best is not None:
            if gui_bridge.is_calibrated():
                wx, wy = gui_bridge.to_world(best[2], best[3])
            else:
                wx = wy = UNCALIBRATED_XY
            gui_bridge.publish(best[1], wx, wy, annotated_frame, target=pick_info)
        else:
            gui_bridge.publish(None, frame=annotated_frame, target=pick_info)

        if detected_objects:
            status_label.config(text="Phát hiện: " + " | ".join(detected_objects), fg="green")
        else:
            status_label.config(text="Không phát hiện vật thể nào", fg="black")

        cv2_image = cv2.cvtColor(annotated_frame, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(cv2_image)
        imgtk = ImageTk.PhotoImage(image=img)

        camera_label.imgtk = imgtk
        camera_label.configure(image=imgtk)

    camera_label.after(10, update_frame)


gui_bridge.start()
update_frame()
root.protocol("WM_DELETE_WINDOW", thoat)
root.mainloop()