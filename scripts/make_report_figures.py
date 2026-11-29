"""Figures + before/after video for the report  ->  data/output/"""
import os, sys, json
from glob import glob
import cv2
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from p1_2_enhanced import enhance
from evaluate_motion import metrics

OUT = os.path.join(ROOT, "data", "output")
load = lambda k: np.load(glob(os.path.join(ROOT, "data", "processed", f"*_{k}.npy"))[0]).astype(float)
raw, prov, enh = load("raw"), load("target"), load("enhanced")
BLUE, ORANGE, GRAY, INK = "#2a78d6", "#eb6834", "#898781", "#333333"
plt.rcParams.update({"font.family": ["Apple SD Gothic Neo", "Arial"], "font.size": 13, "axes.unicode_minus": False,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#bbbbbb",
                     "xtick.color": INK, "ytick.color": INK, "text.color": INK, "axes.labelcolor": INK})

LEFT = [(11, 13), (13, 15), (23, 25), (25, 27), (27, 29), (29, 31)]
RIGHT = [(12, 14), (14, 16), (24, 26), (26, 28), (28, 30), (30, 32)]
MID = [(11, 12), (23, 24), (11, 23), (12, 24)]


def frames(idx):
    cap, out, n = cv2.VideoCapture(glob(os.path.join(ROOT, "data", "raw_videos", "*.mp4"))[0]), {}, 0
    while n <= max(idx):
        ok, f = cap.read()
        if n in idx:
            out[n] = cv2.cvtColor(f[480:1640, 100:1060], cv2.COLOR_BGR2RGB)
        n += 1
    return out


def skel(ax, p, ground=True):
    for bones, c in ((MID, GRAY), (LEFT, BLUE), (RIGHT, ORANGE)):
        for a, b in bones:
            ax.plot(p[[a, b], 0], p[[a, b], 1], color=c, lw=3, solid_capstyle="round")
    ax.scatter(*p[0, :2], s=90, color=GRAY)
    if ground:
        ax.axhline(0, color="#bbbbbb", lw=1)
    ax.set(xlim=(-.85, .85), ylim=(-.12, 1.75), aspect="equal")
    ax.axis("off")


def fig_acquisition():
    idx = [166, 415, 747]
    vid = frames(idx)
    fig, ax = plt.subplots(2, 3, figsize=(7, 6.6))
    for k, t in enumerate(idx):
        ax[0, k].imshow(vid[t]); ax[0, k].axis("off"); ax[0, k].set_title(f"frame {t}", fontsize=13)
        p = raw[t].copy(); p[:, 1] -= raw[t, [29, 30, 31, 32], 1].min()
        skel(ax[1, k], p, False)
    fig.tight_layout(pad=.3); fig.savefig(f"{OUT}/fig1_acquisition.png", dpi=170); plt.close(fig)


def fig_flip():
    idx = [241, 243, 245, 246]
    vid = frames(idx)
    fig, ax = plt.subplots(2, 4, figsize=(8, 5))
    for k, t in enumerate(idx):
        ax[0, k].imshow(vid[t]); ax[0, k].axis("off"); ax[0, k].set_title(f"frame {t}", fontsize=13)
        p = raw[t].copy(); p[:, 1] -= raw[t, [29, 30, 31, 32], 1].min()
        skel(ax[1, k], p, False)
    fig.tight_layout(pad=.3); fig.savefig(f"{OUT}/fig2_flip.png", dpi=170); plt.close(fig)


def line(ax, t, y, c, name, dy=0):
    ax.plot(t, y, color=c, lw=2, label=name)


def fig_curves():
    s, e = 225, 265
    t = np.arange(s, e)
    for name, title, series in (
        ("fig3_wrist", "왼쪽 손목 x 좌표 (m)", [(prov[s:e, 15, 0], ORANGE, "제공 방법"), (enh[s:e, 15, 0], BLUE, "추가 방법")]),
        ("fig4_pelvis", "골반 높이 (m)", [(prov[s:e, 23:25, 1].mean(1), ORANGE, "제공 방법"), (enh[s:e, 23:25, 1].mean(1), BLUE, "추가 방법")]),
    ):
        fig, ax = plt.subplots(figsize=(6, 3))
        for y, c, n in series:
            ax.plot(t, y, color=c, lw=2, label=n)
        ax.set_title(title, loc="left", fontsize=14, fontweight="bold")
        ax.set_xlabel("frame"); ax.grid(axis="y", color="#e8e8e8"); ax.set_axisbelow(True)
        ax.legend(frameon=False, ncol=2, loc="lower right", bbox_to_anchor=(1, 1), fontsize=12)
        fig.tight_layout(pad=.4); fig.savefig(f"{OUT}/{name}.png", dpi=170); plt.close(fig)


def fig_strip():
    idx = [241, 243, 245, 246, 248]
    fig, ax = plt.subplots(2, 5, figsize=(9, 5))
    for k, t in enumerate(idx):
        skel(ax[0, k], prov[t]); skel(ax[1, k], enh[t]); ax[0, k].set_title(f"frame {t}", fontsize=13)
    for a, n in ((ax[0, 0], "제공 방법"), (ax[1, 0], "추가 방법")):
        a.text(-.85, 1.6, n, fontsize=13, fontweight="bold")
    fig.tight_layout(pad=.3); fig.savefig(f"{OUT}/fig5_strip.png", dpi=170); plt.close(fig)


def video():
    """original | raw | provided | enhanced, 30 fps"""
    W, H, S = 400, 480, 250
    conv = lambda h: tuple(int(h[i:i + 2], 16) for i in (5, 3, 1))
    cap = cv2.VideoCapture(glob(os.path.join(ROOT, "data", "raw_videos", "*.mp4"))[0])
    vw = cv2.VideoWriter(f"{OUT}/before_after.mp4", cv2.VideoWriter_fourcc(*"avc1"), 30, (4 * W, H))
    for t in range(len(raw)):
        ok, f = cap.read()
        cells = [cv2.resize(f[480:1632, 60:1020], (W, H))]
        for seq, name in ((raw, "raw (pelvis origin)"), (prov, "provided"), (enh, "enhanced")):
            c = np.full((H, W, 3), 255, np.uint8)
            px = lambda q: (int(W / 2 + q[0] * S), int(H - 40 - q[1] * S))
            cv2.line(c, (0, H - 40), (W, H - 40), (190, 190, 190), 1)
            for bones, col in ((MID, GRAY), (LEFT, BLUE), (RIGHT, ORANGE)):
                for a, b in bones:
                    cv2.line(c, px(seq[t, a]), px(seq[t, b]), conv(col), 4, cv2.LINE_AA)
            cv2.circle(c, px(seq[t, 0]), 12, conv(GRAY), -1, cv2.LINE_AA)
            cv2.putText(c, name, (10, 26), 0, .7, (40, 40, 40), 2, cv2.LINE_AA)
            cells.append(c)
        fr = np.hstack(cells)
        vw.write(fr)
        if t == 245:
            cv2.imwrite(f"{OUT}/video_frame245.png", fr)
    vw.release()


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    json.dump({"raw": metrics(raw), "provided": metrics(prov), "enhanced": metrics(enh)},
              open(f"{OUT}/metrics.json", "w"), indent=2)
    fig_acquisition(); fig_flip(); fig_curves(); fig_strip(); video()
