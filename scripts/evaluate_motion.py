"""Before/after metrics, all computed at 30 fps on the same clip."""
import numpy as np
from p1_2_enhanced import LIMBS, FEET

ARMS, BODY = [13, 14, 15, 16], list(range(11, 33))


def metrics(x):
    hip = x[:, [23, 24], 1].mean(1)
    rel = x - x[:, [23, 24]].mean(1, keepdims=True)
    step = np.linalg.norm(np.diff(rel[:, [15, 16]], axis=0), axis=2)
    low = x[:, FEET, 1].min(1)
    cv = [np.std(l) / np.mean(l) for p, c in LIMBS
          for l in [np.linalg.norm(x[:, p] - x[:, c], axis=1)]]
    return {
        "body jitter (mean |2nd diff|, cm)": 100 * np.linalg.norm(np.diff(x[:, BODY], 2, axis=0), axis=2).mean(),
        "pelvis height jitter (mean |2nd diff|, cm)": 100 * np.abs(np.diff(hip, 2)).mean(),
        "wrist jumps > 25 cm/frame (count)": int((step > .25).sum()),
        "bone length variation (mean CV, %)": 100 * np.mean(cv),
        "lowest foot |height| (mean, cm)": 100 * np.abs(low).mean(),
        "lowest foot below ground (max, cm)": 100 * max(0, -low.min()),
        "wrist range vs raw path (std, cm)": 100 * rel[:, [15, 16]].std(0).mean(),
    }
