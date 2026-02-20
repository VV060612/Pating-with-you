import os
import cv2
import time
import numpy as np
import urllib.request
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

# 1. 环境配置
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
os.environ['PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION'] = 'python'

MODEL_PATH = 'hand_landmarker.task'
if not os.path.exists(MODEL_PATH):
    url = 'https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task'
    urllib.request.urlretrieve(url, MODEL_PATH)

# ==========================================
# 2. 菜单结构与状态
# ==========================================
TREE_MENU = {
    "1. PEN COLORS": {
        "NEON": {"CYAN": (255, 255, 0), "GOLD": (0, 215, 255), "ROSE": (255, 0, 255)},
        "SOLID": {"WHITE": (255, 255, 255), "RED": (0, 0, 255), "LIME": (0, 255, 0)}
    },
    "2. BRUSH SIZE": {
        "THIN": 3, "MID": 10, "BOLD": 25, "ULTRA": 60
    },
    "3. ERASER": {
        "SMALL": -15, "LARGE": -50, "BLOCK": -120
    },
    "4. COMMANDS": {
        "CLEAR CANVAS": "CMD_CLEAR"
    }
}

expanded_nodes = {"1. PEN COLORS", "NEON", "SOLID", "2. BRUSH SIZE", "3. ERASER", "4. COMMANDS"}
menu_expanded = False
scroll_y = 0
max_scroll_y = 0
toast_msg = "V12.0: LOGIC FIXED"
toast_end_time = time.time() + 2
canvas = None
hand_result = None

hand_states = {
    i: {
        "color": (255, 255, 0), "thick": 10, "mode": "pen",
        "prev_pt": None, "smooth_pt": (0,0), "was_p": False,
        "is_busy_with_ui": False
    } for i in range(2)
}
is_painting_active = False

def hand_callback(result, output_image, timestamp_ms):
    global hand_result
    hand_result = result

hand_landmarker = vision.HandLandmarker.create_from_options(vision.HandLandmarkerOptions(
    base_options=python.BaseOptions(model_asset_path=MODEL_PATH),
    running_mode=vision.RunningMode.LIVE_STREAM,
    num_hands=2, min_hand_detection_confidence=0.7, min_tracking_confidence=0.7, result_callback=hand_callback))

# ==========================================
# 3. 增强型 UI 与 准星
# ==========================================
menu_items_pos = []

def render_tree(img, menu, x_base, y_start, level, mouse_x, mouse_y, hand_idx):
    global menu_items_pos
    curr_y = y_start
    st = hand_states[hand_idx]

    for key, value in menu.items():
        rect_y_min, rect_y_max = curr_y, curr_y + 40
        is_folder = isinstance(value, dict)
        is_active = False
        if not is_folder:
            if isinstance(value, tuple) and value == st["color"] and st["mode"] == "pen": is_active = True
            elif isinstance(value, int) and value > 0 and value == st["thick"] and st["mode"] == "pen": is_active = True
            elif isinstance(value, int) and value < 0 and abs(value) == st["thick"] and st["mode"] == "eraser": is_active = True

        if 75 <= rect_y_min <= img.shape[0] - 100:
            rect_x_min, rect_x_max = x_base + level*25, x_base + 320
            is_hover = (rect_x_min <= mouse_x <= rect_x_max) and (rect_y_min <= mouse_y <= rect_y_max)
            bg_col = (100, 100, 100) if is_hover else (60, 45, 10) if is_active else (30, 30, 30) if is_folder else (15, 15, 15)
            cv2.rectangle(img, (rect_x_min, rect_y_min), (rect_x_max, rect_y_max), bg_col, -1)
            cv2.rectangle(img, (rect_x_min, rect_y_min), (rect_x_max, rect_y_max), (255, 255, 255) if is_hover or is_active else (80, 80, 80), 1)
            pfx = "[-] " if key in expanded_nodes else "[+] " if is_folder else "[*] " if is_active else "> "
            cv2.putText(img, pfx + key, (rect_x_min + 10, curr_y + 26), 0, 0.45, (255, 255, 255), 1, cv2.LINE_AA)
            menu_items_pos.append((rect_y_min, rect_y_max, rect_x_min, rect_x_max, key, value))
        curr_y += 45
        if is_folder and key in expanded_nodes:
            curr_y = render_tree(img, value, x_base, curr_y, level + 1, mouse_x, mouse_y, hand_idx)
    return curr_y

def draw_main_ui(img, mouse_x, mouse_y):
    global is_painting_active, menu_expanded, menu_items_pos, toast_msg, toast_end_time, scroll_y, max_scroll_y
    h, w, _ = img.shape
    menu_items_pos = []

    s_col = (0, 255, 0) if not is_painting_active else (0, 0, 255)
    cv2.rectangle(img, (w-150, h-75), (w-20, h-15), (20, 20, 20), -1)
    cv2.rectangle(img, (w-150, h-75), (w-20, h-15), s_col, 2)
    cv2.putText(img, "START" if not is_painting_active else "STOP", (w-130, h-35), 0, 0.6, s_col, 2)

    cv2.rectangle(img, (20, 15), (145, 60), (20, 20, 20), -1)
    cv2.rectangle(img, (20, 15), (145, 60), (255, 255, 255), 1)
    cv2.putText(img, "MENU", (50, 45), 0, 0.6, (255, 255, 255), 1)

    if menu_expanded:
        overlay = img.copy()
        cv2.rectangle(overlay, (20, 65), (340, h-85), (5, 5, 5), -1)
        cv2.addWeighted(overlay, 0.9, img, 0.1, 0, img)
        total_h = render_tree(img, TREE_MENU, 20, 75 - scroll_y, 0, mouse_x, mouse_y, 0)
        max_scroll_y = max(0, (total_h + scroll_y) - (h - 170))
        if max_scroll_y > 0:
            cv2.rectangle(img, (325, 75), (330, h-90), (40, 40, 40), -1)
            slider_y = 75 + int((scroll_y / max_scroll_y) * (h - 200))
            cv2.rectangle(img, (323, slider_y), (332, slider_y + 35), (255, 255, 255), -1)

    if time.time() < toast_end_time:
        cv2.putText(img, f">> {toast_msg}", (w//2-120, h-120), 0, 0.6, (0, 255, 255), 1)

def draw_eagle_cursor(img, x, y, color, is_p, is_ui):
    s = 18 if not is_p else 12
    t = 3 if is_ui else 1
    cv2.circle(img, (x, y), 2, (255, 255, 255), -1)
    for dx, dy in [(-1,-1), (1,-1), (-1,1), (1,1)]:
        cv2.line(img, (x+dx*s, y+dy*s), (x+dx*(s-7), y+dy*s), color, t)
        cv2.line(img, (x+dx*s, y+dy*s), (x+dx*s, y+dy*(s-7)), color, t)

# ==========================================
# 4. 逻辑引擎彻底重构
# ==========================================
def handle_interaction(x, y, hand_idx, is_p, just_p, w, h):
    global is_painting_active, menu_expanded, expanded_nodes, toast_msg, toast_end_time, canvas, scroll_y, max_scroll_y
    st = hand_states[hand_idx]

    is_in_menu_list = menu_expanded and (x <= 345 and 65 <= y <= h-85)
    is_in_start_btn = (w-150 <= x <= w-20 and h-75 <= y <= h-15)
    is_in_toggle_btn = (20 <= x <= 145 and 15 <= y <= 60)

    is_in_ui = is_in_menu_list or is_in_start_btn or is_in_toggle_btn

    if just_p and is_in_ui: st["is_busy_with_ui"] = True
    if not is_p: st["is_busy_with_ui"] = False

    if menu_expanded and just_p and not is_in_ui:
        menu_expanded = False
        st["prev_pt"] = None
        return True

    if just_p:
        if is_in_start_btn:
            is_painting_active = not is_painting_active
            st["prev_pt"] = None
            return True
        if is_in_toggle_btn:
            menu_expanded = not menu_expanded
            st["prev_pt"] = None
            return True

    if menu_expanded and 310 <= x <= 345 and 75 <= y <= h-85:
        scroll_y = int(((y - 75) / (h - 190)) * max_scroll_y)
        scroll_y = np.clip(scroll_y, 0, max_scroll_y)
        return True

    if menu_expanded and is_in_menu_list and just_p:
        for y_min, y_max, x_min, x_max, key, value in menu_items_pos:
            if y_min <= y <= y_max and x_min <= x <= x_max:
                st["prev_pt"] = None
                if isinstance(value, dict):
                    if key in expanded_nodes: expanded_nodes.remove(key)
                    else: expanded_nodes.add(key)
                else:
                    # >>> 核心修复区域：强制重置状态 <<<
                    if value == "CMD_CLEAR":
                        canvas = np.zeros_like(canvas)
                        st["mode"] = "pen"       # 强制切回画笔
                        if st["thick"] > 30:     # 如果之前是超大橡皮擦，恢复默认粗细
                            st["thick"] = 10
                        toast_msg = "CLEARED & PEN RESET"
                    elif isinstance(value, tuple):
                        st["color"], st["mode"] = value, "pen"
                        toast_msg = f"PEN: {key}"
                    elif isinstance(value, int):
                        st["thick"] = abs(value)
                        st["mode"] = "eraser" if value < 0 else "pen"
                        toast_msg = f"{st['mode'].upper()}: {key}"
                    toast_end_time = time.time() + 1.2
                return True

    return is_in_ui

def process_frame(img, result):
    global canvas
    h, w, _ = img.shape
    if canvas is None: canvas = np.zeros_like(img)
    m_x, m_y = -1, -1
    if result and result.hand_landmarks:
        m_x, m_y = int(result.hand_landmarks[0][8].x * w), int(result.hand_landmarks[0][8].y * h)
    draw_main_ui(img, m_x, m_y)

    if not result or not result.hand_landmarks:
        for i in range(2): hand_states[i]["prev_pt"] = None
        return

    for i, landmarks in enumerate(result.hand_landmarks):
        st = hand_states[i]

        thumb_px_x, thumb_px_y = landmarks[4].x * w, landmarks[4].y * h
        index_px_x, index_px_y = landmarks[8].x * w, landmarks[8].y * h
        dist_px = np.sqrt((thumb_px_x - index_px_x)**2 + (thumb_px_y - index_px_y)**2)

        is_p = dist_px < (35.0 if not st["was_p"] else 55.0)
        just_p = is_p and not st["was_p"]
        st["was_p"] = is_p

        raw_x, raw_y = index_px_x, index_px_y
        if st["smooth_pt"] == (0, 0):
            st["smooth_pt"] = (raw_x, raw_y)

        move_dist = np.sqrt((raw_x - st["smooth_pt"][0])**2 + (raw_y - st["smooth_pt"][1])**2)
        alpha = np.clip(move_dist / 40.0, 0.4, 0.9)
        st["smooth_pt"] = (alpha * raw_x + (1-alpha) * st["smooth_pt"][0], alpha * raw_y + (1-alpha) * st["smooth_pt"][1])
        curr_pt = (int(st["smooth_pt"][0]), int(st["smooth_pt"][1]))

        consumed = handle_interaction(curr_pt[0], curr_pt[1], i, is_p, just_p, w, h)

        if not consumed and not st["is_busy_with_ui"] and is_painting_active and is_p:
            if st["prev_pt"] is not None:
                if st["mode"] == "pen":
                    cv2.line(canvas, st["prev_pt"], curr_pt, st["color"], st["thick"], cv2.LINE_AA)
                    cv2.line(canvas, st["prev_pt"], curr_pt, (255,255,255), max(1, st["thick"]//4), cv2.LINE_AA)
                else:
                    cv2.line(canvas, st["prev_pt"], curr_pt, (0, 0, 0), st["thick"], cv2.LINE_AA)
            st["prev_pt"] = curr_pt
        else:
            st["prev_pt"] = None

        is_ui_zone = (curr_pt[1] <= 65 and curr_pt[0] <= 150) or (menu_expanded and curr_pt[0] <= 350) or (w-160 <= curr_pt[0] and h-80 <= curr_pt[1])
        draw_eagle_cursor(img, curr_pt[0], curr_pt[1], st["color"], is_p, is_ui_zone)

# ==========================================
# 5. 运行
# ==========================================
cap = cv2.VideoCapture(0)
while cap.isOpened():
    success, frame = cap.read()
    if not success: break
    frame = cv2.flip(frame, 1)
    frame = cv2.addWeighted(frame, 0.6, np.zeros(frame.shape, frame.dtype), 0, 0)
    img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=img_rgb)
    hand_landmarker.detect_async(mp_image, int(time.time() * 1000))
    process_frame(frame, hand_result)
    mask = cv2.cvtColor(canvas, cv2.COLOR_BGR2GRAY)
    _, mask = cv2.threshold(mask, 1, 255, cv2.THRESH_BINARY)
    if np.any(mask): frame[mask > 0] = cv2.addWeighted(frame, 0.2, canvas, 0.8, 0)[mask > 0]
    cv2.imshow('AR V12.0 Final Edit', frame)
    if cv2.waitKey(1) & 0xFF == ord('q'): break
cap.release()
cv2.destroyAllWindows()