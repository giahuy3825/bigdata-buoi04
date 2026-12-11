#!/usr/bin/env python3
"""Generate all matplotlib charts required by Buoi 04 (BT14, BT16, BT17, BT18, BT19, BT22)."""
import glob
import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

DATA_DIR = "/results/pig_outputs"
SHOT_DIR = "/results/screenshots"
os.makedirs(SHOT_DIR, exist_ok=True)


def load_pig_csv(folder, cols):
    files = sorted(glob.glob(os.path.join(DATA_DIR, folder, "part-*")))
    dfs = [pd.read_csv(f, header=None, names=cols) for f in files if os.path.getsize(f) > 0]
    return pd.concat(dfs, ignore_index=True) if dfs else pd.DataFrame(columns=cols)


# BT14: Stacked bar chart of delay levels by carrier
df14 = load_pig_csv(
    "bt14_delay_level_carrier",
    ["Carrier", "Total", "DungGio", "TreNhe", "TreNang", "PctDungGio", "PctTreNhe", "PctTreNang"],
).sort_values("Total", ascending=False).head(12)
fig, ax = plt.subplots(figsize=(11, 5.2))
x = df14["Carrier"]
ax.bar(x, df14["PctDungGio"], label="Dung gio (<= 0p)", color="#22c55e")
ax.bar(x, df14["PctTreNhe"], bottom=df14["PctDungGio"], label="Tre nhe (1-15p)", color="#f59e0b")
ax.bar(x, df14["PctTreNang"], bottom=df14["PctDungGio"] + df14["PctTreNhe"], label="Tre nang (> 15p)", color="#ef4444")
ax.set_title("BT14: Phan bo muc do tre chuyen bay theo hang (1987-1996)")
ax.set_xlabel("Ma hang hang khong (UniqueCarrier)")
ax.set_ylabel("Ty le (%)")
ax.set_ylim(0, 105)
ax.legend()
ax.grid(axis="y", linestyle="--", alpha=0.4)
plt.tight_layout()
plt.savefig(os.path.join(SHOT_DIR, "bt14_2.png"), dpi=140)
plt.close()

# BT16: Line chart of total positive ArrDelay (hours) by year
df16 = load_pig_csv("bt16_arr_delay_year", ["Year", "TotalArrDelayMin", "NLateFlights"]).sort_values("Year")
df16["Hours"] = df16["TotalArrDelayMin"].astype(float) / 60.0
fig, ax = plt.subplots(figsize=(10, 4.8))
ax.plot(df16["Year"].astype(str), df16["Hours"], marker="o", linewidth=2.2, color="#2563eb")
ax.set_title("BT16: Tong thoi gian tre den (ArrDelay > 0) theo nam 1987-1996")
ax.set_xlabel("Nam")
ax.set_ylabel("Tong thoi gian tre (gio)")
ax.grid(True, linestyle="--", alpha=0.4)
plt.tight_layout()
plt.savefig(os.path.join(SHOT_DIR, "bt16_2.png"), dpi=140)
plt.close()

# BT17: Bar chart of cancellation rate (%) by month
df17 = load_pig_csv("bt17_cancel_rate_month", ["Month", "TotalFlights", "CancelledFlights", "CancelPct"]).sort_values("Month")
fig, ax = plt.subplots(figsize=(10, 4.8))
bars = ax.bar(df17["Month"].astype(str), df17["CancelPct"], color="#dc2626", alpha=0.85)
ax.set_title("BT17: Ty le chuyen bay bi huy theo thang (1987-1996)")
ax.set_xlabel("Thang")
ax.set_ylabel("Ty le huy chuyen (%)")
for b in bars:
    h = b.get_height()
    ax.text(b.get_x() + b.get_width() / 2, h + 0.03, f"{h:.2f}%", ha="center", va="bottom", fontsize=8.5)
ax.grid(axis="y", linestyle="--", alpha=0.4)
plt.tight_layout()
plt.savefig(os.path.join(SHOT_DIR, "bt17_2.png"), dpi=140)
plt.close()

# BT18: Horizontal bar chart of Top 10 busiest destination airports
df18 = load_pig_csv("bt18_top10_dest", ["Dest", "NFlights"]).sort_values("NFlights", ascending=True)
fig, ax = plt.subplots(figsize=(10, 5.0))
ax.barh(df18["Dest"], df18["NFlights"], color="#0ea5e9")
ax.set_title("BT18: Top 10 san bay den (Dest) dong nhat giai doan 1987-1996")
ax.set_xlabel("So chuyen ha canh")
ax.set_ylabel("Ma san bay (Dest)")
ax.grid(axis="x", linestyle="--", alpha=0.4)
plt.tight_layout()
plt.savefig(os.path.join(SHOT_DIR, "bt18_2.png"), dpi=140)
plt.close()

# BT19: Line chart of average DepDelay by scheduled departure hour (0-23)
df19 = load_pig_csv("bt19_dep_delay_hour", ["Hour", "AvgDepDelay", "NFlights"]).sort_values("Hour")
fig, ax = plt.subplots(figsize=(10.5, 4.8))
ax.plot(df19["Hour"], df19["AvgDepDelay"], marker="o", linewidth=2, color="#7c3aed")
ax.set_xticks(range(0, 24))
ax.set_title("BT19: Do tre khoi hanh (DepDelay) trung binh theo gio du kien (0-23h)")
ax.set_xlabel("Gio khoi hanh du kien (0-23)")
ax.set_ylabel("DepDelay trung binh (phut)")
ax.grid(True, linestyle="--", alpha=0.4)
plt.tight_layout()
plt.savefig(os.path.join(SHOT_DIR, "bt19_2.png"), dpi=140)
plt.close()

# BT22: Line chart of ArrDelay > 15 min rate (%) by year
df22 = load_pig_csv("bt22_late15_trend_year", ["Year", "ValidFlights", "Late15Flights", "Late15Pct"]).sort_values("Year")
fig, ax = plt.subplots(figsize=(10, 4.8))
ax.plot(df22["Year"].astype(str), df22["Late15Pct"], marker="s", linewidth=2.2, color="#ea580c")
for x_val, y_val in zip(df22["Year"].astype(str), df22["Late15Pct"]):
    ax.text(x_val, y_val + 0.3, f"{y_val:.2f}%", ha="center", fontsize=8.5)
ax.set_title("BT22: Xu huong ty le chuyen bay tre tren 15 phut theo nam (1987-1996)")
ax.set_xlabel("Nam")
ax.set_ylabel("Ty le tre > 15 phut (%)")
ax.grid(True, linestyle="--", alpha=0.4)
plt.tight_layout()
plt.savefig(os.path.join(SHOT_DIR, "bt22_2.png"), dpi=140)
plt.close()

print("All 6 matplotlib charts saved successfully!")
