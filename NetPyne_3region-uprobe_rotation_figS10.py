#!/usr/bin/env python
"""Supplemental figure S10: Uprobe contact-face orientation versus DiSc, in two panels.

(A) Region-by-Region cosine distance of the per-contact LFP amplitudes (x the within-Region distance)
    for the symmetric Uprobe (contact face perpendicular to the Region displacement axis, the
    orientation of the main analysis), the rotated Uprobe (face turned 90 deg about the shank towards
    the Region 1 centre) and the DiSc. The matrices are read from ``tables/region_distance_matrix.csv``
    written by ``NetPyne_3region-uprobe_rotation.py analyze`` (pool mode).
(B) LFP response amplitude against depth per Region (per-contact RMS over 0-100 ms, 1-300 Hz with
    common average reference; mean +/- SD over replicates) for the two Uprobe orientations and for the
    DiSc column that faces the same way as each orientation. Which DiSc column faces which map
    direction is NOT assumed: the script checks it from single-source per-column files of a DiSc
    replicate (the column that records a source placed on one side of the probe most strongly faces
    that side) and from the strongest column per Region, prints the result and uses it, unless
    ``--disc-columns`` overrides it.

Reads the Uprobe pool replicates from OUT_ROOT (``region{R}_rep{N}_Uprobe_p{P}``,
``..._Uprobe_rot90_p{P}``), the DiSc replicates from DATA_ROOT (``region{R}_rep{N}``) and writes
``figures/uprobe_rotation_S10_summary.png/.pdf`` plus ``tables/S10_depth_profiles.csv`` and
``tables/S10_disc_facing_check.csv`` into the analyze output folder. Nothing under DATA_ROOT is
modified. Signal definitions, colours and the depth convention are imported from the rotation script:
as in the LFP/CSD grids of the results notebook, contact index 0 is the deepest contact (at depth_max of
the device range in SETTINGS) and the even DiSc columns (Col 2, 4, 6, 8) sit 0.150 mm shallower.

Usage:
    python NetPyne_3region-uprobe_rotation_figS10.py --trial-pool 20 --data-root <DATA_ROOT> --out-root <OUT_ROOT>
"""
import argparse
import importlib.util
import os
from os import path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from matplotlib.lines import Line2D

HERE = path.dirname(path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("uprobe_rotation", path.join(HERE, "NetPyne_3region-uprobe_rotation.py"))
rot = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rot)

plt.rcParams.update({"pdf.fonttype": 42, "ps.fonttype": 42, "font.size": 13.5})

DISC_N_COLUMNS, DISC_N_DEPTH = rot.N_DISC_COLUMNS, rot.N_DISC_CONTACTS // rot.N_DISC_COLUMNS
DISC_EVEN_COLUMN_STAGGER_MM = 0.150        # Col 2, 4, 6, 8 start half a pitch shallower (results notebook grids)
DISC_PANEL_B_DEPTH_MM = (-1.18, 3.32)      # depth of the shallowest and deepest DiSc contact in panel B (odd columns;
                                           # even columns 0.150 mm shallower), the DiSc range of the results notebook;
                                           # --disc-depth-range sets it
SET_LABEL = {"original": "UPROBE, symmetric", "rotated": "UPROBE, rotated", "disc": "DiSc"}
# One colour per device (orange UPROBE, blue DiSc); the facing is carried by the line style
# (solid = symmetric orientation / the DiSc column facing like it, dashed = rotated / its DiSc column).
SET_COLOR = {"original": rot.ORIENT_COLOR["original"], "rotated": rot.ORIENT_COLOR["original"], "disc": rot.DISC_COLOR}


def disc_column_depths_mm(col_1based, depth_range_mm=DISC_PANEL_B_DEPTH_MM):
    """Depths (mm, 0 = pia, positive deeper) of the 16 contacts of a DiSc column, in the convention of the
    LFP/CSD grids: index 0 deepest at the bottom of the range, pitch 0.300 mm, even columns 0.150 mm
    shallower."""
    dmin, dmax = (float(v) for v in depth_range_mm)
    pitch = (dmax - dmin) / (DISC_N_DEPTH - 1)
    stagger = DISC_EVEN_COLUMN_STAGGER_MM if col_1based % 2 == 0 else 0.0
    return dmax - stagger - pitch * np.arange(DISC_N_DEPTH)


def lfp_rms_per_contact(superposed_file, metadata_file):
    meta = rot.load_pickle(metadata_file)
    voltage = np.asarray(rot.load_pickle(superposed_file), dtype=np.float64)
    fs = float(meta.get("sampling_rate", rot.SIM_SAMPLING_RATE_HZ))
    s, e = rot.window_indices(fs, voltage.shape[0])
    raw = voltage.sum(axis=1)
    return rot.window_rms_per_channel(rot.band_filter(raw, fs, rot.BANDS["LFP"]), s, e)


def find_replicates(root, suffix, label):
    rows = []
    for name in sorted(os.listdir(root)):
        m = rot.re.fullmatch(r"region(\d+)_rep(\d+)" + rot.re.escape(suffix), name)
        if not m or not path.isdir(path.join(root, name)):
            continue
        sup = path.join(root, name, f"{label}-{name}-superposed.pkl")
        meta = path.join(root, name, "metadata.pkl")
        if path.isfile(sup) and path.isfile(meta):
            rows.append(dict(name=name, region=f"Region {int(m.group(1))}", base=f"region{m.group(1)}_rep{m.group(2)}",
                             superposed=sup, metadata=meta))
    return pd.DataFrame(rows, columns=["name", "region", "base", "superposed", "metadata"])


def single_source_column_rms(data_root, base, map_x, map_y):
    """Per-column mean LFP RMS (no CAR) of the DiSc for the single source column of replicate `base`
    nearest to map position (map_x, map_y). Returns (per-column array, placement)."""
    placements, _, _ = rot.load_placement_map(path.join(data_root, f"map-{base}.npz"))
    p = min(placements, key=lambda q: (q["x"] - map_x) ** 2 + (q["y"] - map_y) ** 2)
    d = rot.load_pickle(path.join(data_root, base, rot.column_filename(rot.DISC_LABEL, p)))
    v = np.asarray(d["voltage"], dtype=np.float64)
    raw = v.sum(axis=1) if v.ndim == 3 else v
    fs = rot.SIM_SAMPLING_RATE_HZ
    s, e = rot.window_indices(fs, raw.shape[0])
    a = rot.window_rms_per_channel(rot.band_filter(raw, fs, dict(kind="bp", lo=1.0, hi=300.0, car=False)), s, e)
    return a.reshape(DISC_N_COLUMNS, DISC_N_DEPTH).mean(axis=1), p


def disc_facing_check(data_root, disc_df, disc_rms):
    """Which DiSc column faces each map direction (single sources on four sides of the probe) and
    which column is strongest per Region. Returns (dict direction -> column, DataFrame)."""
    rows, facing = [], {}
    base = disc_df.base.iloc[0]
    for direction, (x, y) in {"-x": (-0.6, 0.0), "+x": (0.6, 0.0), "-y": (0.0, -0.6), "+y": (0.0, 0.6)}.items():
        c, p = single_source_column_rms(data_root, base, x, y)
        facing[direction] = int(np.argmax(c)) + 1
        rows.append(dict(check="single source", replicate=base, detail=f"source at map ({p['x']:+.1f}, {p['y']:+.1f}) mm, {p['condition']}",
                         map_direction=direction, strongest_column=facing[direction],
                         **{f"col{k + 1}_mean_rms_uV": float(c[k]) for k in range(DISC_N_COLUMNS)}))
    for region in rot.REGION_ORDER:
        c = np.mean([disc_rms[n].reshape(DISC_N_COLUMNS, DISC_N_DEPTH).mean(axis=1)
                     for n in disc_df[disc_df.region == region].name], axis=0)
        rows.append(dict(check="strongest column per Region", replicate="mean of replicates", detail=region,
                         map_direction="", strongest_column=int(np.argmax(c)) + 1,
                         **{f"col{k + 1}_mean_rms_uV": float(c[k]) for k in range(DISC_N_COLUMNS)}))
    return facing, pd.DataFrame(rows)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-root", required=True, help="published data root (DiSc replicates and maps; read only)")
    ap.add_argument("--out-root", default=None, help="folder holding the Uprobe pool replicates and results/ (default: data root)")
    ap.add_argument("--trial-pool", type=int, default=20, metavar="N",
                    help="pool size N of the Uprobe pool replicates to plot (region{R}_rep{N}_Uprobe_p{N}, "
                         "..._rot90_p{N}) and of the analyze output folder (default 20)")
    ap.add_argument("--out-dir", default=None, help="analyze output folder (default: <out root>/results/uprobe_rotation_p{N})")
    ap.add_argument("--disc-columns", type=int, nargs=2, default=None, metavar=("SYM", "ROT"),
                    help="DiSc columns (1-8) facing like the symmetric and the rotated Uprobe; default: determined from the data")
    ap.add_argument("--disc-depth-range", type=float, nargs=2, default=DISC_PANEL_B_DEPTH_MM, metavar=("TOP", "BOTTOM"),
                    help="depth of the shallowest and deepest DiSc contact in panel B, mm (default %(default)s)")
    ap.add_argument("--depth-range", type=float, nargs=2, default=None, metavar=("TOP", "BOTTOM"),
                    help="depth axis limits of panel B in mm; default: the full span of every plotted device plus a "
                         "margin. Traces are never clipped, only the axis is set")
    args = ap.parse_args(argv)

    data_root = args.data_root
    out_root = args.out_root or data_root
    out_dir = args.out_dir or path.join(out_root, "results", f"uprobe_rotation_p{args.trial_pool}")
    fig_dir, table_dir = path.join(out_dir, "figures"), path.join(out_dir, "tables")
    os.makedirs(fig_dir, exist_ok=True)
    os.makedirs(table_dir, exist_ok=True)
    names = rot.pool_names(args.trial_pool)

    # ---- data ---------------------------------------------------------------------------------------
    sets = {"original": find_replicates(out_root, names["original_suffix"], names["original_label"]),
            "rotated": find_replicates(out_root, names["rotated_suffix"], names["rotated_label"]),
            "disc": find_replicates(data_root, "", rot.DISC_LABEL)}
    for k, df in sets.items():
        if df.empty:
            raise FileNotFoundError(f"no replicates for set '{k}'")
        print(f"{k}: {len(df)} replicates")
    RMS = {k: {r.name: lfp_rms_per_contact(r.superposed, r.metadata) for r in df.itertuples()} for k, df in sets.items()}

    # ---- DiSc column facing ---------------------------------------------------------------------
    facing, check_df = disc_facing_check(data_root, sets["disc"], RMS["disc"])
    check_df.to_csv(path.join(table_dir, "S10_disc_facing_check.csv"), index=False)
    print("DiSc column facing each map direction (single-source test): " + ", ".join(f"{d}: Col {c}" for d, c in facing.items()))
    print("strongest DiSc column per Region: " + ", ".join(f"{r.detail}: Col {r.strongest_column}"
                                                           for r in check_df[check_df.check != "single source"].itertuples()))
    # Published Uprobe face = map -y (rotation k=1 of the lead field); rotated k=0 face = map -x
    # (towards Region 1), k=2 = map +x. Read the rotated facing from the metadata when available.
    rot_meta = rot.load_pickle(sets["rotated"].metadata.iloc[0])
    rot_face = str(rot_meta.get("contact_facing_map_frame", "-x"))
    sym_face = "-y"
    if args.disc_columns:
        col_sym, col_rot = args.disc_columns
        print(f"DiSc columns from --disc-columns: Col {col_sym} (symmetric), Col {col_rot} (rotated)")
    else:
        col_sym, col_rot = facing[sym_face], facing[rot_face]
        print(f"DiSc columns matched by facing: Col {col_sym} faces map {sym_face} like the symmetric Uprobe; "
              f"Col {col_rot} faces map {rot_face} like the rotated Uprobe")

    # ---- depth profiles -------------------------------------------------------------------------
    prof_rows = []
    curves = {}   # (set, region) -> (depths, mean, sd, n)
    for region in rot.REGION_ORDER:
        for k in ("original", "rotated"):
            arr = np.vstack([RMS[k][n] for n in sets[k][sets[k].region == region].name])
            curves[(k, region)] = (rot.UPROBE_CONTACT_DEPTH_MM, arr.mean(0), arr.std(0, ddof=1) if len(arr) > 1 else np.zeros(arr.shape[1]), len(arr))
        for k, col in (("disc_sym", col_sym), ("disc_rot", col_rot)):
            sl = slice((col - 1) * DISC_N_DEPTH, col * DISC_N_DEPTH)
            arr = np.vstack([RMS["disc"][n][sl] for n in sets["disc"][sets["disc"].region == region].name])
            curves[(k, region)] = (disc_column_depths_mm(col, args.disc_depth_range), arr.mean(0), arr.std(0, ddof=1) if len(arr) > 1 else np.zeros(arr.shape[1]), len(arr))
    for (k, region), (dep, mu, sd, n) in curves.items():
        for i in range(len(dep)):
            prof_rows.append(dict(set=k, region=region, contact=i, depth_mm=float(dep[i]), mean_uV=float(mu[i]), sd_uV=float(sd[i]), n=n,
                                  disc_column=(col_sym if k == "disc_sym" else col_rot if k == "disc_rot" else "")))
    pd.DataFrame(prof_rows).to_csv(path.join(table_dir, "S10_depth_profiles.csv"), index=False)

    # ---- distance matrices (from the analyze tables) --------------------------------------------
    dm = pd.read_csv(path.join(table_dir, "region_distance_matrix.csv"))
    mats = {}
    for k in ("original", "rotated", "disc"):
        s_ = dm[dm.key == k]
        if s_.empty:
            raise RuntimeError(f"region_distance_matrix.csv has no rows for key '{k}'; run analyze --trial-pool {args.trial_pool} first")
        M = np.full((3, 3), np.nan)
        for r in s_.itertuples():
            M[rot.REGION_ORDER.index(r.region_a), rot.REGION_ORDER.index(r.region_b)] = r.value
        mats[k] = M
    rel = bool((dm.unit == "x within-Region distance").all())

    # ---- figure ---------------------------------------------------------------------------------
    fig = plt.figure(figsize=(12.5, 10.2))
    gs = fig.add_gridspec(2, 1, height_ratios=[1.0, 1.25], hspace=0.40)
    gsA = gs[0].subgridspec(1, 4, width_ratios=[1, 1, 1, 0.06], wspace=0.35)
    gsB = gs[1].subgridspec(1, 3, wspace=0.12)

    allv = np.concatenate([M[np.isfinite(M) & (M > 0)] for M in mats.values()])
    norm = mcolors.LogNorm(vmin=max(0.4, allv.min()), vmax=allv.max())
    mi, mj = rot.REGION_ORDER.index(rot.MIRROR_PAIR[0]), rot.REGION_ORDER.index(rot.MIRROR_PAIR[1])
    axesA = [fig.add_subplot(gsA[0, i]) for i in range(3)]
    for ax, k in zip(axesA, ("original", "rotated", "disc")):
        M = mats[k]
        im = ax.imshow(np.where(np.isfinite(M) & (M > 0), M, np.nan), cmap="magma", norm=norm)
        off = np.where(np.eye(3, dtype=bool), -np.inf, np.nan_to_num(M, nan=-np.inf))
        bi_, bj_ = np.unravel_index(np.argmax(off), off.shape)
        for i in range(3):
            for j in range(3):
                v = M[i, j]
                txt = "n/a" if not np.isfinite(v) else (f"{v:.0f}" if v >= 10 else f"{v:.1f}")
                dark = np.isfinite(v) and v > 0 and norm(v) < 0.5
                ax.text(j, i, txt, ha="center", va="center", fontsize=13.5, color="white" if dark else "black")
        for a, b in ((mi, mj), (mj, mi)):
            ax.add_patch(plt.Rectangle((b - 0.5, a - 0.5), 1, 1, fill=False, edgecolor="#00c2c7", lw=2.4, zorder=5))
        ax.plot(bj_ + 0.33, bi_ - 0.33, marker="*", ms=13, color="#00c2c7", mec="black", mew=0.5, zorder=6, clip_on=False)
        ax.set_xticks(range(3)); ax.set_xticklabels([rot.R_SHORT[r] for r in rot.REGION_ORDER])
        ax.set_yticks(range(3)); ax.set_yticklabels([rot.R_SHORT[r] for r in rot.REGION_ORDER])
        ax.set_title(SET_LABEL[k], fontsize=14.5, color=SET_COLOR[k])
    cax = fig.add_subplot(gsA[0, 3])
    cb = fig.colorbar(im, cax=cax)
    cb.set_label("cosine distance ($\\times$ within-Region)" if rel else "cosine distance", fontsize=13)
    axesA[0].text(-0.42, 1.18, "A", transform=axesA[0].transAxes, fontsize=21, fontweight="bold", va="bottom")

    style = {"original": dict(color=SET_COLOR["original"], ls="-", lw=2.4, marker=None),
             "rotated": dict(color=SET_COLOR["rotated"], ls="--", lw=2.4, marker=None),
             "disc_sym": dict(color=SET_COLOR["disc"], ls="-", lw=2.4, marker=None),
             "disc_rot": dict(color=SET_COLOR["disc"], ls="--", lw=2.4, marker=None)}
    legend_label = {"original": "UPROBE, symmetric",
                    "rotated": "UPROBE, rotated",
                    "disc_sym": f"DiSc, Column {col_sym}",
                    "disc_rot": f"DiSc, Column {col_rot}"}
    all_dep = np.concatenate([dep for (dep, _, _, _) in curves.values()])
    top, bottom = args.depth_range if args.depth_range else (float(all_dep.min()) - 0.12, float(all_dep.max()) + 0.12)
    axesB = [fig.add_subplot(gsB[0, i]) for i in range(3)]
    xmax = 0.0
    for ax, region in zip(axesB, rot.REGION_ORDER):
        for _, lo, hi in rot.CORTICAL_LAYERS_MM:
            ax.axhline(lo, color="#444444", ls=":", lw=0.5, alpha=0.5)
        ax.axhline(rot.CORTICAL_LAYERS_MM[-1][2], color="#444444", ls=":", lw=0.5, alpha=0.5)
        for k in ("original", "rotated", "disc_sym", "disc_rot"):
            dep, mu, sd, n = curves[(k, region)]          # every contact of the device, no clipping
            st = dict(style[k])
            ax.fill_betweenx(dep, mu - sd, mu + sd, color=st["color"], alpha=0.13, lw=0)
            ax.plot(mu, dep, color=st["color"], ls=st["ls"], lw=st["lw"], marker=st["marker"], ms=st.get("ms", 0), zorder=3)
            xmax = max(xmax, float(np.nanmax(mu + sd)))
        ax.set_ylim(bottom, top)
        ax.set_title(region, fontsize=15)
        ax.set_xlabel("LFP (RMS \u03bcV)")
        ax.grid(alpha=0.25, lw=0.5)
    for ax in axesB:
        ax.set_xlim(0, xmax * 1.06)
    axesB[0].set_ylabel("Depth (mm)")
    for ax in axesB[1:]:
        ax.tick_params(labelleft=False)
    for name, lo, hi in rot.CORTICAL_LAYERS_MM:
        if top <= 0.5 * (lo + hi) <= bottom:
            axesB[2].text(1.01, 0.5 * (lo + hi), name, transform=axesB[2].get_yaxis_transform(), fontsize=10.5, va="center", color="#444444")
    handles = [Line2D([0], [0], color=style[k]["color"], ls=style[k]["ls"], lw=style[k]["lw"], label=legend_label[k])
               for k in ("original", "rotated", "disc_sym", "disc_rot")]
    fig.legend(handles=handles, loc="lower center", ncol=4, frameon=False, fontsize=13, bbox_to_anchor=(0.5, 0.005),
               columnspacing=1.8, handlelength=2.6)
    axesB[0].text(-0.3, 1.05, "B", transform=axesB[0].transAxes, fontsize=21, fontweight="bold", va="bottom")
    fig.subplots_adjust(left=0.09, right=0.96, top=0.93, bottom=0.12)

    stem = path.join(fig_dir, "uprobe_rotation_S10_summary")
    kw = dict(dpi=int(rot.SETTINGS["figure_dpi"]), bbox_inches="tight", facecolor="white", edgecolor="none", transparent=False)
    fig.savefig(stem + ".png", **kw)
    fig.savefig(stem + ".pdf", **kw)
    plt.close(fig)
    dd = disc_column_depths_mm(1, args.disc_depth_range)
    print(f"Panel B depths: Uprobe {rot.UPROBE_DEPTH_MIN:+.2f} to {rot.UPROBE_DEPTH_MAX:+.2f} mm, DiSc {dd.min():+.2f} to {dd.max():+.2f} mm")
    print(f"saved {stem}.png and .pdf; tables S10_depth_profiles.csv and S10_disc_facing_check.csv in {table_dir}")


if __name__ == "__main__":
    main()
