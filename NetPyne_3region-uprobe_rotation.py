#!/usr/bin/env python
"""NetPyNE 3-Region supplemental test: the Uprobe rotated 90 degrees about its shank.

The Uprobe is a single-shank laminar probe whose 23 contacts lie on one face of the shank. In the
published replicates (``region{R}_rep{N}_Uprobe``) that face points along +y of the lead-field grid,
i.e. perpendicular to the x axis along which the three Region layouts differ (Region 1 centre at
x = -1.0 mm, Region 2 at 0.0 mm, Region 3 at +1.0 mm). Regions 1 and 3 are mirror images about the
device axis, so a contact face perpendicular to x sees both the same way. This script builds the same
replicates with the contact face turned by 90 degrees, so that it points along x, and compares the
two orientations Region by Region.

Everything else is unchanged: the same lead field (``UProbe_yoshi_23e_450OD_100um.npz``), the same
placement maps (``map-region{R}_rep{N}_Uprobe.npz``: the same 216 source columns with the same
simulation trial at every grid point), the same depth settings and the same voltage computation as
``NetPyne_3region-processing.ipynb``. The only difference is the x/y rotation applied to the scalar
lead field before the voltage lookup: the processing notebook rotates the Uprobe field by one quarter
turn (``np.rot90(phi, k=1, axes=(0, 1))``, old +x -> new +y); here ``k`` is 0 (face along +x of the
lead-field grid) or 2 (face along -x).

Frames. The lead-field grid and the placement map have opposite lateral signs (a column at map
position (+x, +y) samples the lead field at (-x, -y) from the device axis; see
``column_voxel_offset``). In the placement-map frame, which is the frame of every layout figure, the
published Uprobe therefore faces -y, and the rotated Uprobe faces -x (``--facing +x``, towards the
Region 1 centre) or +x (``--facing -x``, towards the Region 3 centre). ``--facing`` is given in the
lead-field frame to match the ``LF_voltage_xy_rotation_k`` convention of the processing notebook;
both frames are printed and saved in the metadata.

Stages (``python NetPyne_3region-uprobe_rotation.py <stage> [options]``):

``process``   Build the rotated replicates ``region{R}_rep{N}_Uprobe_rot90/`` in OUT_ROOT (default
              DATA_ROOT; set a separate folder to keep every new file apart from the published data), with the
              same files as a processing-notebook replicate: per-column ``Uprobe_rot90-pt{NNN}-{trial}.pkl``,
              ``Uprobe_rot90-region{R}_rep{N}_Uprobe_rot90-superposed.pkl`` and ``metadata.pkl``.
              Existing per-column files are reused after a settings check. The simulation trial files
              are large (~12 GB per ``simData.pkl``), so each trial is loaded once and every pending
              column of every selected replicate that uses that trial is computed from it. With
              ``--trial-pool N`` (see below) both orientations are built from a fixed pool of N trials
              into ``region{R}_rep{N}_Uprobe_p{N}/`` and ``region{R}_rep{N}_Uprobe_rot90_p{N}/``.
``validate``  Recompute a few columns of an existing published Uprobe replicate with the published
              rotation (k = 1) and compare them with the stored per-column files. A check that this
              script's voltage computation matches the processing notebook; nothing is written.
``analyze``   Compare the published and rotated Uprobe replicates Region by Region (figures, tables,
              numbers) in ``OUT_DIR`` (default ``OUT_ROOT/results/uprobe_rotation/``, or
              ``uprobe_rotation_p{N}/`` in pool mode). Needs the superposed file and ``metadata.pkl`` of
              both orientations for every Region; the DiSc replicates, when present, are added to the
              Region-separability panels as a reference, and in pool mode so are the published full-pool
              Uprobe replicates.
``all``       ``process`` followed by ``analyze``.

Reduced trial pool (``--trial-pool N``). Each published replicate draws its 216 columns from ~70 of the
100 simulation trials, and every trial costs one ~12 GB read, so building the rotated copies of all
nine replicates reads ~100 trials and even one replicate per Region reads ~90. In pool mode the run
reads exactly N trial folders: a fixed pool of N trials is chosen once from ALL published Uprobe
layouts (per condition, the trials used by the most columns; pool
members per condition proportional to the square root of the condition's column count, at least one
each), every column whose trial is outside the pool is re-assigned to the pool trial of the same
condition with the fewest columns so far in that replicate, and BOTH orientations of every column are
computed from the same loaded trial (the voltage lookup is cheap once a trial is in memory). The two
orientations therefore still record identical source columns with identical trials and the comparison
stays paired; what changes against the published replicates is that fewer distinct trials are used
(each trial appears at more grid points). The published-orientation pool replicates
(``region{R}_rep{N}_Uprobe_p{N}``) are compared with the published full-pool replicates in ``analyze``
(``pool_fidelity`` table, reference set in the separability panels), which shows how much the pool
itself changed the recordings. The pool is written to ``trial_pool_p{N}.json`` in OUT_ROOT and the
re-assigned maps to ``map-region{R}_rep{N}_Uprobe_p{N}.npz``; a later run with the same N must find
the same pool. With N = 20 (default allocation 3 peak, 4 mid, 4 low, 9 off-best) the run reads 20
trials, whatever the number of replicates. Trials are read concurrently (``--parallel-loads``,
default 3, ~25 GB of RAM per concurrent load).

Comparisons made by ``analyze`` (response window 0-100 ms after stimulus onset; signal definitions
as in ``NetPyne_3region-results.ipynb``: LFP 1-300 Hz with common average reference, BHA 80-150 Hz
with CAR, MUA 300 Hz high-pass rectified, CSD = negated second difference of the LFP along the
shank):

1. ``layouts``: the Region layouts around the Uprobe with both contact-face directions drawn.
2. ``lfp_csd_grid``: CSD (heat map) with the LFP traces of all 23 contacts, representative replicate
   per Region, published orientation beside the rotated one.
3. ``depth_profiles``: per-contact response amplitude against depth for LFP, CSD (uV/mm^2), BHA and
   MUA, mean +/- SD over replicates, both orientations overlaid, per Region.
4. ``amplitude_ratio``: rotated / published amplitude per contact and overall, paired per replicate
   (the two orientations of a replicate record the same source columns with the same trials).
5. Region separability of the per-contact LFP response amplitudes (cosine distance): Region-by-Region
   distance matrices, MDS, silhouette with a label-permutation p, the mirror-pair test
   (d(R1,R3) against the radial distances) and leave-one-out nearest-centroid assignment, for the
   published Uprobe, the rotated Uprobe and (reference) the DiSc; plus the gain-versus-shape split
   of the Region effect and the mirror-pair gain ratio gain(R3)/gain(R1).

Depth convention: that of the LFP/CSD grids of the results notebook (``draw_lfp_csd_grid`` /
``depth_to_row``): contact index 0 is the deepest contact, at depth_max; contact i sits at
``depth_max - i * pitch`` (Uprobe: +2.20 mm - i x 0.100 mm, so the shank spans 0.00 to +2.20 mm; 0 =
pia, positive = deeper). The device span itself is the SETTINGS "device_depth_mm" range of the notebooks.

Output location. Nothing under DATA_ROOT is modified: the published maps and replicates are only read.
New folders, pool maps, the pool record and the results go to OUT_ROOT (``--out-root``), which defaults
to DATA_ROOT. ``analyze`` looks for the compared Uprobe sets in OUT_ROOT (then DATA_ROOT) and for the
DiSc and published Uprobe references in DATA_ROOT.

Requirements: numpy, scipy, pandas, matplotlib, scikit-learn. ``process``/``validate`` need the
lead field (~1.9 GB) and the NetPyNE trial folders; ``analyze`` reads only the superposed files.
"""
import argparse
import itertools
import json
import os
import pickle
import re
import sys
import time
import warnings
from os import path

import numpy as np
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from matplotlib.lines import Line2D
from matplotlib.patches import Wedge
from scipy.fft import dstn, idstn
from scipy.ndimage import distance_transform_edt
from scipy.signal import butter, sosfiltfilt

# =====================================================================================================
# Section 1: Settings
# =====================================================================================================

# EDIT ME: data root holding the published replicate folders region{R}_rep{N}_Uprobe/ (and the DiSc
# region{R}_rep{N}/) and the placement maps map-region{R}_rep{N}_Uprobe.npz. Read only. Also --data-root.
DATA_ROOT = r"/path/to/data_root"

# Folder receiving every new file (replicate folders, pool maps, trial_pool_p{N}.json, results/).
# None = DATA_ROOT. A separate folder keeps the supplemental data apart from the published data. Also --out-root.
OUT_ROOT = None

# EDIT ME: folder of NetPyNE single-column simulation trials, one subfolder per trial named
# {peak|mid|low|off_best}_trial_{N}, each with cellsData.pkl and simData.pkl. Also --sim-dir.
SIM_DIR = r"/path/to/netpyne_trials"

# Folder holding the lead-field .npz (None = DATA_ROOT). Also --leadfield-dir.
LEADFIELD_DIR = None

# Contact-face direction of the rotated Uprobe in the lead-field frame: "+x" (rotation k = 0) or
# "-x" (k = 2). The published Uprobe uses k = 1 (+y). Also --facing.
DEFAULT_FACING = "+x"

# Device labels / folder suffixes. The published Uprobe replicates are region{R}_rep{N}_Uprobe; the
# rotated ones are region{R}_rep{N}_Uprobe_rot90 with files prefixed Uprobe_rot90-.
ORIGINAL_LABEL, ORIGINAL_SUFFIX = "Uprobe", "_Uprobe"
ROTATED_LABEL, ROTATED_SUFFIX = "Uprobe_rot90", "_Uprobe_rot90"
DISC_LABEL = "DiSc"

# Reduced-trial-pool mode (--trial-pool N; see the module docstring). Folder suffixes and file prefixes get
# "_p{N}" (region{R}_rep{N}_Uprobe_p20/, Uprobe_p20-pt000-....pkl). Pool members per condition are weighted
# by the square root of the condition's column count over all published layouts ("sqrt"; "linear" =
# proportional). Trial folders are read concurrently by DEFAULT_PARALLEL_LOADS threads (--parallel-loads).
POOL_ALLOCATION_WEIGHT = "sqrt"
DEFAULT_PARALLEL_LOADS = 3

# Uprobe device preset, identical to DEVICE_PRESETS['Uprobe'] of the processing notebook.
UPROBE_PRESET = dict(lf_file="UProbe_yoshi_23e_450OD_100um.npz", depth_span_mm=2.20,
                     depth_display_shift_mm=-0.3, depth_compute_shift_mm=-0.3,
                     r_probe=0.225, exclusion_radius_mm=0.30)
LF_DEPTH_SHIFT_SIGN_CONVENTION = "positive_deeper_netpyne_y"
FACING_TO_K = {"+x": 0, "-x": 2}
PUBLISHED_K = 1
METHOD = "pop"            # population grouping of the voltages (type x layer), as in the notebook
TIME_REDUCE = 1
SIM_SAMPLING_RATE_HZ = 10000.0
REGION_X_CENTERS_MM = {1: -1.0, 2: 0.0, 3: 1.0}
R_MAX_MM, GRID_SPACING_MM, GRID_OFFSET_MM = 1.7, 0.2, 0.1

# Analysis settings (as in the results notebook).
SETTINGS = {
    "device_depth_mm": {"Uprobe": {"top": -0.30, "bottom": 1.90, "shift": 0.3},
                        "DiSc": {"top": -1.38, "bottom": 3.12, "shift": 0.2}},
    "stim_onset_ms": 100.0,
    "post_stim_window_ms": (0.0, 100.0),
    "n_label_permutations": 2000,
    "rng_seed": 0,
    "figure_dpi": 300,
}
N_UPROBE_CONTACTS, N_DISC_CONTACTS, N_DISC_COLUMNS = 23, 128, 8
CORTICAL_LAYERS_MM = [("L1", 0.0, 0.1), ("L2", 0.1, 0.16), ("L3", 0.16, 0.95), ("L4", 0.95, 1.25),
                      ("L5A", 1.25, 1.334), ("L5B", 1.334, 1.55), ("L6", 1.55, 2.0)]
BANDS = {"LFP": dict(kind="bp", lo=1.0, hi=300.0, car=True),
         "HighGamma": dict(kind="bp", lo=80.0, hi=150.0, car=True),
         "MUA": dict(kind="hp", lo=300.0, car=False)}
BAND_ORDER = ["LFP", "CSD", "HighGamma", "MUA"]
BAND_LABEL = {"LFP": "LFP 1-300 Hz", "CSD": "CSD (from LFP)", "HighGamma": "BHA 80-150 Hz",
              "MUA": "MUA >300 Hz, rectified"}
BAND_UNIT = {"LFP": "uV", "CSD": "uV/mm$^2$", "HighGamma": "uV", "MUA": "uV"}
REGION_ORDER = ["Region 1", "Region 2", "Region 3"]
R_SHORT = {r: r.replace("Region ", "R") for r in REGION_ORDER}
MIRROR_PAIR = ("Region 1", "Region 3")
CONDITION_ORDER = ["peak", "mid", "low", "off_best"]
CONDITION_COLORS = {"peak": "#d62728", "mid": "#ff7f0e", "low": "#2ca02c", "off_best": "#1f77b4"}
CONDITION_LABEL = {"peak": "Peak", "mid": "Mid", "low": "Low", "off_best": "Off-best"}
# Orientation colours (orange / blue-teal: distinct under red-green colour-vision deficiency; the
# rotated orientation is also always dashed) and the DiSc reference colour of the results notebook.
ORIENT_COLOR = {"original": "#c0562b", "rotated": "#1f6f8b"}
ORIENT_LS = {"original": "-", "rotated": "--"}
DISC_COLOR = "#3b6fb0"
PUBLISHED_REF_COLOR = "#6e6e6e"      # published full-pool Uprobe replicates, reference set in pool mode
REGION_COLOR = dict(zip(REGION_ORDER, plt.cm.Set2(np.linspace(0.05, 0.85, len(REGION_ORDER)))))

matplotlib.rcParams.update({"pdf.fonttype": 42, "ps.fonttype": 42, "svg.fonttype": "none",
                            "image.composite_image": False})


def facing_description(k):
    """Human-readable contact-face direction for rotation k (lead-field and map frames)."""
    lf = {0: "+x", 1: "+y", 2: "-x", 3: "-y"}[int(k) % 4]
    sign, axis = lf[0], lf[1]
    map_dir = ("-" if sign == "+" else "+") + axis           # map frame has the opposite lateral sign
    faces = {"-x": "the Region 1 centre (x = -1 mm)", "+x": "the Region 3 centre (x = +1 mm)",
             "-y": "neither Region centre (perpendicular to the Region axis)",
             "+y": "neither Region centre (perpendicular to the Region axis)"}[map_dir]
    return dict(rotation_k=int(k) % 4, facing_leadfield_frame=lf, facing_map_frame=map_dir,
                faces_region=faces)


# =====================================================================================================
# Section 2: Voltage pipeline (copied from NetPyne_3region-processing.ipynb)
# =====================================================================================================

def load_lead_field(npz_file):
    """Load a lead-field .npz and return (fields, grid_step_mm); fields is (Nx, Ny, Nz, 3, n_elec)."""
    with np.load(npz_file, allow_pickle=True) as data:
        G = data['G']
        meta = data['meta'][()]
    grid_start = np.asarray(meta['grid_start'], dtype=float)
    grid_stop = np.asarray(meta['grid_stop'], dtype=float)
    grid_step = np.asarray(meta['grid_step'], dtype=float)
    shape = [int(round(n)) for n in (grid_stop - grid_start) / grid_step + 1]
    n_elec = G.shape[2]
    fields = np.stack([np.reshape(G[:, 3 + k, :], (*shape, n_elec)) for k in range(3)], axis=3)
    return fields, grid_step


def _fill_nan_nearest(arr, nan_mask):
    """Replace NaN voxels in arr with the nearest non-NaN neighbour value."""
    _, idx = distance_transform_edt(nan_mask, return_indices=True)
    return arr[tuple(idx)]


def compute_scalar_lead_field(Lx, Ly, Lz, dx, dy, dz):
    """Recover the scalar potential phi from the vector lead field L = -grad(phi).

    DST-I Poisson solver with Dirichlet (zero) boundary conditions on the interior voxels. NaN
    voxels (device body) are filled by nearest-neighbour extrapolation before the divergence is
    taken and restored to NaN in the result. Units: L in V/A/m, dx in m, phi in Ohm.
    """
    Nx, Ny, Nz = Lx.shape
    nan_mask = np.isnan(Lx) | np.isnan(Ly) | np.isnan(Lz)
    n_nan = int(nan_mask.sum())
    if n_nan > 0:
        Lx = _fill_nan_nearest(Lx, nan_mask)
        Ly = _fill_nan_nearest(Ly, nan_mask)
        Lz = _fill_nan_nearest(Lz, nan_mask)
    Lx_in = Lx[1:-1, 1:-1, 1:-1]
    Ly_in = Ly[1:-1, 1:-1, 1:-1]
    Lz_in = Lz[1:-1, 1:-1, 1:-1]
    Ni, Nj, Nk = Lx_in.shape
    rho = (np.gradient(Lx_in, dx, axis=0) + np.gradient(Ly_in, dy, axis=1) + np.gradient(Lz_in, dz, axis=2))
    RHS_hat = dstn(-rho, type=1, axes=(0, 1, 2))
    i_idx = np.arange(Ni, dtype=np.float64)
    j_idx = np.arange(Nj, dtype=np.float64)
    k_idx = np.arange(Nk, dtype=np.float64)
    I, J, K = np.meshgrid(i_idx, j_idx, k_idx, indexing='ij')
    lam = ((2.0 * np.cos(np.pi * (I + 1) / (Ni + 1)) - 2.0) / dx**2
           + (2.0 * np.cos(np.pi * (J + 1) / (Nj + 1)) - 2.0) / dy**2
           + (2.0 * np.cos(np.pi * (K + 1) / (Nk + 1)) - 2.0) / dz**2)
    phi_hat = RHS_hat / lam
    phi_interior = idstn(phi_hat, type=1, axes=(0, 1, 2))
    phi = np.zeros((Nx, Ny, Nz), dtype=np.float64)
    phi[1:-1, 1:-1, 1:-1] = phi_interior
    if n_nan > 0:
        phi[nan_mask] = np.nan
    return phi


def scalar_lead_field_all(lf, voxel_mm):
    """phi for every electrode, sign-checked against electrode 0 exactly as in the notebook."""
    Nx, Ny, Nz = lf.shape[:3]
    n_elec = lf.shape[4]
    d = voxel_mm * 1e-3
    phi_all = np.zeros((Nx, Ny, Nz, n_elec), dtype=np.float64)
    t0 = time.perf_counter()
    for e in range(n_elec):
        phi_all[:, :, :, e] = compute_scalar_lead_field(
            lf[:, :, :, 0, e].astype(np.float64), lf[:, :, :, 1, e].astype(np.float64),
            lf[:, :, :, 2, e].astype(np.float64), d, d, d)
    print(f"  scalar lead field for {n_elec} electrodes in {time.perf_counter() - t0:.1f} s")
    # Sign check: rebuild L = -grad(phi) for electrode 0; a sign-flipped phi gives ~200 % error.
    Lx0 = lf[:, :, :, 0, 0].astype(np.float64)
    Ly0 = lf[:, :, :, 1, 0].astype(np.float64)
    Lz0 = lf[:, :, :, 2, 0].astype(np.float64)
    nan_mask = np.isnan(Lx0) | np.isnan(Ly0) | np.isnan(Lz0)
    grad = np.gradient(np.where(nan_mask, 0.0, phi_all[:, :, :, 0]), d, d, d)
    sl = np.s_[2:-2, 2:-2, 2:-2]
    valid = ~nan_mask[sl]
    L_orig = np.stack([Lx0[sl][valid], Ly0[sl][valid], Lz0[sl][valid]], axis=-1)
    L_rec = np.stack([-grad[0][sl][valid], -grad[1][sl][valid], -grad[2][sl][valid]], axis=-1)
    rel_err = np.sqrt(np.mean((L_rec - L_orig) ** 2)) / (np.sqrt(np.mean(L_orig ** 2)) + 1e-30)
    if rel_err > 1.5:
        phi_all = -phi_all
        print(f"  sign check: relative error {rel_err * 100:.1f} % -> phi negated")
    else:
        print(f"  sign check passed (relative error {rel_err * 100:.2f} %)")
    return phi_all


def rotate_voltage_field(phi_all, k):
    """x/y rotation of the scalar lead field used for the voltage lookup (depth z unchanged)."""
    k = int(k) % 4
    if k == 0:
        return phi_all
    if phi_all.shape[0] != phi_all.shape[1]:
        raise ValueError(f"Cannot rotate the scalar LF in x/y: Nx={phi_all.shape[0]} != Ny={phi_all.shape[1]}.")
    return np.rot90(phi_all, k=k, axes=(0, 1))


def load_segment_midpoints(cell_data):
    """Segment midpoints (NetPyNE um) of every cell, as three lists of per-cell arrays (x, y=depth, z)."""
    sx, sy, sz = [], [], []
    for cell_key in cell_data.keys():
        p0 = cell_data[cell_key]['segCoords']['p0']
        p1 = cell_data[cell_key]['segCoords']['p1']
        sx.append((p0[0] + p1[0]) / 2)
        sy.append((p0[1] + p1[1]) / 2)
        sz.append((p0[2] + p1[2]) / 2)
    return sx, sy, sz


def segment_voxels(x_um, y_um, z_um, local_LF_center, vox_scale_um, depth_compute_shift_um, nz_voxels):
    """NetPyNE segment positions (um) -> LF voxel indices. NetPyNE x -> LF x, y (depth) -> LF z
    (flipped about the z midpoint), z -> LF y."""
    shifted_x = ((x_um + local_LF_center[0]) / vox_scale_um).astype(int)
    shifted_z = ((y_um + depth_compute_shift_um + local_LF_center[1]) / vox_scale_um).astype(int)
    shifted_z = (nz_voxels - 1) - shifted_z
    shifted_y = ((z_um + local_LF_center[2]) / vox_scale_um).astype(int)
    return shifted_x, shifted_y, shifted_z


def column_voxel_offset(x_mm, y_mm, voxel_mm):
    """Integer voxel offset of a column at map position (x_mm, y_mm); subtracted from the segment
    voxel indices, so a column at map (+x, +y) samples the lead field at (-x, -y) from the centre."""
    return int(round(float(x_mm) / voxel_mm)), int(round(float(y_mm) / voxel_mm))


def build_seg_pos_cache(cell_data, LF_center_um, voxel_mm, depth_compute_shift_mm, nz_voxels):
    """Per-group segment voxel positions from a reference cellsData.pkl (shared by all trials)."""
    cell_keys = list(cell_data.keys())
    sx, sy, sz = load_segment_midpoints(cell_data)
    pos_avg = np.array([np.hstack(sx).mean(), np.hstack(sy).mean(), np.hstack(sz).mean()])
    local_LF_center = LF_center_um - pos_avg
    vox_scale_um = 1e3 * voxel_mm
    depth_compute_shift_um = float(depth_compute_shift_mm) * 1000.0
    if METHOD == 'pop':
        chosen_set = [cell_data[k]['pop'] for k in cell_keys]
    elif METHOD == 'cells':
        chosen_set = [cell_data[k]['cellType'] for k in cell_keys]
    else:
        raise ValueError("METHOD must be 'pop' or 'cells'")
    unique_groups = np.unique(chosen_set)
    group_cell_keys, group_voxel_positions = {}, {}
    for grp in unique_groups:
        idxs = [i for i, lbl in enumerate(chosen_set) if lbl == grp]
        group_cell_keys[grp] = [cell_keys[i] for i in idxs]
        group_voxel_positions[grp] = segment_voxels(
            np.concatenate([np.asarray(sx[i], dtype=np.float32) for i in idxs]),
            np.concatenate([np.asarray(sy[i], dtype=np.float32) for i in idxs]),
            np.concatenate([np.asarray(sz[i], dtype=np.float32) for i in idxs]),
            local_LF_center, vox_scale_um, depth_compute_shift_um, nz_voxels)
    return {'unique_groups': unique_groups, 'group_cell_keys': group_cell_keys,
            'group_voxel_positions': group_voxel_positions}


def build_segment_matrix(cdipoles, time_short):
    """Concatenate per-cell (time, segs_cell) arrays into (len(time_short), S_total)."""
    mats = [arr[:, None] if np.asarray(arr).ndim == 1 else np.asarray(arr) for arr in cdipoles]
    if not mats:
        return np.zeros((len(time_short), 0), dtype=float)
    return np.hstack(mats)[time_short]


def gather_G(fields64c, shifted_x, shifted_y, shifted_z, col_vox_x, col_vox_y):
    """Scalar lead field of every segment for every electrode, (n_segments, n_electrodes)."""
    x = np.asarray(shifted_x, dtype=int) - int(col_vox_x)
    y = np.asarray(shifted_y, dtype=int) - int(col_vox_y)
    z = np.asarray(shifted_z, dtype=int)
    x_clipped = np.clip(x, 0, fields64c.shape[0] - 1)
    y_clipped = np.clip(y, 0, fields64c.shape[1] - 1)
    z_clipped = np.clip(z, 0, fields64c.shape[2] - 1)
    n_clipped = int(np.sum((x != x_clipped) | (y != y_clipped) | (z != z_clipped)))
    G = fields64c[x_clipped, y_clipped, z_clipped]
    return np.nan_to_num(G), n_clipped


class _ChunkedReader:
    """File wrapper for pickle.load that serves large reads in 64 MB pieces and survives transient read errors.

    simData.pkl is ~12 GB. On some file systems (network and cloud-synced folders) a single read of
    more than about 2 GB fails with OSError 22 (Invalid argument); reading in pieces avoids that. The
    same folders occasionally fail a single 64 MB piece in the middle of a file (the same OSError 22
    while the file is being streamed from the cloud); when `file_path` is given, such a failure is
    retried up to RETRIES times after a pause, reopening the file and seeking to the failed position,
    so that the 12 GB already read are not lost.
    """
    CHUNK = 64 * 1024 * 1024
    RETRIES = 6
    PAUSE_S = 20.0

    def __init__(self, fh, file_path=None):
        self._fh = fh
        self._path = file_path

    def close(self):
        self._fh.close()

    def _retry(self, op, *op_args):
        """Run op(self._fh, *op_args) (a single <= CHUNK read); reopen + seek + retry on OSError."""
        for attempt in range(self.RETRIES + 1):
            pos = self._fh.tell()
            try:
                return op(self._fh, *op_args)
            except OSError as e:
                if self._path is None or attempt == self.RETRIES:
                    raise
                print(f"  read error at byte {pos:,} of {self._path} ({e}); reopening and retrying "
                      f"({attempt + 1}/{self.RETRIES}) after {self.PAUSE_S:.0f} s", flush=True)
                time.sleep(self.PAUSE_S)
                try:
                    self._fh.close()
                except OSError:
                    pass
                self._fh = open(self._path, 'rb')
                self._fh.seek(pos)

    def read(self, n=-1):
        if n is None or n < 0:
            parts = []
            while True:
                b = self._retry(lambda fh, k: fh.read(k), self.CHUNK)
                if not b:
                    return b"".join(parts)
                parts.append(b)
        if n <= self.CHUNK:
            return self._retry(lambda fh, k: fh.read(k), n)
        parts, left = [], n
        while left > 0:
            b = self._retry(lambda fh, k: fh.read(k), min(self.CHUNK, left))
            if not b:
                break
            parts.append(b)
            left -= len(b)
        return b"".join(parts)

    def readline(self):
        return self._retry(lambda fh: fh.readline())

    def readinto(self, buf):
        view = memoryview(buf).cast("B")
        done = 0
        while done < len(view):
            got = self._retry(lambda fh, v: fh.readinto(v), view[done:done + self.CHUNK])
            if not got:
                break
            done += got
        return done


def load_trial_currents(sim_folder):
    """Membrane currents of one trial: {cell: (time, segments) array}."""
    f = path.join(sim_folder, 'simData.pkl')
    reader = _ChunkedReader(open(f, 'rb'), f)
    try:
        data = pickle.load(reader)
    finally:
        reader.close()
    return {cell: current for cell, current in data['iMembrane'].items() if not isinstance(current, dict)}


def trial_segment_matrices(currents, seg_cache):
    """Per-group (time, segments) float32 current matrices of one trial, built once per trial."""
    n_time = next(iter(currents.values())).shape[0]
    time_short = np.arange(0, n_time, TIME_REDUCE, dtype=int)
    mats = {}
    for grp in seg_cache['unique_groups']:
        cdipoles = [np.asarray(currents[k], dtype=np.float32) for k in seg_cache['group_cell_keys'][grp] if k in currents]
        mats[grp] = build_segment_matrix(cdipoles, time_short)
    return mats, time_short


def column_voltage(mats, time_short, seg_cache, fields64c, col_vox_x, col_vox_y, label=""):
    """Voltage (float32, time x groups x electrodes, uV) of one placed column.

    Same arithmetic as _process_single_point of the processing notebook: per group, current
    matrix @ gathered phi, accumulated in float32, then x 1e-3 (nA x Ohm = nV -> uV).
    """
    unique_groups = seg_cache['unique_groups']
    voltage = np.zeros((time_short.shape[0], unique_groups.shape[0], fields64c.shape[-1]), dtype=np.float32)
    total_clipped = 0
    for c, grp in enumerate(unique_groups):
        A = mats[grp]
        if A.size == 0:
            continue
        G, n_clipped = gather_G(fields64c, *seg_cache['group_voxel_positions'][grp], col_vox_x, col_vox_y)
        if G.shape[0] != A.shape[1]:
            raise ValueError(f"Mismatch: segments in currents ({A.shape[1]}) != positions ({G.shape[0]})")
        total_clipped += n_clipped
        voltage[:, c] += np.nan_to_num(A @ G)
    if total_clipped > 0:
        print(f"    Warning: {total_clipped} segment position(s) clipped to the LF boundary {label}")
    return voltage * 1e-3, unique_groups


def npz_scalar(loaded, key, default):
    if key not in loaded.files:
        return default
    value = np.asarray(loaded[key]).ravel()
    if value.size == 0:
        return default
    return value[0].item() if hasattr(value[0], 'item') else value[0]


def load_placement_map(map_file):
    """Column placements and placement settings of a saved map-*.npz."""
    with np.load(map_file, allow_pickle=True) as loaded:
        grid_x = loaded['grid_x']
        grid_y = loaded['grid_y']
        conditions = loaded['conditions'].astype(str)
        trial_nums = loaded['trial_nums'].astype(int)
        file_names = loaded['file_names'].astype(str)
        available_trials = {c: sorted(loaded[f'{c}_trials'].tolist()) for c in CONDITION_ORDER}
        info = dict(
            x_region_center=float(npz_scalar(loaded, 'x_region_center', np.nan)),
            placement_layout_mode=str(npz_scalar(loaded, 'placement_layout_mode', 'disc_base_plus_uprobe')),
            base_layout_replicate_name=str(npz_scalar(loaded, 'base_layout_replicate_name', '')),
            base_layout_file=path.basename(str(npz_scalar(loaded, 'base_layout_file', '')).replace('\\', '/')),
            placement_y_shift_mm=float(npz_scalar(loaded, 'placement_y_shift_mm', -0.2)),
            exclusion_radius_mm=float(npz_scalar(loaded, 'exclusion_radius_mm',
                                                 npz_scalar(loaded, 'r_min', UPROBE_PRESET['exclusion_radius_mm']))),
            base_layout_point_count=int(npz_scalar(loaded, 'base_layout_point_count', 0)),
            added_point_count=int(npz_scalar(loaded, 'added_point_count', 0)),
            outer_boundary_center_x_mm=float(npz_scalar(loaded, 'outer_boundary_center_x_mm', 0.0)),
            outer_boundary_center_y_mm=float(npz_scalar(loaded, 'outer_boundary_center_y_mm', -0.2)),
            r_min=float(npz_scalar(loaded, 'r_min', UPROBE_PRESET['exclusion_radius_mm'])),
            r_max=float(npz_scalar(loaded, 'r_max', R_MAX_MM)),
            grid_spacing=float(npz_scalar(loaded, 'grid_spacing', GRID_SPACING_MM)),
            grid_offset=float(npz_scalar(loaded, 'grid_offset', GRID_OFFSET_MM)),
        )
    placements = [dict(point_number=i, x=float(grid_x[i]), y=float(grid_y[i]), file_name=str(file_names[i]),
                       condition=str(conditions[i]), trial=int(trial_nums[i])) for i in range(len(grid_x))]
    return placements, available_trials, info


def column_filename(label, placement):
    return f"{label}-pt{int(placement['point_number']):03d}-{placement['file_name']}.pkl"


CACHE_CHECK_KEYS = ('LF_depth_compute_shift_mm', 'LF_voltage_xy_rotation_k', 'LF_voltage_xy_rotation_axes',
                    'placement_layout_mode', 'base_layout_replicate_name', 'placement_y_shift_mm',
                    'exclusion_radius_mm', 'region_number', 'replicate_number', 'device_suffix',
                    'active_device_key')


def validate_cached_settings(col_file, current_settings):
    """Reject an existing per-column file produced with different run settings."""
    with open(col_file, 'rb') as pf:
        cached = pickle.load(pf)
    for key in CACHE_CHECK_KEYS:
        if key not in cached:
            raise RuntimeError(f"Existing per-column file lacks '{key}'. Delete it to recompute:\n  {col_file}")
        cached_value, current_value = cached[key], current_settings[key]
        if isinstance(current_value, float):
            same = np.isclose(float(cached_value), current_value)
        elif isinstance(current_value, tuple):
            same = tuple(cached_value) == current_value
        else:
            same = str(cached_value) == str(current_value)
        if not same:
            raise RuntimeError(f"Existing per-column file was generated with {key}={cached_value!r}, but the "
                               f"current setting is {current_value!r}. Delete it to recompute:\n  {col_file}")


class LeadFieldContext:
    """The loaded Uprobe lead field, its scalar form rotated for the voltage lookup, and the
    segment-position cache shared by every column."""

    def __init__(self, leadfield_dir, sim_dir, rotation_ks, reference_trial_folder):
        """rotation_ks: the x/y rotations (0-3) whose rotated scalar lead fields are needed."""
        lf_path = path.join(leadfield_dir, UPROBE_PRESET['lf_file'])
        if not path.exists(lf_path):
            raise FileNotFoundError(f"Lead-field file not found: {lf_path}")
        print(f"Loading lead field {lf_path} ...")
        t0 = time.perf_counter()
        fields, grid_step = load_lead_field(lf_path)
        if not np.allclose(grid_step, grid_step[0]):
            raise ValueError(f"Lead-field grid step must be isotropic; got {grid_step} mm.")
        self.voxel_mm = float(grid_step[0])
        self.n_electrodes = int(fields.shape[4])
        self.shape = tuple(int(v) for v in fields.shape[:3])
        midpoint = [s // 2 for s in self.shape]
        centre_mm = np.array(midpoint) * self.voxel_mm
        # LF centre in um in NetPyNE (x, y=depth, z) order: x -> LF x, depth -> LF z, z -> LF y.
        self.LF_center_um = np.array([centre_mm[0], centre_mm[2], centre_mm[1]]) * 1000.0
        print(f"  shape {fields.shape}, {self.voxel_mm} mm/voxel, loaded in {time.perf_counter() - t0:.1f} s")
        phi_all = scalar_lead_field_all(fields, self.voxel_mm)
        del fields
        self.rotation_ks = sorted({int(k) % 4 for k in np.atleast_1d(rotation_ks)})
        self.fields64c = {k: np.array(rotate_voltage_field(phi_all, k), dtype=np.float32, copy=True)
                          for k in self.rotation_ks}
        del phi_all
        for k in self.rotation_ks:
            print(f"  voltage lead field rotation k={k} (axes 0, 1); "
                  f"{facing_description(k)['facing_leadfield_frame']} in the lead-field frame")
        cells_file = path.join(sim_dir, reference_trial_folder, 'cellsData.pkl')
        with open(cells_file, 'rb') as fp:
            cell_data = pickle.load(fp)
        self.seg_cache = build_seg_pos_cache(cell_data, self.LF_center_um, self.voxel_mm,
                                             UPROBE_PRESET['depth_compute_shift_mm'], self.shape[2])
        print(f"  segment cache from {reference_trial_folder}: {len(self.seg_cache['unique_groups'])} groups")

    def depth_rotation_metadata(self, rotation_k):
        rotation_k = int(rotation_k) % 4
        if rotation_k not in self.fields64c:
            raise KeyError(f"rotation k={rotation_k} was not loaded (have {self.rotation_ks})")
        fd = facing_description(rotation_k)
        return {
            'LF_depth_span_mm': float(UPROBE_PRESET['depth_span_mm']),
            'LF_depth_display_shift_mm': float(UPROBE_PRESET['depth_display_shift_mm']),
            'LF_depth_compute_shift_mm': float(UPROBE_PRESET['depth_compute_shift_mm']),
            'LF_depth_shift_sign_convention': LF_DEPTH_SHIFT_SIGN_CONVENTION,
            'LF_voltage_xy_rotation_k': int(rotation_k),
            'LF_voltage_xy_rotation_axes': (0, 1),
            'LF_voltage_xy_rotation_scope': 'voltage_only',
            'LF_voltage_xy_rotation_condition': 'supplemental Uprobe rotation (NetPyne_3region-uprobe_rotation.py)',
            'contact_facing_leadfield_frame': fd['facing_leadfield_frame'],
            'contact_facing_map_frame': fd['facing_map_frame'],
            'contact_faces_region': fd['faces_region'],
        }


# =====================================================================================================
# Section 3: process / validate stages
# =====================================================================================================

# ---- reduced trial pool -----------------------------------------------------------------------------

def trial_number(trial_folder):
    return int(str(trial_folder).rsplit('_', 1)[1])


def pool_names(n_pool):
    """Device labels and folder suffixes of the two orientations in reduced-trial-pool mode."""
    tag = f"_p{int(n_pool)}"
    return dict(original_label=ORIGINAL_LABEL + tag, original_suffix=ORIGINAL_SUFFIX + tag,
                rotated_label=ROTATED_LABEL + tag, rotated_suffix=ROTATED_SUFFIX + tag)


def pool_record_file(data_root, n_pool):
    return path.join(data_root, f"trial_pool_p{int(n_pool)}.json")


def published_uprobe_maps(data_root):
    files = sorted(f for f in os.listdir(data_root)
                   if re.fullmatch(r"map-region\d+_rep\d+" + re.escape(ORIGINAL_SUFFIX) + r"\.npz", f))
    if not files:
        raise FileNotFoundError(f"No published Uprobe placement maps map-region*_rep*{ORIGINAL_SUFFIX}.npz in {data_root}")
    return [path.join(data_root, f) for f in files]


def allocate_pool(column_counts, n_pool, available_counts):
    """Pool members per condition: weight sqrt (or linear) of the condition's column count, at least one per
    used condition, at most the condition's available trials, largest-remainder rounding to n_pool."""
    conds = [c for c in CONDITION_ORDER if column_counts.get(c, 0) > 0]
    if n_pool < len(conds):
        raise ValueError(f"--trial-pool must be at least {len(conds)} (one trial per used condition)")
    caps = np.array([available_counts.get(c, 0) for c in conds], dtype=int)
    if n_pool > caps.sum():
        raise ValueError(f"--trial-pool {n_pool} exceeds the {caps.sum()} available trials of the used conditions")
    counts = np.array([column_counts[c] for c in conds], dtype=float)
    w = np.sqrt(counts) if POOL_ALLOCATION_WEIGHT == "sqrt" else counts
    target = w / w.sum() * n_pool
    alloc = np.clip(np.floor(target).astype(int), 1, caps)
    while alloc.sum() < n_pool:                      # largest remainder first, respecting the caps
        room = alloc < caps
        alloc[np.argmax(np.where(room, target - alloc, -np.inf))] += 1
    while alloc.sum() > n_pool:
        room = alloc > 1
        alloc[np.argmin(np.where(room, target - alloc, np.inf))] -= 1
    return dict(zip(conds, alloc.tolist()))


def choose_trial_pool(data_root, n_pool, sim_dir=None):
    """The fixed trial pool of pool mode, chosen from ALL published Uprobe layouts so that it does not depend
    on --regions/--replicates: per condition, the trials used by the most columns (ties: lower trial number),
    as many as allocate_pool() gives. Trials whose folder is missing in sim_dir are not eligible."""
    use_counts, column_counts, available, map_files = {}, {}, {}, published_uprobe_maps(data_root)
    for f in map_files:
        placements, avail, _ = load_placement_map(f)
        for p in placements:
            use_counts[p['file_name']] = use_counts.get(p['file_name'], 0) + 1
            column_counts[p['condition']] = column_counts.get(p['condition'], 0) + 1
        for c, trials in avail.items():
            available.setdefault(c, set()).update(int(t) for t in trials)
    dropped = []
    eligible = {}
    for c, trials in available.items():
        names = [f"{c}_trial_{t}" for t in sorted(trials)]
        if sim_dir is not None:
            missing = [t for t in names if not path.isdir(path.join(sim_dir, t))]
            dropped += missing
            names = [t for t in names if t not in missing]
        eligible[c] = names
    allocation = allocate_pool(column_counts, n_pool, {c: len(v) for c, v in eligible.items()})
    pool = {}
    for c, n in allocation.items():
        ranked = sorted(eligible[c], key=lambda t: (-use_counts.get(t, 0), trial_number(t)))
        pool[c] = sorted(ranked[:n], key=trial_number)
    kept = sum(use_counts.get(t, 0) for ts in pool.values() for t in ts)
    return dict(n_pool=int(n_pool), allocation_weight=POOL_ALLOCATION_WEIGHT, allocation=allocation, pool=pool,
                columns_kept=int(kept), columns_total=int(sum(use_counts.values())),
                column_counts_by_condition=column_counts, n_published_maps=len(map_files),
                trials_missing_in_sim_dir=sorted(dropped))


def load_or_save_pool(data_root, pool_info):
    """Write trial_pool_p{N}.json on the first run; later runs with the same N must find the same pool."""
    f = pool_record_file(data_root, pool_info['n_pool'])
    if path.exists(f):
        with open(f, 'r', encoding='utf-8') as fh:
            saved = json.load(fh)
        if saved.get('pool') != pool_info['pool']:
            raise RuntimeError(f"The trial pool recorded in {f} differs from the pool chosen now; the per-column "
                               f"files of *_p{pool_info['n_pool']} were built with the recorded pool. Delete the "
                               f"*_p{pool_info['n_pool']} folders, the pool maps and the json to start over.")
        return f, False
    with open(f, 'w', encoding='utf-8') as fh:
        json.dump(pool_info, fh, indent=1)
    return f, True


def remap_placements_to_pool(placements, pool):
    """Columns whose trial is in the pool keep it; every other column takes the pool trial of its condition
    with the fewest columns so far in this replicate (ties: lowest trial number), in point order."""
    load = {t: 0 for ts in pool.values() for t in ts}
    for p in placements:
        if p['file_name'] in load:
            load[p['file_name']] += 1
    out, n_remapped = [], 0
    for p in placements:
        q = dict(p, source_file_name=p['file_name'])
        if p['file_name'] not in load:
            candidates = pool.get(p['condition'], [])
            if not candidates:
                raise RuntimeError(f"The trial pool has no trial of condition '{p['condition']}'")
            t = min(candidates, key=lambda t: (load[t], trial_number(t)))
            load[t] += 1
            q['file_name'], q['trial'] = t, trial_number(t)
            n_remapped += 1
        out.append(q)
    return out, n_remapped


def write_pool_map(src_map_file, dst_map_file, placements, pool_info, suffix, label, n_remapped):
    """The re-assigned placement map: the published map's arrays with the pool trials, plus the pool record."""
    with np.load(src_map_file, allow_pickle=True) as loaded:
        arrays = {k: loaded[k] for k in loaded.files}
    arrays['trial_nums'] = np.array([int(p['trial']) for p in placements], dtype=np.int64)
    arrays['file_names'] = np.array([p['file_name'] for p in placements])
    arrays['source_file_names'] = np.array([p['source_file_name'] for p in placements])
    for c in CONDITION_ORDER:
        arrays[f'{c}_trials'] = np.array(sorted(trial_number(t) for t in pool_info['pool'].get(c, [])), dtype=np.int64)
    arrays['device_suffix'] = np.array([suffix])
    arrays['active_device_key'] = np.array([label.lower()])
    arrays['trial_pool_size'] = np.array([int(pool_info['n_pool'])])
    arrays['n_columns_remapped'] = np.array([int(n_remapped)])
    arrays['source_placement_map'] = np.array([path.basename(src_map_file)])
    np.savez(dst_map_file, **arrays)


def replicate_jobs(data_root, regions, replicates, label, suffix, info_source_suffix=ORIGINAL_SUFFIX,
                   pool_info=None, pool_map_suffix=None, out_root=None):
    """One job per (Region, replicate): the placements of the published Uprobe map (read from data_root),
    the output folder of the device `label` (under out_root, default data_root) and the settings saved
    with its files. With pool_info the placements are re-assigned to the trial pool and the re-assigned
    map is written as map-{base}{pool_map_suffix}.npz in out_root (shared by the two orientations; an
    existing one must hold the same trial assignment)."""
    out_root = out_root or data_root
    jobs = []
    for region in regions:
        for rep in replicates:
            base = f"region{region}_rep{rep}"
            map_file = path.join(data_root, f"map-{base}{info_source_suffix}.npz")
            if not path.exists(map_file):
                print(f"  skipping {base}: placement map not found: {map_file}")
                continue
            placements, available_trials, info = load_placement_map(map_file)
            if not np.isfinite(info['x_region_center']):
                info['x_region_center'] = REGION_X_CENTERS_MM[region]
            name = f"{base}{suffix}"
            pool_meta = {}
            if pool_info is not None:
                placements, n_remapped = remap_placements_to_pool(placements, pool_info['pool'])
                available_trials = {c: sorted(trial_number(t) for t in pool_info['pool'].get(c, [])) for c in CONDITION_ORDER}
                pool_map = path.join(out_root, f"map-{base}{pool_map_suffix}.npz")
                if path.exists(pool_map):
                    with np.load(pool_map, allow_pickle=True) as loaded:
                        same = (loaded['file_names'].astype(str).tolist() == [p['file_name'] for p in placements]
                                and np.allclose(loaded['grid_x'], [p['x'] for p in placements])
                                and np.allclose(loaded['grid_y'], [p['y'] for p in placements]))
                    if not same:
                        raise RuntimeError(f"{pool_map} holds a different trial assignment than the current pool.")
                else:
                    write_pool_map(map_file, pool_map, placements, pool_info, pool_map_suffix,
                                   ORIGINAL_LABEL + f"_p{pool_info['n_pool']}", n_remapped)
                pool_meta = {
                    'trial_pool_size': int(pool_info['n_pool']),
                    'trial_pool_file': path.basename(pool_record_file(out_root, pool_info['n_pool'])),
                    'trial_pool': {c: list(v) for c, v in pool_info['pool'].items()},
                    'n_columns_remapped': int(n_remapped),
                    'published_placement_map': path.basename(map_file),
                }
                map_file = pool_map
            placement_meta = {
                'placement_layout_mode': info['placement_layout_mode'],
                'base_layout_replicate_name': info['base_layout_replicate_name'] or base,
                'base_layout_file': info['base_layout_file'] or f"map-{base}.npz",
                'placement_y_shift_mm': info['placement_y_shift_mm'],
                'exclusion_radius_mm': info['exclusion_radius_mm'],
                'base_layout_point_count': info['base_layout_point_count'],
                'added_point_count': info['added_point_count'],
                'outer_boundary_center_x_mm': info['outer_boundary_center_x_mm'],
                'outer_boundary_center_y_mm': info['outer_boundary_center_y_mm'],
                'region_number': int(region),
                'replicate_number': int(rep),
                'replicate_base_name': base,
                'device_suffix': suffix,
                'active_device_key': label.lower(),
                'source_placement_map': path.basename(map_file),
                **pool_meta,
            }
            jobs.append(dict(region=int(region), rep=int(rep), base=base, name=name, label=label,
                             out_dir=path.join(out_root, name), placements=placements,
                             available_trials=available_trials, info=info, placement_meta=placement_meta))
    return jobs


def write_superposed(job, group_names_hint=None):
    """Sum the per-column files of a job (float64) and write the superposed file and metadata.pkl."""
    out = job['out_dir']
    superposed, group_names, n_loaded, missing = None, None, 0, []
    for p in job['placements']:
        f = path.join(out, column_filename(job['label'], p))
        if not path.exists(f):
            missing.append(f)
            continue
        with open(f, 'rb') as fh:
            col = pickle.load(fh)
        v = np.asarray(col['voltage'], dtype=np.float64)
        if superposed is None:
            superposed = np.zeros_like(v)
            group_names = col['groups']
        superposed += v
        n_loaded += 1
    if missing:
        print(f"  {job['name']}: {len(missing)} per-column file(s) missing; superposition not written")
        return False
    with open(path.join(out, f"{job['label']}-{job['name']}-superposed.pkl"), 'wb') as fh:
        pickle.dump(superposed, fh)
    metadata = {
        'group_names': group_names,
        'method': METHOD,
        'sampling_rate': SIM_SAMPLING_RATE_HZ / TIME_REDUCE,
        'time_reduce': TIME_REDUCE,
        'replicate_name': job['name'],
        'column_placements': job['placements'],
        'column_file_pattern': f"{job['label']}-pt{{point_number:03d}}-{{file_name}}.pkl",
        'n_columns': len(job['placements']),
        'LF_labels': [job['label']],
        'LF_files': [UPROBE_PRESET['lf_file']],
        'LF_scales': [job['voxel_mm']],
        'LF_id': 0,
        **job['depth_rotation_meta'],
        **job['placement_meta'],
        'r_min': job['info']['r_min'],
        'r_max': job['info']['r_max'],
        'r_probe': UPROBE_PRESET['r_probe'],
        'grid_spacing': job['info']['grid_spacing'],
        'grid_offset': job['info']['grid_offset'],
        'x_region_center': job['info']['x_region_center'],
        'available_trials': job['available_trials'],
        'source_uprobe_replicate': f"{job['base']}{ORIGINAL_SUFFIX}",
    }
    with open(path.join(out, 'metadata.pkl'), 'wb') as fh:
        pickle.dump(metadata, fh)
    print(f"  {job['name']}: superposed {n_loaded} columns, RMS {np.sqrt(np.mean(superposed ** 2)):.3f} uV; "
          f"metadata written")
    return True


def _load_trial_matrices(sim_dir, trial, seg_cache):
    """Worker: read one trial and build its per-group current matrices (float32); the raw currents are freed."""
    t0 = time.perf_counter()
    currents = load_trial_currents(path.join(sim_dir, trial))
    mats, time_short = trial_segment_matrices(currents, seg_cache)
    del currents
    return mats, time_short, time.perf_counter() - t0


def stage_process(args):
    from concurrent.futures import ThreadPoolExecutor

    data_root, sim_dir = args.data_root, args.sim_dir
    out_root = args.out_root or data_root
    os.makedirs(out_root, exist_ok=True)
    print(f"Published data (read only): {data_root}" + (f"\nNew files: {out_root}" if out_root != data_root else ""))
    leadfield_dir = args.leadfield_dir or data_root
    rotation_k = FACING_TO_K[args.facing]
    fd = facing_description(rotation_k)
    print(f"Rotated Uprobe: contact face {fd['facing_leadfield_frame']} in the lead-field frame = "
          f"{fd['facing_map_frame']} in the placement-map frame, towards {fd['faces_region']}; rotation k={rotation_k}")
    if not path.isdir(sim_dir):
        raise FileNotFoundError(f"Simulation-trial folder not found: {sim_dir}")

    # Jobs: (job, rotation k). Pool mode builds both orientations from the re-assigned maps.
    if args.trial_pool:
        pool_info = choose_trial_pool(data_root, args.trial_pool, sim_dir)
        pool_file, created = load_or_save_pool(out_root, pool_info)
        names = pool_names(args.trial_pool)
        print(f"Trial pool of {pool_info['n_pool']} folders ({'written to' if created else 'matches'} {pool_file}); "
              f"allocation {pool_info['allocation']} ({pool_info['allocation_weight']} weighting of "
              f"{pool_info['column_counts_by_condition']} columns over {pool_info['n_published_maps']} published maps)")
        for c in CONDITION_ORDER:
            if pool_info['pool'].get(c):
                print(f"  {c}: " + ", ".join(str(trial_number(t)) for t in pool_info['pool'][c]))
        print(f"  the pool trials already serve {pool_info['columns_kept']}/{pool_info['columns_total']} published columns "
              f"({100.0 * pool_info['columns_kept'] / max(1, pool_info['columns_total']):.0f} %); the others are re-assigned")
        if pool_info['trials_missing_in_sim_dir']:
            print(f"  {len(pool_info['trials_missing_in_sim_dir'])} trial folder(s) missing in SIM_DIR were not eligible")
        jobs = [(j, PUBLISHED_K) for j in replicate_jobs(data_root, args.regions, args.replicates, names['original_label'],
                                                         names['original_suffix'], pool_info=pool_info,
                                                         pool_map_suffix=names['original_suffix'], out_root=out_root)]
        jobs += [(j, rotation_k) for j in replicate_jobs(data_root, args.regions, args.replicates, names['rotated_label'],
                                                         names['rotated_suffix'], pool_info=pool_info,
                                                         pool_map_suffix=names['original_suffix'], out_root=out_root)]
    else:
        jobs = [(j, rotation_k) for j in replicate_jobs(data_root, args.regions, args.replicates, ROTATED_LABEL,
                                                        ROTATED_SUFFIX, out_root=out_root)]
    if not jobs:
        raise RuntimeError("No placement maps found; nothing to process.")

    # Pending (job, k, placement) triples, grouped by trial folder so each trial is loaded once.
    pending_by_trial, n_existing, n_missing_trials = {}, 0, set()
    for job, k in jobs:
        os.makedirs(job['out_dir'], exist_ok=True)
        for p in job['placements']:
            out_file = path.join(job['out_dir'], column_filename(job['label'], p))
            if path.exists(out_file):
                n_existing += 1
                continue
            if not path.isdir(path.join(sim_dir, p['file_name'])):
                n_missing_trials.add(p['file_name'])
                continue
            pending_by_trial.setdefault(p['file_name'], []).append((job, k, p, out_file))
    n_pending = sum(len(v) for v in pending_by_trial.values())
    print(f"{len(jobs)} replicate(s) x orientation; {n_existing} per-column file(s) already present, {n_pending} to compute "
          f"from {len(pending_by_trial)} trial folder(s)")
    if n_missing_trials:
        print(f"  {len(n_missing_trials)} trial folder(s) missing in SIM_DIR (their columns are skipped): "
              + ", ".join(sorted(n_missing_trials)[:8]) + (" ..." if len(n_missing_trials) > 8 else ""))

    ref_trial = next((p['file_name'] for job, _ in jobs for p in job['placements']
                      if path.isdir(path.join(sim_dir, p['file_name']))), None)
    if ref_trial is None:
        raise FileNotFoundError(f"None of the placed trial folders exist in SIM_DIR: {sim_dir}")
    ctx = LeadFieldContext(leadfield_dir, sim_dir, sorted({k for _, k in jobs}), ref_trial)
    for job, k in jobs:
        job['voxel_mm'] = ctx.voxel_mm
        job['depth_rotation_meta'] = ctx.depth_rotation_metadata(k)
        job['settings'] = {**job['depth_rotation_meta'], **job['placement_meta']}
        for p in job['placements']:
            out_file = path.join(job['out_dir'], column_filename(job['label'], p))
            if path.exists(out_file):
                validate_cached_settings(out_file, job['settings'])

    trials = sorted(pending_by_trial)
    if args.max_trials is not None:
        trials = trials[:args.max_trials]
    n_parallel = max(1, min(int(args.parallel_loads), len(trials))) if trials else 1
    if trials:
        print(f"Reading {len(trials)} trial folder(s), up to {n_parallel} at a time ...")
    t_all = time.perf_counter()
    failed_trials = []
    with ThreadPoolExecutor(max_workers=n_parallel) as pool:
        futures = {i: pool.submit(_load_trial_matrices, sim_dir, trials[i], ctx.seg_cache)
                   for i in range(min(n_parallel, len(trials)))}
        for i_t, trial in enumerate(trials):
            try:
                mats, time_short, t_load = futures.pop(i_t).result()
            except Exception as e:                           # one bad trial must not end the whole run
                mats = None
                print(f"[{i_t + 1}/{len(trials)}] {trial}: FAILED ({type(e).__name__}: {e}); its "
                      f"{len(pending_by_trial[trial])} column(s) are left for a re-run", flush=True)
                failed_trials.append(trial)
            if i_t + n_parallel < len(trials):              # keep n_parallel loads in flight
                futures[i_t + n_parallel] = pool.submit(_load_trial_matrices, sim_dir, trials[i_t + n_parallel], ctx.seg_cache)
            if mats is None:
                continue
            t0 = time.perf_counter()
            for job, k, p, out_file in pending_by_trial[trial]:
                cx, cy = column_voxel_offset(p['x'], p['y'], ctx.voxel_mm)
                voltage, groups = column_voltage(mats, time_short, ctx.seg_cache, ctx.fields64c[k], cx, cy,
                                                 label=f"({job['name']} pt{p['point_number']:03d})")
                with open(out_file, 'wb') as pf:
                    pickle.dump({
                        'voltage': voltage, 'groups': groups,
                        'point_number': p['point_number'], 'condition': p['condition'], 'trial': p['trial'],
                        'grid_x': p['x'], 'grid_y': p['y'], 'centered_grid_x': p['x'], 'centered_grid_y': p['y'],
                        'x_shift': 0.0, 'y_shift': 0.0,
                        **job['settings'],
                        'file_name': p['file_name'],
                        'source_file_name': p.get('source_file_name', p['file_name']),
                    }, pf)
            del mats
            elapsed = time.perf_counter() - t_all
            print(f"[{i_t + 1}/{len(trials)}] {trial}: {len(pending_by_trial[trial])} column(s) in "
                  f"{time.perf_counter() - t0:.1f} s (trial load {t_load / 60:.1f} min); elapsed {elapsed / 60:.1f} min, "
                  f"projected total {elapsed / (i_t + 1) * len(trials) / 60:.1f} min")
    print(f"Per-column computation finished in {(time.perf_counter() - t_all) / 60:.1f} min")
    if failed_trials:
        print(f"{len(failed_trials)} trial folder(s) failed to load: " + ", ".join(failed_trials)
              + "; re-run the same command to retry them (existing per-column files are reused).")

    complete = 0
    for job, _ in jobs:
        complete += int(write_superposed(job))
    print(f"{complete}/{len(jobs)} replicate(s) x orientation complete.")
    if complete < len(jobs):
        print("Re-run without --max-trials (or with the missing trial folders) to finish the remaining replicates.")
    elif args.trial_pool:
        print(f"Next: analyze --trial-pool {args.trial_pool} (same --data-root" +
              (" and --out-root)" if out_root != data_root else ")"))


def stage_validate(args):
    """Recompute columns of a published Uprobe replicate with k = 1 and compare with the stored files."""
    data_root, sim_dir = args.data_root, args.sim_dir
    leadfield_dir = args.leadfield_dir or data_root
    jobs = replicate_jobs(data_root, args.regions, args.replicates, ORIGINAL_LABEL, ORIGINAL_SUFFIX)
    jobs = [j for j in jobs if path.isdir(j['out_dir'])]
    if not jobs:
        raise RuntimeError("No published Uprobe replicate found to validate against.")
    job = jobs[0]
    # Pick the first n columns whose trial folders exist, preferring columns that share a trial.
    chosen = [p for p in job['placements'] if path.isdir(path.join(sim_dir, p['file_name']))
              and path.exists(path.join(job['out_dir'], column_filename(ORIGINAL_LABEL, p)))]
    if not chosen:
        raise FileNotFoundError("No stored column has an available trial folder in SIM_DIR.")
    by_trial = {}
    for p in chosen:
        by_trial.setdefault(p['file_name'], []).append(p)
    trial, cols = max(by_trial.items(), key=lambda kv: len(kv[1]))
    cols = cols[:args.n_columns]
    print(f"Validating {len(cols)} column(s) of {job['name']} (trial {trial}) against the stored files")
    ctx = LeadFieldContext(leadfield_dir, sim_dir, [PUBLISHED_K], trial)
    currents = load_trial_currents(path.join(sim_dir, trial))
    mats, time_short = trial_segment_matrices(currents, ctx.seg_cache)
    del currents
    worst = 0.0
    for p in cols:
        cx, cy = column_voxel_offset(p['x'], p['y'], ctx.voxel_mm)
        v, groups = column_voltage(mats, time_short, ctx.seg_cache, ctx.fields64c[PUBLISHED_K], cx, cy)
        with open(path.join(job['out_dir'], column_filename(ORIGINAL_LABEL, p)), 'rb') as fh:
            stored = pickle.load(fh)
        sv = np.asarray(stored['voltage'])
        if sv.shape != v.shape:
            raise RuntimeError(f"Shape mismatch for pt{p['point_number']:03d}: stored {sv.shape}, recomputed {v.shape}")
        if list(map(str, stored['groups'])) != list(map(str, groups)):
            raise RuntimeError(f"Group order differs for pt{p['point_number']:03d}")
        diff = float(np.max(np.abs(sv.astype(np.float64) - v.astype(np.float64))))
        rel = diff / (float(np.max(np.abs(sv))) + 1e-30)
        worst = max(worst, rel)
        print(f"  pt{p['point_number']:03d} ({p['condition']}, x={p['x']:+.1f}, y={p['y']:+.1f}): "
              f"max |diff| {diff:.3e} uV (relative {rel:.2e}); identical: {np.array_equal(sv, v)}")
    tol = 1e-5
    if worst > tol:
        print(f"VALIDATION FAILED: worst relative difference {worst:.2e} > {tol:g}")
        sys.exit(1)
    print(f"Validation passed: worst relative difference {worst:.2e}")


# =====================================================================================================
# Section 4: analyze stage - helpers
# =====================================================================================================

STIM_ONSET_MS = float(SETTINGS["stim_onset_ms"])
WINDOW_MS = tuple(SETTINGS["post_stim_window_ms"])
NA_TEXT = "not computable (needs >=2 replicates per Region)"


def device_depth_range(dev):
    s = SETTINGS["device_depth_mm"][dev]
    return float(s["top"]) + float(s["shift"]), float(s["bottom"]) + float(s["shift"])


UPROBE_DEPTH_MIN, UPROBE_DEPTH_MAX = device_depth_range("Uprobe")
UPROBE_PITCH_MM = (UPROBE_DEPTH_MAX - UPROBE_DEPTH_MIN) / (N_UPROBE_CONTACTS - 1)
UPROBE_CONTACT_DEPTH_MM = UPROBE_DEPTH_MAX - UPROBE_PITCH_MM * np.arange(N_UPROBE_CONTACTS)  # index 0 deepest (grid convention)


def time_axis_ms(n_time, fs):
    return np.arange(int(n_time)) * (1000.0 / fs) - STIM_ONSET_MS


def window_indices(fs, n_time, window_ms=WINDOW_MS):
    s = max(0, int(np.floor((window_ms[0] + STIM_ONSET_MS) / 1000.0 * fs)))
    e = min(int(n_time), int(np.ceil((window_ms[1] + STIM_ONSET_MS) / 1000.0 * fs)))
    if e <= s:
        raise ValueError(f"Empty response window {window_ms} for {n_time} samples at {fs} Hz")
    return s, e


def common_average_reference(sig):
    return sig - np.mean(sig, axis=-1, keepdims=True)


def band_filter(sig_2d, fs, spec):
    """4th-order zero-phase Butterworth along time; CAR or rectification per the band spec."""
    nyq = 0.5 * float(fs)
    if spec["kind"] == "hp":
        sos = butter(4, spec["lo"] / nyq, btype="highpass", output="sos")
        return np.abs(sosfiltfilt(sos, np.asarray(sig_2d, dtype=np.float64), axis=0))
    sos = butter(4, [spec["lo"] / nyq, min(spec["hi"] / nyq, 0.9999)], btype="bandpass", output="sos")
    out = sosfiltfilt(sos, np.asarray(sig_2d, dtype=np.float64), axis=0)
    return common_average_reference(out) if spec["car"] else out


def compute_csd(lfp_2d):
    """Negated second difference along the contact axis (unnormalised); NaN at both ends."""
    lfp_2d = np.asarray(lfp_2d, dtype=np.float64)
    csd = np.full(lfp_2d.shape, np.nan)
    if lfp_2d.shape[1] >= 3:
        csd[:, 1:-1] = -(lfp_2d[:, :-2] - 2.0 * lfp_2d[:, 1:-1] + lfp_2d[:, 2:])
    return csd


def window_rms_per_channel(sig_2d, s, e):
    return np.sqrt(np.mean(np.asarray(sig_2d[s:e], dtype=np.float64) ** 2, axis=0))


def cosine_distance_matrix(X):
    Xn = X / np.clip(np.linalg.norm(X, axis=1, keepdims=True), 1e-12, None)
    return 1.0 - np.clip(Xn @ Xn.T, -1.0, 1.0)


def cosine_similarity(a, b):
    a = np.asarray(a, dtype=float); b = np.asarray(b, dtype=float)
    d = float(np.linalg.norm(a) * np.linalg.norm(b))
    return float(np.dot(a, b) / d) if d > 0 else np.nan


def within_between(D, labels):
    iu = np.triu_indices(len(labels), 1)
    same = labels[iu[0]] == labels[iu[1]]
    within = float(np.mean(D[iu][same])) if same.any() else np.nan
    between = float(np.mean(D[iu][~same])) if (~same).any() else np.nan
    return within, between


def sd1(x):
    x = np.asarray(x, dtype=float)
    return float(np.std(x, ddof=1)) if x.size >= 2 else np.nan


def ratio(a, b):
    return float(a / b) if np.isfinite(a) and np.isfinite(b) and b > 0 else np.nan


def fmt(v, spec, unit=""):
    try:
        return format(v, spec) + unit if np.isfinite(v) else NA_TEXT
    except TypeError:
        return str(v)


def load_pickle(f):
    with open(f, 'rb') as fh:
        return pickle.load(fh)


# =====================================================================================================
# Section 5: analyze stage
# =====================================================================================================

def stage_analyze(args):
    from sklearn.metrics import silhouette_score
    from sklearn.manifold import MDS

    data_root = args.data_root
    out_root = args.out_root or data_root
    pool_info = None
    if args.trial_pool:
        names = pool_names(args.trial_pool)
        original_suffix, original_label = names['original_suffix'], names['original_label']
        rotated_suffix, rotated_label = names['rotated_suffix'], names['rotated_label']
        pool_tag = f"_p{int(args.trial_pool)}"
        pf = pool_record_file(out_root, args.trial_pool)
        if not path.exists(pf) and out_root != data_root:
            pf = pool_record_file(data_root, args.trial_pool)
        if path.exists(pf):
            with open(pf, 'r', encoding='utf-8') as fh:
                pool_info = json.load(fh)
    else:
        original_suffix, original_label = args.original_suffix, args.original_label
        rotated_suffix, rotated_label = args.rotated_suffix, args.rotated_label
        pool_tag = ""
    # The published full-pool Uprobe replicates are a reference set whenever the compared sets are not them.
    use_published_reference = original_suffix != ORIGINAL_SUFFIX
    out_dir = args.out_dir or path.join(out_root, "results", "uprobe_rotation" + pool_tag)
    fig_dir, table_dir = path.join(out_dir, "figures"), path.join(out_dir, "tables")
    for d in (out_dir, fig_dir, table_dir):
        os.makedirs(d, exist_ok=True)
    FIG_DPI = int(SETTINGS["figure_dpi"])
    N_PERM = int(SETTINGS["n_label_permutations"])
    rng = np.random.default_rng(int(SETTINGS["rng_seed"]))
    TABLES, NUMBERS = {}, []

    def register(name, df):
        TABLES[name] = df
        return df

    def report(key, value, sentence):
        NUMBERS.append(dict(key=key, value=value, sentence=sentence))
        print(f"[{key}] {sentence}")

    def save_fig(fig, stem):
        kw = dict(dpi=FIG_DPI, bbox_inches="tight", facecolor="white", edgecolor="none", transparent=False)
        fig.savefig(path.join(fig_dir, f"{stem}.png"), **kw)
        fig.savefig(path.join(fig_dir, f"{stem}.pdf"), **kw)
        plt.close(fig)
        print(f"saved figures/{stem}.png and .pdf")

    # ---- 5a: replicate discovery and pairing -------------------------------------------------------
    def find_replicates(suffix, label, roots):
        """Replicate folders region{R}_rep{N}{suffix} holding the superposed file of `label`; the first
        root in `roots` that holds a folder name wins."""
        rows, seen = [], set()
        for root in roots:
            if not path.isdir(root):
                continue
            for name in sorted(os.listdir(root)):
                m = re.fullmatch(r"region(\d+)_rep(\d+)" + re.escape(suffix), name)
                if not m or name in seen or not path.isdir(path.join(root, name)):
                    continue
                sup = path.join(root, name, f"{label}-{name}-superposed.pkl")
                meta = path.join(root, name, "metadata.pkl")
                if not (path.isfile(sup) and path.isfile(meta)):
                    print(f"  skipping {path.join(root, name)}: superposed pkl or metadata.pkl missing")
                    continue
                seen.add(name)
                rows.append(dict(replicate=name, region=f"Region {int(m.group(1))}", region_num=int(m.group(1)),
                                 rep_num=int(m.group(2)), base=f"region{m.group(1)}_rep{m.group(2)}",
                                 superposed_file=sup, metadata_file=meta))
        return pd.DataFrame(rows, columns=["replicate", "region", "region_num", "rep_num", "base",
                                           "superposed_file", "metadata_file"])

    compared_roots = [out_root] if out_root == data_root else [out_root, data_root]
    orig = find_replicates(original_suffix, original_label, compared_roots)
    rot = find_replicates(rotated_suffix, rotated_label, compared_roots)
    disc = find_replicates("", DISC_LABEL, [data_root])
    pub = find_replicates(ORIGINAL_SUFFIX, ORIGINAL_LABEL, [data_root]) if use_published_reference else pd.DataFrame()
    if orig.empty or rot.empty:
        raise RuntimeError(f"Need both published-orientation ({original_suffix}) and rotated ({rotated_suffix}) Uprobe "
                           f"replicates in {' or '.join(compared_roots)}; found {len(orig)} and {len(rot)}.")
    pairs = orig.merge(rot, on=["base", "region", "region_num", "rep_num"], suffixes=("_orig", "_rot"))
    pairs = pairs[pairs.region.isin(REGION_ORDER)].sort_values(["region_num", "rep_num"]).reset_index(drop=True)
    if pairs.empty:
        raise RuntimeError("No Region/replicate has both orientations.")
    n_per_region = {r: int((pairs.region == r).sum()) for r in REGION_ORDER}
    if any(v == 0 for v in n_per_region.values()):
        raise RuntimeError(f"Every Region needs at least one paired replicate; found {n_per_region}.")
    enough = all(v >= 2 for v in n_per_region.values())
    print("Paired replicates: " + ", ".join(f"{R_SHORT[r]} {n}" for r, n in n_per_region.items()))
    unpaired = sorted(set(orig.base) ^ set(rot.base))
    if unpaired:
        print(f"  unpaired (one orientation only), ignored: {', '.join(unpaired)}")
    disc = disc[disc.region.isin(REGION_ORDER)].sort_values(["region_num", "rep_num"]).reset_index(drop=True)
    have_disc = not disc.empty and all((disc.region == r).any() for r in REGION_ORDER)
    print(f"DiSc reference replicates: {len(disc)}" + ("" if have_disc else " (incomplete; DiSc reference omitted)"))
    have_pub = False
    if use_published_reference:
        pub = pub[pub.region.isin(REGION_ORDER)].sort_values(["region_num", "rep_num"]).reset_index(drop=True)
        have_pub = not pub.empty and all((pub.region == r).any() for r in REGION_ORDER)
        print(f"Published full-pool Uprobe reference replicates: {len(pub)}"
              + ("" if have_pub else " (incomplete; reference omitted)"))

    ORIENTS = ["original", "rotated"]
    ORIENT_LABEL = {"original": f"{original_label} (published orientation)", "rotated": f"{rotated_label} (rotated 90 deg)"}
    if pool_info is not None:
        print(f"Trial pool of {pool_info['n_pool']}: allocation {pool_info['allocation']}")
    META = {}
    pairing_rows = []
    for r in pairs.itertuples():
        mo, mr = load_pickle(r.metadata_file_orig), load_pickle(r.metadata_file_rot)
        META[("original", r.base)], META[("rotated", r.base)] = mo, mr
        po = [(round(p["x"], 6), round(p["y"], 6), p["file_name"]) for p in mo["column_placements"]]
        pr = [(round(p["x"], 6), round(p["y"], 6), p["file_name"]) for p in mr["column_placements"]]
        same = po == pr
        pairing_rows.append(dict(region=r.region, base=r.base, replicate_original=r.replicate_orig,
                                 replicate_rotated=r.replicate_rot, n_columns_original=len(po),
                                 n_columns_rotated=len(pr), identical_placements=same,
                                 rotation_k_original=mo.get("LF_voltage_xy_rotation_k", np.nan),
                                 rotation_k_rotated=mr.get("LF_voltage_xy_rotation_k", np.nan),
                                 rotated_facing_map_frame=mr.get("contact_facing_map_frame", "")))
        if not same:
            raise RuntimeError(f"{r.replicate_orig} and {r.replicate_rot} do not hold the same source columns.")
    pairing_df = register("paired_replicates", pd.DataFrame(pairing_rows))
    k_rot = pairing_df.rotation_k_rotated.dropna().unique()
    fd_orig = facing_description(int(pairing_df.rotation_k_original.dropna().iloc[0]) if pairing_df.rotation_k_original.notna().any() else PUBLISHED_K)
    fd_rot = facing_description(int(k_rot[0])) if len(k_rot) == 1 and np.isfinite(k_rot[0]) else None
    if fd_rot is None:
        print("  rotated replicates do not record a single rotation k; facing direction unknown")
    else:
        print(f"Published Uprobe face: {fd_orig['facing_map_frame']} (map frame). Rotated face: "
              f"{fd_rot['facing_map_frame']} (map frame), towards {fd_rot['faces_region']}.")
    print(f"Depth convention (as the LFP/CSD grids): contact 0 deepest at {UPROBE_DEPTH_MAX:+.2f} mm, contact "
          f"{N_UPROBE_CONTACTS - 1} at {UPROBE_DEPTH_MIN:+.2f} mm, pitch {UPROBE_PITCH_MM:.3f} mm")

    # ---- 5b: single pass over the paired replicates --------------------------------------------
    CONTACT_RMS = {}      # (band, orient, base) -> per-contact RMS (CSD: per-contact RMS of |CSD|, raw units)
    LFP_TRACE = {}        # (orient, base) -> across-contact LFP RMS time course (medoid basis)
    metric_rows = []
    for r in pairs.itertuples():
        for orient, sup in (("original", r.superposed_file_orig), ("rotated", r.superposed_file_rot)):
            meta = META[(orient, r.base)]
            voltage = np.asarray(load_pickle(sup), dtype=np.float64)
            fs = float(meta.get("sampling_rate", SIM_SAMPLING_RATE_HZ))
            n_time, _, n_elec = voltage.shape
            if n_elec != N_UPROBE_CONTACTS:
                raise RuntimeError(f"{sup}: {n_elec} electrodes, expected {N_UPROBE_CONTACTS}")
            s, e = window_indices(fs, n_time)
            raw = voltage.sum(axis=1)
            del voltage
            sig = {b: band_filter(raw, fs, spec) for b, spec in BANDS.items()}
            for b in BANDS:
                CONTACT_RMS[(b, orient, r.base)] = window_rms_per_channel(sig[b], s, e)
            csd = compute_csd(sig["LFP"])[s:e]
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", RuntimeWarning)
                CONTACT_RMS[("CSD", orient, r.base)] = np.sqrt(np.nanmean(csd ** 2, axis=0))
            LFP_TRACE[(orient, r.base)] = np.sqrt(np.mean(sig["LFP"][s:e] ** 2, axis=1))
            metric_rows.append(dict(orientation=orient, region=r.region, base=r.base,
                                    lfp_gain_uV=float(np.linalg.norm(CONTACT_RMS[("LFP", orient, r.base)]))))
            del raw, sig
        print(f"  processed {r.base} (both orientations)")
    metrics_df = register("replicate_metrics", pd.DataFrame(metric_rows))

    DISC_LFP = {}
    if have_disc:
        for r in disc.itertuples():
            meta = load_pickle(r.metadata_file)
            voltage = np.asarray(load_pickle(r.superposed_file), dtype=np.float64)
            fs = float(meta.get("sampling_rate", SIM_SAMPLING_RATE_HZ))
            s, e = window_indices(fs, voltage.shape[0])
            raw = voltage.sum(axis=1)
            del voltage
            DISC_LFP[r.replicate] = window_rms_per_channel(band_filter(raw, fs, BANDS["LFP"]), s, e)
            del raw
        print(f"  processed {len(DISC_LFP)} DiSc replicate(s) (LFP per-contact amplitude only)")

    PUB_LFP = {}
    if have_pub:
        for r in pub.itertuples():
            meta = load_pickle(r.metadata_file)
            voltage = np.asarray(load_pickle(r.superposed_file), dtype=np.float64)
            fs = float(meta.get("sampling_rate", SIM_SAMPLING_RATE_HZ))
            s, e = window_indices(fs, voltage.shape[0])
            raw = voltage.sum(axis=1)
            del voltage
            PUB_LFP[r.base] = window_rms_per_channel(band_filter(raw, fs, BANDS["LFP"]), s, e)
            del raw
        print(f"  processed {len(PUB_LFP)} published full-pool Uprobe replicate(s) (LFP per-contact amplitude only)")
        # Pool fidelity: the published-orientation pool replicate against the published replicate of the same base.
        fid_rows = []
        for r in pairs.itertuples():
            if r.base not in PUB_LFP:
                continue
            ref = PUB_LFP[r.base]
            for orient in ORIENTS:
                v = CONTACT_RMS[("LFP", orient, r.base)]
                fid_rows.append(dict(region=r.region, base=r.base, orientation=orient,
                                     cosine_similarity_to_published=cosine_similarity(v, ref),
                                     gain_ratio_to_published=ratio(float(np.linalg.norm(v)), float(np.linalg.norm(ref))),
                                     n_columns_remapped=META[(orient, r.base)].get("n_columns_remapped", np.nan)))
        if fid_rows:
            fid_df = register("pool_fidelity", pd.DataFrame(fid_rows))
            print(fid_df.round(4).to_string(index=False))
            for orient in ORIENTS:
                f_ = fid_df[fid_df.orientation == orient]
                report(f"pool_fidelity_{orient}_cosine", float(f_.cosine_similarity_to_published.mean()),
                       f"{ORIENT_LABEL[orient]} vs the published full-pool Uprobe of the same replicate: per-contact LFP "
                       f"pattern cosine similarity {f_.cosine_similarity_to_published.mean():.3f} "
                       f"(min {f_.cosine_similarity_to_published.min():.3f}), gain ratio "
                       f"{f_.gain_ratio_to_published.mean():.2f} (range {f_.gain_ratio_to_published.min():.2f}-"
                       f"{f_.gain_ratio_to_published.max():.2f}), n = {len(f_)}.")

    # Long table of per-contact amplitudes (comparable units: CSD in uV/mm^2).
    rows = []
    for (b, orient, base), v in CONTACT_RMS.items():
        region = pairs[pairs.base == base].region.iloc[0]
        comparable = v / UPROBE_PITCH_MM ** 2 if b == "CSD" else v
        rows += [dict(orientation=orient, region=region, base=base, band=b, contact=i,
                      depth_mm=float(UPROBE_CONTACT_DEPTH_MM[i]), value=float(x), value_comparable=float(c),
                      unit="uV/mm2" if b == "CSD" else "uV")
                 for i, (x, c) in enumerate(zip(v, comparable))]
    contact_df = register("contact_amplitudes", pd.DataFrame(rows))

    # ---- 5c: representative (medoid) replicate per Region, from the published orientation -------
    med_rows = []
    for region in REGION_ORDER:
        bases = pairs[pairs.region == region].base.tolist()
        if len(bases) == 1:
            best, score = bases[0], np.nan
        else:
            scored = [(float(np.mean([cosine_similarity(LFP_TRACE[("original", b)], LFP_TRACE[("original", o)])
                                      for o in bases if o != b])), b) for b in bases]
            score, best = max(scored, key=lambda t: (t[0], t[1]))
        med_rows.append(dict(region=region, representative_base=best, n_replicates=len(bases),
                             mean_cosine_similarity_to_siblings=score,
                             basis="published Uprobe across-contact LFP RMS time course"))
    medoid_df = register("representative_replicates", pd.DataFrame(med_rows))
    MEDOID = dict(zip(medoid_df.region, medoid_df.representative_base))
    print(medoid_df.to_string(index=False))

    # ---- Figure 1: layouts with both contact-face directions -----------------------------------
    def face_angle_deg(map_dir):
        return {"+x": 0.0, "+y": 90.0, "-x": 180.0, "-y": 270.0}[map_dir]

    fig, axes = plt.subplots(1, 3, figsize=(15.0, 5.4), sharex=True, sharey=True)
    for ax, region in zip(axes, REGION_ORDER):
        base = pairs[pairs.region == region].sort_values("rep_num").base.iloc[0]
        meta = META[("original", base)]
        r_min = float(meta.get("exclusion_radius_mm", meta.get("r_min", UPROBE_PRESET["exclusion_radius_mm"])))
        r_max = float(meta.get("r_max", R_MAX_MM))
        r_probe = float(meta.get("r_probe", UPROBE_PRESET["r_probe"]))
        ocx, ocy = float(meta.get("outer_boundary_center_x_mm", 0.0)), float(meta.get("outer_boundary_center_y_mm", 0.0))
        ax.add_patch(plt.Circle((ocx, ocy), r_max, fill=False, ls="-", color="#555555", lw=0.8, alpha=0.45))
        ax.add_patch(plt.Circle((0, 0), r_min, fill=False, ls="--", color="#555555", lw=0.8, alpha=0.4))
        for p in meta["column_placements"]:
            ax.add_patch(plt.Circle((p["x"], p["y"]), 0.1, facecolor=CONDITION_COLORS[p["condition"]],
                                    edgecolor="#222222", linewidth=0.5, alpha=0.85, zorder=1))
        ax.add_patch(plt.Circle((0, 0), r_probe, facecolor="#dddddd", edgecolor="black", lw=1.2, zorder=3))
        for orient, fd in (("original", fd_orig), ("rotated", fd_rot)):
            if fd is None:
                continue
            a = face_angle_deg(fd["facing_map_frame"])
            ax.add_patch(Wedge((0, 0), r_probe, a - 40, a + 40, width=0.09, facecolor=ORIENT_COLOR[orient],
                               edgecolor="none", zorder=4))
            dx, dy = 0.55 * np.cos(np.deg2rad(a)), 0.55 * np.sin(np.deg2rad(a))
            ax.annotate("", xy=(dx, dy), xytext=(0.0, 0.0),
                        arrowprops=dict(arrowstyle="-|>", color=ORIENT_COLOR[orient], lw=2.0,
                                        ls=ORIENT_LS[orient], shrinkA=0, shrinkB=0), zorder=5)
        lim = r_max + 0.3
        ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim); ax.set_aspect("equal")
        xc = float(meta.get("x_region_center", REGION_X_CENTERS_MM[int(region[-1])]))
        ax.set_title(f"{region} (centre x = {xc:+.1f} mm)")
        ax.set_xlabel("x (mm)")
        ax.text(0.02, 0.98, f"{len(meta['column_placements'])} source columns", transform=ax.transAxes,
                fontsize=8, va="top")
    axes[0].set_ylabel("y (mm)")
    handles = [Line2D([0], [0], marker="o", ls="", mfc=CONDITION_COLORS[c], mec="#222222", mew=0.5, markersize=8,
                      label=CONDITION_LABEL[c]) for c in CONDITION_ORDER]
    for orient, fd in (("original", fd_orig), ("rotated", fd_rot)):
        if fd is not None:
            handles.append(Line2D([0], [0], color=ORIENT_COLOR[orient], lw=2.0, ls=ORIENT_LS[orient],
                                  label=f"{ORIENT_LABEL[orient]}: contact face {fd['facing_map_frame']}"))
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=9, bbox_to_anchor=(0.5, -0.02))
    fig.suptitle("Uprobe source-column layouts (top-down view) with the contact-face direction of both orientations",
                 fontsize=13)
    fig.tight_layout(rect=[0, 0.08, 1, 0.95])
    save_fig(fig, "uprobe_rotation_layouts")

    # ---- Figure 2: LFP/CSD grid, published beside rotated, representative replicate -----------
    panels = []
    for region in REGION_ORDER:
        base = MEDOID[region]
        row = pairs[pairs.base == base].iloc[0]
        per_orient = {}
        for orient, sup in (("original", row.superposed_file_orig), ("rotated", row.superposed_file_rot)):
            voltage = np.asarray(load_pickle(sup), dtype=np.float64)
            fs = float(META[(orient, base)].get("sampling_rate", SIM_SAMPLING_RATE_HZ))
            s, e = window_indices(fs, voltage.shape[0])
            lfp = band_filter(voltage.sum(axis=1), fs, BANDS["LFP"])[s:e]
            t = time_axis_ms(voltage.shape[0], fs)[s:e]
            per_orient[orient] = (lfp, compute_csd(lfp))
            del voltage
        panels.append((region, base, per_orient, t))

    TRACE_ROWS = 1.2
    lfp_all = np.concatenate([po[o][0].ravel() for _, _, po, _ in panels for o in ORIENTS])
    lfp_scale = float(np.nanpercentile(np.abs(lfp_all), 99)) or 1.0
    csd_all = np.concatenate([po[o][1][np.isfinite(po[o][1])] for _, _, po, _ in panels for o in ORIENTS])
    vmax = float(np.nanpercentile(np.abs(csd_all), 99)) if csd_all.size else 1.0
    n_ch = N_UPROBE_CONTACTS
    fig = plt.figure(figsize=(7.4, 4.4 * len(panels)))
    gs = fig.add_gridspec(len(panels), 2, left=0.14, right=0.84, bottom=0.06, top=0.91, hspace=0.12, wspace=0.08)
    axes, im = [], None
    for ri, (region, base, po, t) in enumerate(panels):
        for ci, orient in enumerate(ORIENTS):
            lf, cs = po[orient]
            ax = fig.add_subplot(gs[ri, ci])
            ax.set_box_aspect(2.45)
            im = ax.imshow(cs.T, aspect="auto", origin="lower", cmap="RdBu_r", vmin=-vmax, vmax=vmax,
                           extent=[t[0], t[-1], -0.5, n_ch - 0.5], zorder=0)
            for k in range(n_ch):
                ax.axhline(k, color="white", lw=0.35, alpha=0.28, zorder=1)
                ax.plot(t, lf[:, k] / lfp_scale * TRACE_ROWS + k, lw=0.65, color="black", alpha=0.86, zorder=2)
            ax.set_ylim(-0.5, n_ch - 0.5); ax.set_xlim(t[0], t[-1]); ax.set_yticks([])
            for _, lo, hi in CORTICAL_LAYERS_MM:
                for bnd in (lo, hi):
                    yb = (UPROBE_DEPTH_MAX - bnd) / (UPROBE_DEPTH_MAX - UPROBE_DEPTH_MIN) * n_ch - 0.5
                    if -0.5 <= yb <= n_ch - 0.5:
                        ax.axhline(yb, color="#444444", ls=":", lw=0.75, alpha=0.9, zorder=10)
            if ci == 0:
                ax.set_ylabel(f"{region}\n{base}", fontsize=9, labelpad=40)
                for name, lo, hi in CORTICAL_LAYERS_MM:
                    yl = (UPROBE_DEPTH_MAX - 0.5 * (lo + hi)) / (UPROBE_DEPTH_MAX - UPROBE_DEPTH_MIN) * n_ch - 0.5
                    if -0.5 <= yl <= n_ch - 0.5:
                        ax.text(-0.16, yl, name, transform=ax.get_yaxis_transform(), ha="center", va="center",
                                fontsize=7, clip_on=False)
            if ri == 0:
                ax.set_title(ORIENT_LABEL[orient] + (f"\nface {fd_rot['facing_map_frame']} (map frame)" if orient == "rotated" and fd_rot
                                                     else f"\nface {fd_orig['facing_map_frame']} (map frame)"),
                             fontsize=9, color=ORIENT_COLOR[orient])
            ax.tick_params(axis="x", labelbottom=(ri == len(panels) - 1))
            if ri == len(panels) - 1:
                ax.set_xlabel("Time (ms)")
            axes.append(ax)
    cb = fig.colorbar(im, ax=axes, shrink=0.7, pad=0.02)
    cb.set_label("CSD (a.u.)", rotation=270, labelpad=16)
    opts = np.array([1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000], dtype=float)
    bar_uv = float(opts[np.argmin(np.abs(opts - lfp_scale))])
    fig.canvas.draw()
    ref = axes[-1]; pos, cpos = ref.get_position(), cb.ax.get_position()
    h = pos.height * (bar_uv / lfp_scale * TRACE_ROWS) / n_ch
    bx = cpos.x0 + cpos.width / 2.0; y0 = max(0.015, cpos.y0 - 0.06); y1 = y0 + h
    fig.lines.append(Line2D([bx, bx], [y0, y1], transform=fig.transFigure, color="black", lw=2.4, clip_on=False))
    fig.text(bx + 0.012, (y0 + y1) / 2, f"{bar_uv:g} uV", ha="left", va="center", fontsize=8)
    fig.suptitle("Uprobe, published vs rotated: CSD with overlaid LFP, representative replicate per Region, 0-100 ms",
                 fontsize=11)
    save_fig(fig, "uprobe_rotation_lfp_csd_grid")
    print(f"LFP trace scale (99th pct |LFP|) {lfp_scale:,.0f} uV, scale bar {bar_uv:g} uV; CSD colour limit +/-{vmax:,.1f} a.u.")

    # ---- Figure 3: depth profiles per band, both orientations ---------------------------------
    def band_matrix(band, orient, region):
        bases = pairs[pairs.region == region].base.tolist()
        X = np.vstack([CONTACT_RMS[(band, orient, b)] for b in bases])
        return X / UPROBE_PITCH_MM ** 2 if band == "CSD" else X

    prof_rows = []
    fig, axes = plt.subplots(len(BAND_ORDER), 3, figsize=(12.0, 3.6 * len(BAND_ORDER)), sharey=True)
    for bi, band in enumerate(BAND_ORDER):
        xmax = 0.0
        for ci, region in enumerate(REGION_ORDER):
            ax = axes[bi, ci]
            for orient in ORIENTS:
                X = band_matrix(band, orient, region)
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore", RuntimeWarning)
                    m = np.nanmean(X, axis=0)
                    sd = np.nanstd(X, axis=0, ddof=1) if X.shape[0] >= 2 else np.zeros(X.shape[1])
                ok = np.isfinite(m)
                ax.plot(m[ok], UPROBE_CONTACT_DEPTH_MM[ok], color=ORIENT_COLOR[orient], ls=ORIENT_LS[orient], lw=2.0,
                        label=ORIENT_LABEL[orient])
                ax.fill_betweenx(UPROBE_CONTACT_DEPTH_MM[ok], (m - sd)[ok], (m + sd)[ok], color=ORIENT_COLOR[orient],
                                 alpha=0.18, lw=0)
                xmax = max(xmax, float(np.nanmax(m + sd)))
                prof_rows += [dict(band=band, region=region, orientation=orient, contact=i,
                                   depth_mm=float(UPROBE_CONTACT_DEPTH_MM[i]), mean=float(mm), sd=float(ss),
                                   n=int(X.shape[0]), unit="uV/mm2" if band == "CSD" else "uV")
                               for i, (mm, ss) in enumerate(zip(m, sd))]
            for _, lo, hi in CORTICAL_LAYERS_MM:
                ax.axhline(lo, color="#444444", ls=":", lw=0.6, alpha=0.6)
            ax.axhline(CORTICAL_LAYERS_MM[-1][2], color="#444444", ls=":", lw=0.6, alpha=0.6)
            if ci == 0:
                for name, lo, hi in CORTICAL_LAYERS_MM:
                    ax.text(0.99, 0.5 * (lo + hi), name, transform=ax.get_yaxis_transform(), ha="right",
                            va="center", fontsize=7, color="#444444")
                ax.set_ylabel("Depth (mm)")
            if bi == 0:
                ax.set_title(region)
            ax.set_xlabel(f"{BAND_LABEL[band]} ({BAND_UNIT[band]})", fontsize=9)
            ax.grid(True, alpha=0.2)
        for ci in range(3):
            axes[bi, ci].set_xlim(0, xmax * 1.08 if xmax > 0 else 1.0)
    axes[0, 0].set_ylim(UPROBE_DEPTH_MAX + 0.1, UPROBE_DEPTH_MIN - 0.1)      # depth increases downwards
    fig.legend(handles=[Line2D([0], [0], color=ORIENT_COLOR[o], ls=ORIENT_LS[o], lw=2.0, label=ORIENT_LABEL[o])
                        for o in ORIENTS], loc="lower center", ncol=2, fontsize=9, bbox_to_anchor=(0.5, -0.005))
    fig.suptitle("Uprobe response amplitude against depth, 0-100 ms (mean +/- SD over replicates)", fontsize=13)
    fig.tight_layout(rect=[0.02, 0.03, 1, 0.96])
    save_fig(fig, "uprobe_rotation_depth_profiles")
    register("depth_profiles", pd.DataFrame(prof_rows))

    # ---- Figure 4: rotated / published amplitude ratio (paired per replicate) ------------------
    ratio_rows, gain_rows = [], []
    for r in pairs.itertuples():
        for band in BAND_ORDER:
            a, b = CONTACT_RMS[(band, "rotated", r.base)], CONTACT_RMS[(band, "original", r.base)]
            rr = np.where((b > 0) & np.isfinite(a) & np.isfinite(b), a / np.where(b > 0, b, np.nan), np.nan)
            ratio_rows += [dict(band=band, region=r.region, base=r.base, contact=i,
                                depth_mm=float(UPROBE_CONTACT_DEPTH_MM[i]), ratio_rotated_over_original=float(x))
                           for i, x in enumerate(rr)]
            ok = np.isfinite(a) & np.isfinite(b)
            gain_rows.append(dict(band=band, region=r.region, base=r.base,
                                  gain_original=float(np.linalg.norm(b[ok])), gain_rotated=float(np.linalg.norm(a[ok])),
                                  gain_ratio_rotated_over_original=ratio(float(np.linalg.norm(a[ok])), float(np.linalg.norm(b[ok])))))
    ratio_df = register("contact_amplitude_ratio", pd.DataFrame(ratio_rows))
    gain_df = register("gain_ratio", pd.DataFrame(gain_rows))

    fig, axes = plt.subplots(2, len(BAND_ORDER), figsize=(4.0 * len(BAND_ORDER), 8.4),
                             gridspec_kw=dict(height_ratios=[2.2, 1.0]))
    for bi, band in enumerate(BAND_ORDER):
        ax = axes[0, bi]
        for region in REGION_ORDER:
            sub = ratio_df[(ratio_df.band == band) & (ratio_df.region == region)]
            M = sub.pivot(index="base", columns="contact", values="ratio_rotated_over_original").to_numpy()
            with warnings.catch_warnings():              # the CSD end contacts are all-NaN columns
                warnings.simplefilter("ignore", RuntimeWarning)
                m = np.nanmean(M, axis=0)
                sd = np.nanstd(M, axis=0, ddof=1) if M.shape[0] >= 2 else np.zeros(M.shape[1])
            ok = np.isfinite(m)
            ax.plot(m[ok], UPROBE_CONTACT_DEPTH_MM[ok], color=REGION_COLOR[region], lw=2.0, label=region)
            ax.fill_betweenx(UPROBE_CONTACT_DEPTH_MM[ok], (m - sd)[ok], (m + sd)[ok], color=REGION_COLOR[region],
                             alpha=0.2, lw=0)
        ax.axvline(1.0, color="black", lw=0.8, ls="--")
        ax.set_xscale("log", base=2)
        ax.set_ylim(UPROBE_DEPTH_MAX + 0.1, UPROBE_DEPTH_MIN - 0.1)
        for _, lo, hi in CORTICAL_LAYERS_MM:
            ax.axhline(lo, color="#444444", ls=":", lw=0.6, alpha=0.6)
        ax.axhline(CORTICAL_LAYERS_MM[-1][2], color="#444444", ls=":", lw=0.6, alpha=0.6)
        ax.set_title(BAND_LABEL[band], fontsize=10)
        ax.set_xlabel("rotated / published amplitude")
        if bi == 0:
            ax.set_ylabel("Depth (mm)")
            ax.legend(fontsize=8, loc="lower right")
        ax.grid(True, alpha=0.2, which="both")
        ax = axes[1, bi]
        g = gain_df[gain_df.band == band]
        means = [g[g.region == rg].gain_ratio_rotated_over_original.mean() for rg in REGION_ORDER]
        ax.bar(range(3), means, color=[REGION_COLOR[rg] for rg in REGION_ORDER], edgecolor="#222222", width=0.62)
        for i, rg in enumerate(REGION_ORDER):
            vals = g[g.region == rg].gain_ratio_rotated_over_original.to_numpy()
            ax.plot(np.full(vals.size, i) + np.linspace(-0.12, 0.12, vals.size), vals, "o", color="black", ms=4, zorder=3)
        ax.axhline(1.0, color="black", lw=0.8, ls="--")
        ax.set_xticks(range(3)); ax.set_xticklabels([R_SHORT[rg] for rg in REGION_ORDER])
        ax.set_yscale("log", base=2)
        ax.set_ylabel("overall gain ratio" if bi == 0 else "")
        ax.grid(True, alpha=0.2, axis="y", which="both")
    fig.suptitle("Rotated / published Uprobe amplitude, paired per replicate (same source columns and trials)\n"
                 "top: per contact (mean +/- SD over replicates); bottom: norm over contacts, per replicate",
                 fontsize=12)
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    save_fig(fig, "uprobe_rotation_amplitude_ratio")

    for band in BAND_ORDER:
        g = gain_df[gain_df.band == band]
        parts = []
        for region in REGION_ORDER:
            v = g[g.region == region].gain_ratio_rotated_over_original
            parts.append(f"{R_SHORT[region]} {v.mean():.2f} (SD {fmt(sd1(v), '.2f')})")
            report(f"gain_ratio_{band.lower()}_{R_SHORT[region]}", float(v.mean()),
                   f"{BAND_LABEL[band]}, {region}: rotated / published overall gain {v.mean():.2f} "
                   f"(SD {fmt(sd1(v), '.2f')}, n = {len(v)}).")
        print(f"{BAND_LABEL[band]} gain ratio rotated/published: " + "; ".join(parts))

    # ---- 5d: gain vs shape, mirror-pair gain ratio ----------------------------------------------
    DEVICE_SETS = {"original": ORIENT_LABEL["original"], "rotated": ORIENT_LABEL["rotated"]}
    VEC, LAB, NAMES = {}, {}, {}
    for orient in ORIENTS:
        NAMES[orient] = pairs.base.tolist()
        LAB[orient] = pairs.region.to_numpy()
        VEC[orient] = np.vstack([CONTACT_RMS[("LFP", orient, b)] for b in NAMES[orient]])
    if have_pub:
        DEVICE_SETS["published"] = f"{ORIGINAL_LABEL} (published replicates, reference)"
        NAMES["published"] = pub.base.tolist()
        LAB["published"] = pub.region.to_numpy()
        VEC["published"] = np.vstack([PUB_LFP[n] for n in NAMES["published"]])
    if have_disc:
        DEVICE_SETS["disc"] = f"{DISC_LABEL} (reference)"
        NAMES["disc"] = disc.replicate.tolist()
        LAB["disc"] = disc.region.to_numpy()
        VEC["disc"] = np.vstack([DISC_LFP[n] for n in NAMES["disc"]])
    SET_COLOR = {"original": ORIENT_COLOR["original"], "rotated": ORIENT_COLOR["rotated"], "disc": DISC_COLOR,
                 "published": PUBLISHED_REF_COLOR}

    gs_rows = []
    for key, label in DEVICE_SETS.items():
        X, labels = VEC[key], LAB[key]
        gains = np.linalg.norm(X, axis=1)
        gmeans = np.array([gains[labels == r].mean() for r in REGION_ORDER])
        within_sd = float(np.nanmean([sd1(gains[labels == r]) for r in REGION_ORDER]))
        within, between = within_between(cosine_distance_matrix(X), labels)
        gs_rows.append(dict(device=label, key=key, n_contacts=X.shape[1], n_replicates=X.shape[0],
                            **{f"gain_{R_SHORT[r]}_uV": float(v) for r, v in zip(REGION_ORDER, gmeans)},
                            gain_fold=float(gmeans.max() / gmeans.min()),
                            gain_separation_index=ratio(sd1(gmeans), within_sd),
                            mirror_gain_ratio_R3_over_R1=float(gmeans[2] / gmeans[0]),
                            shape_within_cosdist=within, shape_between_cosdist=between,
                            separability_ratio=ratio(between, within)))
    gain_shape_df = register("gain_vs_shape", pd.DataFrame(gs_rows))
    print(gain_shape_df.drop(columns=["key"]).round(4).to_string(index=False))
    for r in gain_shape_df.itertuples():
        report(f"{r.key}_gain_fold", r.gain_fold,
               f"{r.device}: overall LFP gain differs {r.gain_fold:.2f}-fold between Regions "
               f"(gain separation index {fmt(r.gain_separation_index, '.1f')}); mirror pair gain(R3)/gain(R1) = "
               f"{r.mirror_gain_ratio_R3_over_R1:.2f}.")
        report(f"{r.key}_mirror_gain_ratio", r.mirror_gain_ratio_R3_over_R1,
               f"{r.device}: gain(R3)/gain(R1) = {r.mirror_gain_ratio_R3_over_R1:.2f}.")
        report(f"{r.key}_between_region_cosdist", r.shape_between_cosdist,
               f"{r.device}: mean between-Region cosine distance of the per-contact LFP pattern "
               f"{r.shape_between_cosdist:.4f} (within-Region {fmt(r.shape_within_cosdist, '.4f')}; "
               f"separability ratio {fmt(r.separability_ratio, '.1f')}).")

    # ---- 5e: separability - MDS, silhouette, distance matrices, mirror pair, LOO ---------------
    sep_rows, mds_rows, pair_rows, mirror_rows, conf_rows = [], [], [], [], []
    for key, label in DEVICE_SETS.items():
        X, labels, names = VEC[key], LAB[key], NAMES[key]
        D = cosine_distance_matrix(X)
        within, between = within_between(D, labels)
        n_lab = len(np.unique(labels))
        if 2 <= n_lab <= len(labels) - 1:
            sil = float(silhouette_score(D, labels, metric="precomputed"))
            perm = np.array([silhouette_score(D, rng.permutation(labels), metric="precomputed") for _ in range(N_PERM)])
            pval = float((np.sum(perm >= sil) + 1) / (N_PERM + 1))
        else:
            sil, pval = np.nan, np.nan
        mds = MDS(n_components=2, dissimilarity="precomputed", n_init=4, random_state=int(SETTINGS["rng_seed"]),
                  normalized_stress="auto")
        emb = mds.fit_transform(D)
        sep_rows.append(dict(device=label, key=key, n_replicates=len(labels), n_features=X.shape[1], silhouette=sil,
                             permutation_p=pval, n_permutations=N_PERM if np.isfinite(sil) else 0,
                             within_cosdist=within, between_cosdist=between, separability_ratio=ratio(between, within),
                             mds_stress=float(mds.stress_)))
        mds_rows += [dict(device=label, key=key, replicate=n, region=l, mds1=float(a), mds2=float(b))
                     for n, l, (a, b) in zip(names, labels, emb)]
        for r in REGION_ORDER:
            idx = np.where(labels == r)[0]
            iu = np.triu_indices(len(idx), 1)
            pair_rows.append(dict(device=label, key=key, region_a=r, region_b=r, comparison="within", n_pairs=len(iu[0]),
                                  mean_cosdist=float(np.mean(D[np.ix_(idx, idx)][iu])) if len(iu[0]) else np.nan))
        for ra, rb in itertools.combinations(REGION_ORDER, 2):
            ia, ib = np.where(labels == ra)[0], np.where(labels == rb)[0]
            pair_rows.append(dict(device=label, key=key, region_a=ra, region_b=rb, comparison="between",
                                  n_pairs=ia.size * ib.size, mean_cosdist=float(np.mean(D[np.ix_(ia, ib)]))))
        # Mirror-pair test and leave-one-out nearest centroid.
        pdf_ = pd.DataFrame([p for p in pair_rows if p["key"] == key])
        btw = pdf_[pdf_.comparison == "between"]
        is_m = (btw.region_a == MIRROR_PAIR[0]) & (btw.region_b == MIRROR_PAIR[1])
        d_mirror = float(btw.loc[is_m, "mean_cosdist"].iloc[0])
        d_radial = float(btw.loc[~is_m, "mean_cosdist"].mean())
        wv = pdf_[pdf_.comparison == "within"].mean_cosdist
        d_within = float(wv.mean()) if wv.notna().all() else np.nan
        rank = ("largest" if d_mirror >= btw.mean_cosdist.max() else
                "smallest" if d_mirror <= btw.mean_cosdist.min() else "intermediate")
        row = dict(device=label, key=key, d_within=d_within, d_mirror=d_mirror, d_radial_mean=d_radial,
                   mirror_rank_among_between=rank, angular_radial_index=ratio(d_mirror, d_radial),
                   mirror_over_within=ratio(d_mirror, d_within), radial_over_within=ratio(d_radial, d_within))
        if all((labels == r).sum() >= 2 for r in REGION_ORDER):
            Xn = X / np.clip(np.linalg.norm(X, axis=1, keepdims=True), 1e-12, None)
            C = pd.DataFrame(0, index=REGION_ORDER, columns=REGION_ORDER)
            for i in range(len(labels)):
                keep = np.arange(len(labels)) != i
                dists = {}
                for g in REGION_ORDER:
                    c = Xn[keep & (labels == g)].mean(axis=0)
                    dists[g] = 1.0 - float(np.dot(Xn[i], c) / np.linalg.norm(c))
                C.loc[labels[i], min(dists, key=dists.get)] += 1
            hit, tot = int(np.trace(C.to_numpy())), int(C.to_numpy().sum())
            mirror_err = int(C.loc[MIRROR_PAIR[0], MIRROR_PAIR[1]] + C.loc[MIRROR_PAIR[1], MIRROR_PAIR[0]])
            conf_rows += [dict(device=label, key=key, true_region=a, assigned_region=b, n=int(C.loc[a, b]))
                          for a in REGION_ORDER for b in REGION_ORDER]
            row.update(loo_correct=hit, loo_total=tot, loo_errors=tot - hit, loo_mirror_confusions=mirror_err)
        else:
            row.update(loo_correct=np.nan, loo_total=np.nan, loo_errors=np.nan, loo_mirror_confusions=np.nan)
        mirror_rows.append(row)
    sep_df = register("separability", pd.DataFrame(sep_rows))
    mds_df = register("mds_coordinates", pd.DataFrame(mds_rows))
    pair_df = register("pairwise_region_distances", pd.DataFrame(pair_rows))
    mirror_df = register("mirror_pair", pd.DataFrame(mirror_rows))
    if conf_rows:
        register("loo_confusion", pd.DataFrame(conf_rows))
    print(sep_df.drop(columns=["key"]).to_string(index=False))
    print(mirror_df.drop(columns=["key"]).to_string(index=False))

    for s_, m_ in zip(sep_df.itertuples(), mirror_df.itertuples()):
        k = s_.key
        report(f"{k}_mirror_cosdist", m_.d_mirror,
               f"{s_.device}: cosine distance between the mirror Regions (R1, R3) {m_.d_mirror:.2g}, the "
               f"{m_.mirror_rank_among_between} of its three between-Region distances; mean radial distance "
               f"(R1-R2, R2-R3) {m_.d_radial_mean:.2g}; within-Region {fmt(m_.d_within, '.2g')}.")
        report(f"{k}_angular_radial_index", m_.angular_radial_index,
               f"{s_.device}: angular/radial index d(R1,R3)/mean(d(R1,R2), d(R2,R3)) = {m_.angular_radial_index:.2f} "
               f"({'above' if m_.angular_radial_index > 1 else 'below'} 1); mirror-pair distance "
               f"{fmt(m_.mirror_over_within, '.1f', ' x')} the within-Region distance.")
        report(f"{k}_silhouette", s_.silhouette,
               f"{s_.device}: Region silhouette {fmt(s_.silhouette, '.2f')}"
               + (f" (permutation p = {s_.permutation_p:.4f}, {int(s_.n_permutations)} permutations)." if np.isfinite(s_.silhouette) else "."))
        if np.isfinite(m_.loo_correct):
            report(f"{k}_loo_correct", int(m_.loo_correct),
                   f"{s_.device}: leave-one-out nearest-centroid assignment {int(m_.loo_correct)}/{int(m_.loo_total)} correct"
                   + (" (all correct)." if m_.loo_errors == 0 else
                      f" ({int(m_.loo_mirror_confusions)} of {int(m_.loo_errors)} errors are R1/R3 confusions)."))
        else:
            report(f"{k}_loo_correct", np.nan, f"{s_.device}: leave-one-out assignment {NA_TEXT}.")

    # Figure 5: distance matrices (x within-Region) side by side.
    def region_distance_matrix(key):
        s_ = pair_df[pair_df.key == key]
        wv = s_[s_.comparison == "within"].mean_cosdist
        w = float(np.nanmean(wv)) if wv.notna().any() else np.nan
        M = np.full((3, 3), np.nan)
        for r in s_.itertuples():
            i, j = REGION_ORDER.index(r.region_a), REGION_ORDER.index(r.region_b)
            M[i, j] = M[j, i] = r.mean_cosdist
        return (M / w, True) if np.isfinite(w) and w > 0 else (M, False)

    mats = {k: region_distance_matrix(k) for k in DEVICE_SETS}
    mrows = []
    for k, (M, rel) in mats.items():
        for i, ra in enumerate(REGION_ORDER):
            for j, rb in enumerate(REGION_ORDER):
                mrows.append(dict(device=DEVICE_SETS[k], key=k, region_a=ra, region_b=rb, value=M[i, j],
                                  unit="x within-Region distance" if rel else "cosine distance"))
    register("region_distance_matrix", pd.DataFrame(mrows))
    relative = all(v[1] for v in mats.values())
    allv = np.concatenate([M[np.isfinite(M) & (M > 0)] for M, _ in mats.values()])
    norm = mcolors.LogNorm(vmin=max(0.4, allv.min()) if relative else allv.min(), vmax=allv.max())
    n_sets = len(DEVICE_SETS)
    fig, axes = plt.subplots(1, n_sets, figsize=(4.4 * n_sets + 0.8, 4.4), gridspec_kw=dict(wspace=0.35))
    axes = np.atleast_1d(axes)
    mi, mj = REGION_ORDER.index(MIRROR_PAIR[0]), REGION_ORDER.index(MIRROR_PAIR[1])
    for ax, (k, label) in zip(axes, DEVICE_SETS.items()):
        M, rel = mats[k]
        im = ax.imshow(np.where(np.isfinite(M) & (M > 0), M, np.nan), cmap="magma", norm=norm)
        off = np.where(np.eye(3, dtype=bool), -np.inf, np.nan_to_num(M, nan=-np.inf))
        bi_, bj_ = np.unravel_index(np.argmax(off), off.shape)
        for i in range(3):
            for j in range(3):
                v = M[i, j]
                txt = "n/a" if not np.isfinite(v) else (f"{v:.0f}" if rel and v >= 10 else (f"{v:.1f}" if rel else f"{v:.3f}"))
                dark = np.isfinite(v) and v > 0 and norm(v) < 0.5
                ax.text(j, i, txt, ha="center", va="center", fontsize=9, color="white" if dark else "black")
        for a, b in ((mi, mj), (mj, mi)):
            ax.add_patch(plt.Rectangle((b - 0.5, a - 0.5), 1, 1, fill=False, edgecolor="#00c2c7", lw=2.6, zorder=5))
        ax.plot(bj_ + 0.33, bi_ - 0.33, marker="*", ms=10, color="#00c2c7", mec="black", mew=0.5, zorder=6, clip_on=False)
        ax.set_xticks(range(3)); ax.set_xticklabels([R_SHORT[r] for r in REGION_ORDER])
        ax.set_yticks(range(3)); ax.set_yticklabels([R_SHORT[r] for r in REGION_ORDER])
        ax.set_title(f"{label}\ncosine distance " + ("($\\times$ within-Region)" if rel else "(raw)"),
                     fontsize=10, color=SET_COLOR[k])
    cb = fig.colorbar(im, ax=list(axes), shrink=0.85)
    cb.set_label("distance ($\\times$ within-Region)" if relative else "cosine distance", fontsize=9)
    fig.suptitle("Region-by-Region cosine distance of the per-contact LFP amplitudes\n"
                 "(outline: mirror pair R1-R3; star: largest off-diagonal)", fontsize=11)
    save_fig(fig, "uprobe_rotation_distance_matrices")

    # Figure 6: MDS per set.
    fig, axes = plt.subplots(1, n_sets, figsize=(5.2 * n_sets, 5.0))
    axes = np.atleast_1d(axes)
    for ax, (k, label) in zip(axes, DEVICE_SETS.items()):
        m = mds_df[mds_df.key == k]
        s_ = sep_df.set_index("key").loc[k]
        for region in REGION_ORDER:
            mm = m[m.region == region]
            ax.scatter(mm.mds1, mm.mds2, s=90, color=REGION_COLOR[region], edgecolor="black", label=region, zorder=3)
        sil_txt = (f"silhouette = {s_.silhouette:.2f} (p = {s_.permutation_p:.4f})" if np.isfinite(s_.silhouette)
                   else "silhouette not computable (1 replicate per Region)")
        ax.set_title(f"{label}\nMDS of cosine distances ({int(s_.n_features)} contacts); {sil_txt}", fontsize=9,
                     color=SET_COLOR[k])
        ax.set_xlabel("MDS 1"); ax.set_ylabel("MDS 2"); ax.grid(True, alpha=0.2); ax.legend(fontsize=8)
        ax.ticklabel_format(style="sci", scilimits=(-2, 2))
    fig.suptitle("Region separability of the per-contact LFP response amplitudes, 0-100 ms", fontsize=12)
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    save_fig(fig, "uprobe_rotation_mds")

    # ---- 5f: export ------------------------------------------------------------------------------
    numbers_df = pd.DataFrame(NUMBERS)
    numbers_df["value"] = numbers_df["value"].astype(str)
    numbers_df.to_csv(path.join(out_dir, "uprobe_rotation_numbers.csv"), index=False)
    for name, df in TABLES.items():
        df.to_csv(path.join(table_dir, f"{name}.csv"), index=False)
    with open(path.join(out_dir, "uprobe_rotation_summary.txt"), "w", encoding="utf-8") as fh:
        fh.write("Uprobe rotation supplemental: published orientation vs contact face rotated 90 degrees\n")
        fh.write("Paired replicates per Region: " + ", ".join(f"{R_SHORT[r]} {n_per_region[r]}" for r in REGION_ORDER) + "\n")
        fh.write(f"Published face: {fd_orig['facing_map_frame']} (map frame)" +
                 (f"; rotated face: {fd_rot['facing_map_frame']} (map frame), towards {fd_rot['faces_region']}" if fd_rot else "") + "\n")
        fh.write("Response window 0-100 ms after stimulus onset. LFP 1-300 Hz and BHA 80-150 Hz with CAR; MUA 300 Hz "
                 "high-pass, rectified. CSD = negated second difference of the LFP along the shank (uV/mm^2 where "
                 "stated). Depth convention of the LFP/CSD grids: contact index 0 is the deepest contact.\n")
        if not enough:
            fh.write(f"Fewer than 2 paired replicates in at least one Region: within-Region quantities are {NA_TEXT}.\n")
        if pool_info is not None:
            fh.write(f"Reduced trial pool of {pool_info['n_pool']} trial folders (allocation {pool_info['allocation']}; "
                     f"{pool_info['allocation_weight']} weighting); both orientations were built from the pool; the pool "
                     f"trials already served {pool_info['columns_kept']}/{pool_info['columns_total']} published columns.\n")
            for c in CONDITION_ORDER:
                if pool_info['pool'].get(c):
                    fh.write(f"  {c}: " + ", ".join(pool_info['pool'][c]) + "\n")
        fh.write("\n")
        for n in NUMBERS:
            fh.write(f"[{n['key']}] {n['sentence']}\n")
    print(f"{len(NUMBERS)} numbers -> uprobe_rotation_numbers.csv, uprobe_rotation_summary.txt")
    print(f"{len(TABLES)} tables -> tables/: " + ", ".join(sorted(TABLES)))
    print(f"figures -> {fig_dir}")


# =====================================================================================================
# Section 6: command line
# =====================================================================================================

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("stage", choices=["process", "validate", "analyze", "all"])
    ap.add_argument("--data-root", default=DATA_ROOT,
                    help="data root holding the published maps and replicates, read only (default: DATA_ROOT in the script)")
    ap.add_argument("--out-root", default=OUT_ROOT,
                    help="folder receiving every new file: replicate folders, pool maps, trial_pool_p{N}.json and results/ "
                         "(default: OUT_ROOT in the script, else the data root)")
    ap.add_argument("--sim-dir", default=SIM_DIR, help="NetPyNE trial folders (process, validate)")
    ap.add_argument("--leadfield-dir", default=LEADFIELD_DIR, help="folder of the lead-field .npz (default: data root)")
    ap.add_argument("--out-dir", default=None, help="analyze output folder (default: <out root>/results/uprobe_rotation[_p{N}])")
    ap.add_argument("--regions", type=int, nargs="+", default=[1, 2, 3], help="Regions to process (default 1 2 3)")
    ap.add_argument("--replicates", type=int, nargs="+", default=[1, 2, 3], help="replicate numbers (default 1 2 3)")
    ap.add_argument("--facing", choices=sorted(FACING_TO_K), default=DEFAULT_FACING,
                    help="contact-face direction of the rotated Uprobe in the lead-field frame (default %(default)s; "
                         "+x = rotation k 0, faces the Region 1 side in the map frame; -x = k 2, faces the Region 3 side)")
    ap.add_argument("--trial-pool", type=int, default=None, metavar="N",
                    help="reduced-trial-pool mode: re-assign the columns to a fixed pool of N trial folders and build BOTH "
                         "orientations from them (folders *_Uprobe_p{N} and *_Uprobe_rot90_p{N}); the run reads N trials "
                         "whatever the number of replicates. analyze then compares those two sets, with the published "
                         "Uprobe and DiSc replicates as references. Default: full published trials, rotated orientation only")
    ap.add_argument("--parallel-loads", type=int, default=DEFAULT_PARALLEL_LOADS,
                    help="process: trial folders read concurrently (default %(default)s; about 25 GB of RAM each)")
    ap.add_argument("--max-trials", type=int, default=None, help="process: stop after this many trial folders (testing)")
    ap.add_argument("--n-columns", type=int, default=3, help="validate: number of columns to recompute (default 3)")
    ap.add_argument("--rotated-suffix", default=ROTATED_SUFFIX, help=argparse.SUPPRESS)
    ap.add_argument("--rotated-label", default=ROTATED_LABEL, help=argparse.SUPPRESS)
    ap.add_argument("--original-suffix", default=ORIGINAL_SUFFIX, help=argparse.SUPPRESS)
    ap.add_argument("--original-label", default=ORIGINAL_LABEL, help=argparse.SUPPRESS)
    args = ap.parse_args(argv)
    if args.trial_pool is not None and not 4 <= args.trial_pool <= 100:
        ap.error("--trial-pool must be between 4 and 100")
    if args.parallel_loads < 1:
        ap.error("--parallel-loads must be at least 1")
    if args.data_root.startswith("/path/to"):
        ap.error("set DATA_ROOT in the script or pass --data-root")
    if args.stage in ("process", "validate", "all") and args.sim_dir.startswith("/path/to"):
        ap.error("set SIM_DIR in the script or pass --sim-dir")
    if args.stage in ("process", "all"):
        stage_process(args)
    if args.stage == "validate":
        stage_validate(args)
    if args.stage in ("analyze", "all"):
        stage_analyze(args)


if __name__ == "__main__":
    main()
