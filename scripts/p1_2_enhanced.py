"""
Additional post-processing for BlazePose motion (bonus part of Assignment 02).

Pipeline
  1. remove_spikes      : Hampel filter (rolling median + MAD), replaces isolated outliers
                          (e.g. left/right arm flips while the arms overlap)
  2. gaussian_smooth    : temporal low-pass filter
  3. fix_bone_lengths   : re-impose constant limb lengths along the kinematic chain
  4. stable_ground      : height correction with toes + heels and a smoothed ground curve

Only numpy is required.
"""
import numpy as np

FEET = [29, 30, 31, 32]               # heels + toes

# (parent, child) ordered from the torso outwards
LIMBS = [
    (11, 13), (13, 15), (12, 14), (14, 16),
    (23, 25), (25, 27), (24, 26), (26, 28),
]
# points carried rigidly with the last joint of each limb
CARRIED = {15: [17, 19, 21], 16: [18, 20, 22], 27: [29, 31], 28: [30, 32]}


def _windows(x, half):
    """(T,...) -> (T, 2*half+1, ...) sliding windows with edge padding."""
    pad = np.concatenate([np.repeat(x[:1], half, 0), x, np.repeat(x[-1:], half, 0)])
    idx = np.arange(len(x))[:, None] + np.arange(2 * half + 1)[None]
    return pad[idx]


def remove_spikes(seq, half=5, k=3.0, floor=0.03):
    """Hampel filter: samples far from the local median are replaced by it."""
    win = _windows(seq, half)
    med = np.median(win, axis=1)
    mad = 1.4826 * np.median(np.abs(win - med[:, None]), axis=1)
    dist = np.linalg.norm(seq - med, axis=2)
    bad = dist > np.maximum(k * np.linalg.norm(mad, axis=2), floor)
    return np.where(bad[..., None], med, seq), bad


def gaussian_smooth(x, sigma=2.0):
    half = int(np.ceil(3 * sigma))
    w = np.exp(-0.5 * (np.arange(-half, half + 1) / sigma) ** 2)
    return np.tensordot(_windows(x, half), w / w.sum(), axes=([1], [0]))


def fix_bone_lengths(seq):
    """Keep every bone's direction, replace its length by the L/R median length."""
    out = seq.copy()
    length = {b: np.median(np.linalg.norm(seq[:, b[0]] - seq[:, b[1]], axis=1)) for b in LIMBS}
    for p, c in LIMBS:
        twin = (p + 1, c + 1) if p % 2 else (p - 1, c - 1)   # odd = left, even = right
        L = 0.5 * (length[(p, c)] + length[twin])
        d = seq[:, c] - seq[:, p]
        n = np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6)
        out[:, c] = out[:, p] + d / n * L
        for q in CARRIED.get(c, []):
            out[:, q] = seq[:, q] + (out[:, c] - seq[:, c])
    return out


def stable_ground(seq, sigma=2.0):
    """Lowest of toes AND heels -> smoothed curve -> subtract. No per-joint clamp."""
    low = seq[:, FEET, 1].min(axis=1)
    out = seq.copy()
    out[:, :, 1] -= gaussian_smooth(low, sigma)[:, None]
    return out


def enhance(raw):
    """raw (T,33,3) -> enhanced (T,33,3), info dict, and intermediate stages."""
    stages = {}
    x, spikes = remove_spikes(raw)
    stages["spike"] = x
    x = gaussian_smooth(x)
    stages["smooth"] = x
    x = fix_bone_lengths(x)
    stages["bone"] = x
    x = stable_ground(x)
    return x, {"spikes": spikes}, stages
