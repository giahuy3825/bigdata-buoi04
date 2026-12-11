#!/usr/bin/env python3
"""Render real terminal logs from Buoi 04 into Ubuntu terminal PNG screenshots."""
import os
import textwrap
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG_DIR = os.path.join(ROOT, "results_cluster", "logs")
SHOT_DIR = os.path.join(ROOT, "results_cluster", "screenshots")
os.makedirs(SHOT_DIR, exist_ok=True)


def load_font(size=15):
    for path in [
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
    ]:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def render_terminal(title, log_file, out_png, max_lines=52):
    src = os.path.join(LOG_DIR, log_file)
    if not os.path.exists(src):
        print(f"Skip missing: {src}")
        return
    with open(src, "r", encoding="utf-8", errors="replace") as f:
        raw_lines = [line.rstrip("\r\n") for line in f]
    wrapped = []
    for line in raw_lines:
        if not line:
            wrapped.append("")
        else:
            wrapped.extend(textwrap.wrap(line, width=106, replace_whitespace=False, drop_whitespace=False) or [""])
    if len(wrapped) > max_lines:
        wrapped = wrapped[: max_lines - 1] + [f"... (xem day du trong {log_file})"]

    font = load_font(15)
    tfont = load_font(14)
    line_h, pad_x, pad_y, header_h, width = 21, 18, 14, 36, 1040
    height = max(300, header_h + pad_y * 2 + line_h * max(len(wrapped), 8))

    img = Image.new("RGB", (width, height), (30, 30, 36))
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, width, header_h], fill=(45, 45, 54))
    draw.ellipse([14, 11, 26, 23], fill=(235, 87, 87))
    draw.ellipse([34, 11, 46, 23], fill=(242, 201, 76))
    draw.ellipse([54, 11, 66, 23], fill=(39, 174, 96))
    draw.text((82, 10), f"hadoopuser@hadoop-master: ~ — {title}", fill=(225, 225, 232), font=tfont)

    y = header_h + pad_y
    for line in wrapped:
        color = (226, 232, 240)
        if line.startswith("$ "):
            color = (110, 231, 183)
        elif line.startswith("### "):
            color = (250, 204, 21)
        draw.text((pad_x, y), line, fill=color, font=font)
        y += line_h

    out_path = os.path.join(SHOT_DIR, out_png)
    img.save(out_path)
    print(f"Rendered {out_path}")


TITLES = {
    "bt01": "BT01 - Xem luoc do DESCRIBE va 10 ban ghi dau (1987.csv, local)",
    "bt02": "BT02 - So chuyen bay theo nam (1987-1996)",
    "bt03": "BT03 - So chuyen bi huy theo thang",
    "bt04": "BT04 - Top 10 hang co nhieu chuyen bay nhat",
    "bt05": "BT05 - Top 10 tuyen bay (Origin, Dest) nhieu chuyen nhat",
    "bt06": "BT06 - Do tre ArrDelay trung binh theo DayOfWeek",
    "bt07": "BT07 - Top 5 hang co tong quang duong bay lon nhat",
    "bt08": "BT08 - So chuyen chuyen huong (Diverted) theo nam",
    "bt09": "BT09 - Top 5 chuyen bay co ArrDelay lon nhat",
    "bt10": "BT10 - Thu muc STORE tren HDFS va ke hoach EXPLAIN",
    "bt11": "BT11 - Ty le huy chuyen theo hang (>= 10,000 chuyen)",
    "bt12": "BT12 - Kiem tra du lieu CancellationCode theo nam",
    "bt13": "BT13 - JOIN Top 5 hang ArrDelay TB thap nhat voi carriers.csv",
    "bt14": "BT14 - Phan loai muc do tre theo hang (DungGio/TreNhe/TreNang)",
    "bt15": "BT15 - Danh gia hieu nang Pig (local vs MR vs default_parallel=4)",
    "bt16": "BT16 - Tong thoi gian tre ArrDelay > 0 theo nam",
    "bt17": "BT17 - Ty le huy chuyen theo thang (1-12)",
    "bt18": "BT18 - Top 10 san bay den (Dest) dong nhat",
    "bt19": "BT19 - Do tre DepDelay trung binh theo gio (0-23h)",
    "bt21": "BT21 - San bay xuat phat tre nhat cua moi hang",
    "bt22": "BT22 - Xu huong ty le tre > 15 phut theo nam",
    "bt23": "BT23 - Danh gia chat luong du lieu (NA/null vs thay bang 0)",
    "bt24": "BT24 - Top 10 ngay nhieu chuyen nhat & it chuyen nhat",
    "bt25": "BT25 - Viet lai Bai 3 bang PySpark DataFrame & so sanh voi Pig",
}

if __name__ == "__main__":
    for k, title in TITLES.items():
        render_terminal(title, f"{k}.log", f"{k}_1.png")
