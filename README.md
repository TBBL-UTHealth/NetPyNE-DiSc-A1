# NetPyNE-DiSc-A1

Device simulation and cross-device analysis (Figure 4 and Supplement S10) for

> **Biophysical modeling reveals how recording geometry shapes representations of cortical activity**
> Journal of Neural Engineering. <https://doi.org/10.1088/1741-2552/aecc71>
>
> Data archive: <https://doi.org/10.5281/zenodo.22699875>

## Premise

Extracellular recordings reflect two things at once: how neural activity is organised in the tissue, and
the geometry of the device that samples it.

1. **From circuit to extracellular signal.** A biophysically detailed NetPyNE/NEURON model of the macaque
   auditory thalamocortical system (A1) is run as four separately instantiated cortical-column conditions
   (Peak, Mid, Low, Off-best) spanning graded thalamic recruitment. The imposed response hierarchy is
   retained across local field potential (LFP), current-source density (CSD) and multiunit activity (MUA),
   even though each signal weights the contributing neuronal populations differently.
2. **From extracellular signal to device recording.** Independently simulated columns are arranged into
   controlled multi-column layouts (three Regions, mirrored about the device) and the same sources are
   sampled by virtual implementations of two devices: a linear laminar probe (UPROBE, 23 contacts) and the
   Directional and Scalable array (DiSc, 128 contacts in 8 directional columns). The linear geometry
   mainly represents variation along cortical depth; DiSc additionally represents circumferential variation
   tied to the lateral arrangement of sources. Recording geometry therefore decides which spatial
   dimensions of the same activity survive into the measurement.
3. **Experimental test.** DiSc and UPROBE recordings from macaque auditory cortex show geometry-appropriate
   organisation consistent with the model: broadband-noise responses share their spatial structure with
   tone-evoked responses, in 8 × 8 depth-by-direction DiSc maps and in UPROBE laminar profiles, despite
   large variation in frequency-dependent response magnitude across penetrations.

This repository holds part 2. The model simulations (part 1) and the experimental analysis (part 3) are
maintained by the Nathan Kline Institute in the repositories listed under *Related repositories*.

## Overview

Code that turns simulated cortical activity from NetPyNE into the voltage time series that a recording
device would measure, using the device's lead field, and then analyses those recordings.

The simulations are single cortical columns of the NetPyNE model of primary auditory cortex (A1). Many
columns are placed on a grid around a device. Each column's membrane currents are projected through the
device lead field to get a voltage at every contact, and the columns are summed (linear superposition)
into one multi-column recording.

Two devices are modelled:

| Device | Contacts | Geometry |
|---|---|---|
| DiSc | 128 | 8 directional electrode columns × 16 contacts, stored contiguously (ch 0-15 = Col 1, 16-31 = Col 2, ...). Within a column, index 0 is the deepest contact. Pitch 0.300 mm; even-numbered columns (Col 2, 4, 6, 8) start half a pitch (0.150 mm) shallower than odd-numbered columns. |
| Uprobe | 23 | Single laminar shank, 0.100 mm pitch, depth only. Index 0 is the deepest contact. |

Both lead fields were computed by finite-element modelling of the device in ANSYS Electronics Desktop and
exported on a 0.1 mm voxel grid; they are distributed with the data archive. The methods and code for
generating custom lead fields are in our prior work, <https://github.com/TBBL-UTHealth/SEPIO>.

## Contents

| File | Type | Role |
|---|---|---|
| [`NetPyne_3region-processing.ipynb`](NetPyne_3region-processing.ipynb) | notebook | Builds one replicate (one Region layout, one device) from NetPyNE simulation trials and a device lead field |
| [`NetPyne_3region-analyze.ipynb`](NetPyne_3region-analyze.ipynb) | notebook (interactive) | Analysis and column-level QC of saved replicates |
| [`NetPyne_3region-results.ipynb`](NetPyne_3region-results.ipynb) | notebook | Cross-device figures and reported values over the whole set of replicates |
| [`NetPyne_3region-uprobe_rotation.py`](NetPyne_3region-uprobe_rotation.py) | script | Supplemental: the Uprobe with its contact face rotated 90°, built from the Uprobe placement maps and compared with the published orientation |
| [`NetPyne_3region-uprobe_rotation_figS10.py`](NetPyne_3region-uprobe_rotation_figS10.py) | script | Supplemental Figure S10 from the rotation results: Region-by-Region cosine distances (symmetric Uprobe, rotated Uprobe, DiSc) and LFP depth profiles with the DiSc column that faces the same way as each Uprobe orientation |

```mermaid
flowchart LR
    SIM[NetPyNE simulation trials<br/>cellsData.pkl / simData.pkl] --> PROC[processing.ipynb]
    LF[Device lead fields<br/>.npz] --> PROC
    PROC --> MAP[(map-*.npz<br/>placement maps)]
    PROC --> REP[(replicate folders<br/>region*_rep*)]
    REP --> AN[analyze.ipynb]
    REP --> RES[results.ipynb]
    SIM --> ROT[uprobe_rotation.py process]
    LF --> ROT
    MAP --> ROT
    ROT --> REPR[(region*_rep*_Uprobe_rot90<br/>or *_Uprobe_p{N} + *_Uprobe_rot90_p{N})]
    REP --> ROTA[uprobe_rotation.py analyze]
    REPR --> ROTA
```

## Related repositories

- [A1-DiSc-JNE](https://github.com/NathanKlineInstitute/A1-DiSc-JNE): the macaque A1 thalamocortical model,
  the frozen trial configurations, the reference simulations and Figures 2 and 3. Its `tools/export_uth.py`
  writes the trial folders that the processing notebook reads (`{peak,mid,low,off_best}_trial_{N}`, each
  with `cellsData.pkl` and `simData.pkl`, 2000 samples at 10 kHz with the stimulus at 100 ms); its
  `UTH_INTEGRATION.md` specifies that interface.
- [A1-DiSc-NHP](https://github.com/NathanKlineInstitute/A1-DiSc-NHP): the processed macaque DiSc and UPROBE
  recordings, the analysis code and Figure 5.
- [SEPIO](https://github.com/TBBL-UTHealth/SEPIO): methods and code for computing device lead fields by
  finite-element modelling. The two lead fields used here are distributed with the data archive.
- The thalamocortical model builds on Dura-Bernal et al. (2023), Cell Reports 42(11), 113378,
  <https://doi.org/10.1016/j.celrep.2023.113378>.

> **Data archive for this repository**
> Name: *In-silico A1 Intracortical Probe Data Associated with "Biophysical modeling reveals how recording
> geometry shapes representations of cortical activity"* (Zenodo) · Contents: placement maps, per-column
> and superposed voltages for replicate 1 of every Region on both devices, and the two device lead fields ·
> DOI: [10.5281/zenodo.22699875](https://doi.org/10.5281/zenodo.22699875) ·
> URL: <https://zenodo.org/records/22699875>

## Concepts

- **Simulation trial.** One NetPyNE run of one cortical column. All trials have the same cells and cell
  positions. Connectivity is fixed within a response group (one connectivity seed per group); trials of
  a group differ in the seed of the stochastic background input and stimulus. Trials belong to one
  of four **response groups** (`peak`, `mid`, `low`, `off_best`): cortical-column response groups to a
  given stimulus. Trial folders are named `{group}_trial_{N}`. In the code and data files the response
  group is stored as `condition`.
- **Region.** A layout of source columns around the device. Columns sit on a 0.2 mm grid of outer radius
  1.7 mm, none closer than 0.60 mm (DiSc) or 0.30 mm (Uprobe) to the device axis. Each column's response
  group is set by its x distance from the Region centre: 0 mm → `peak`, 0.2 mm → `mid`, 0.4 mm → `low`,
  further → `off_best`. This moves the location of the simulated stimulus response, with a fall-off away
  from it, as in the A1 region being modelled.

  | Region | Region centre (peak-column x) |
  |---|---|
  | Region 1 | −1.0 mm |
  | Region 2 | 0.0 mm |
  | Region 3 | +1.0 mm |

  The Region 1 and Region 3 layouts are mirror images about the device axis.
- **Replicate.** One Region layout with a random assignment of simulation trials to its grid points,
  on one device. Replicates of a Region share column positions and response groups and differ only in
  which trial each column uses. A DiSc replicate has 200 source columns. The matching Uprobe replicate
  reuses all 200 DiSc columns with the same trials (the layout translated −0.2 mm in map y) plus 16
  Uprobe-only columns, 216 in total.
- **Source column** (`pt###`) = one placed simulation trial. **Col 1-8** = the DiSc electrode columns.
  The two are unrelated.

## Requirements

Python 3.9 or later with:

| Package | Needed by |
|---|---|
| numpy, scipy, pandas, matplotlib | all three notebooks |
| scikit-learn | results (MDS, silhouette) |
| ipywidgets (in Jupyter) | analyze |
| plotly (≥ 6 also needs `anywidget`) | analyze, Section 4c placement picker |
| fcwt | analyze, Section 3c wavelet maps and the Section 4f wavelet mode |

Nothing in this repository imports anything else from it. [`requirements.txt`](requirements.txt)
lists these packages (`pip install -r requirements.txt`).

Memory: processing one DiSc replicate loads the ~10 GB DiSc lead field and holds its scalar lead
field (~3.5 GB, float64) plus a float32 copy, so it needs a workstation with several tens of GB of RAM.
The Uprobe lead field is ~1.9 GB. Section 4 of the analyze notebook reads every per-column file of the
selected replicate (~8.8 GB on disk for DiSc, ~1.7 GB for Uprobe). The results notebook reads the
superposed files only.

## Quick start

1. **Analyse existing data** (for example the published data archive): open
   `NetPyne_3region-analyze.ipynb`, set `DATA_ROOT` to the folder holding the `region*_rep*` folders,
   pick a replicate from the drop-down and run the notebook top to bottom.
2. **Generate new replicates**: open `NetPyne_3region-processing.ipynb` and set, in *User settings*:
   - `DATA_ROOT`: the folder that receives the placement maps and replicate folders. The lead-field
     `.npz` files are read from here too, unless you set `LEADFIELD_DIR`;
   - `SIM_DIR`: the folder of NetPyNE trial folders (`{peak,mid,low,off_best}_trial_{N}`, each with
     `cellsData.pkl` and `simData.pkl`);
   - `DEVICE` (`"DiSc"` or `"Uprobe"`), `region_number` (1-3) and `replicate_number`.

   Then run it once per Region × replicate × device. For each Region/replicate, run DiSc before
   Uprobe, because the Uprobe run builds on the DiSc placement map.
3. **Reproduce the reported figures and values**: open `NetPyne_3region-results.ipynb`, set `DATA_ROOT`
   and run it top to bottom.
4. **Supplemental Uprobe rotation**: `python NetPyne_3region-uprobe_rotation.py all --data-root <DATA_ROOT>
   --sim-dir <SIM_DIR>` (or set `DATA_ROOT`/`SIM_DIR` in the script) after the Uprobe replicates exist.
   `process` and `analyze` can be run separately; see the script's docstring and `--help`. The full run
   reads ~100 trial files of ~12 GB; `--trial-pool 20` builds both orientations from a fixed pool of 20
   trials instead (see the script section below). Nothing under `DATA_ROOT` is modified; pass
   `--out-root <folder>` to keep every new file (replicate folders, pool maps, results) in a separate
   folder.

Paths are only ever set in these settings cells; nothing else in the notebooks refers to a location on disk.

## Data layout

```
<DATA_ROOT>/
├── DISC_MacAc_128e_100um_15mm.npz             DiSc lead field     (read by processing; or in LEADFIELD_DIR)
├── UProbe_yoshi_23e_450OD_100um.npz           Uprobe lead field
├── map-region{R}_rep{N}.npz                   DiSc placement map
├── map-region{R}_rep{N}_Uprobe.npz            Uprobe placement map
├── region{R}_rep{N}/                          DiSc replicate
│   ├── metadata.pkl
│   ├── DiSc-region{R}_rep{N}-superposed.pkl
│   └── DiSc-pt{NNN}-{trial}.pkl               one file per source column
├── region{R}_rep{N}_Uprobe/                   Uprobe replicate (same structure, "Uprobe-" prefix)
├── region{R}_rep{N}_Uprobe_rot90/             rotated-Uprobe replicate (uprobe_rotation.py; "Uprobe_rot90-" prefix)
├── region{R}_rep{N}_Uprobe_p{P}/              pool-mode replicates (uprobe_rotation.py --trial-pool P): published
├── region{R}_rep{N}_Uprobe_rot90_p{P}/          orientation and rotated, built from the same P trials
├── map-region{R}_rep{N}_Uprobe_p{P}.npz, trial_pool_p{P}.json   their re-assigned placement maps and the pool
│                                              (everything uprobe_rotation.py writes goes to OUT_ROOT instead
│                                              when --out-root is given; DATA_ROOT is then read only)
├── figures/analyze/                           PNGs saved from the analyze notebook (FIG_DIR)
├── results/                                   figures, tables and summary from the results notebook
└── results/uprobe_rotation/                   figures, tables and summary from uprobe_rotation.py
                                               (results/uprobe_rotation_p{P}/ in pool mode)
```

### File formats

**Lead field** (`.npz`): `G`, shape (voxels, 6, electrodes), where axis 1 holds the voxel x, y, z
position and the x, y, z lead-field components; `meta`, a dict with `grid_start`, `grid_stop` and
`grid_step` (mm). Voxels are ordered x-major (C order over x, y, z). Both lead fields used here are
151 × 151 × 151 voxels at 0.1 mm.

**Voltage arrays** (pickle). Both hold one NumPy array with axes (time, population group, electrode):

| | Superposed file | Per-column file |
|---|---|---|
| Object | bare `numpy.ndarray` | `dict`, array under key `voltage` |
| dtype | float64 | float32 |
| Shape | (2000, 43, 128) DiSc; (2000, 43, 23) Uprobe | same |

- Units: µV.
- Time base: 10 kHz. The recordings are 200 ms long (2000 samples) with the stimulus at 100 ms.
- The population-group order is `metadata['group_names']` (sorted NetPyNE population names).
- The superposed array is the element-wise sum of the replicate's per-column arrays.
- Per-column files also store the column's placement (`point_number`, `condition`, `trial`, `file_name`,
  `grid_x`, `grid_y` in mm, ...). Uprobe files also store the lead-field depth, rotation and placement
  settings of the run.

**`metadata.pkl`**: dict with `group_names`, `sampling_rate` (Hz), `time_reduce`, `replicate_name`,
`column_placements` (a list of `{point_number, x, y, file_name, condition, trial}`), `n_columns`,
`LF_labels`/`LF_files`/`LF_scales`/`LF_id` (device label = `LF_labels[LF_id]`), `r_min`, `r_max`,
`r_probe`, `grid_spacing`, `x_region_center` and `available_trials`. Replicates written by the current
processing notebook also store the depth, rotation and placement settings (`LF_depth_*`,
`LF_voltage_xy_rotation_*`, `placement_*`, ...). DiSc replicates made by an earlier version lack these
keys; the analyze notebook then uses the device defaults listed under *Conventions*.

**`map-*.npz`**: grid positions (`grid_x`, `grid_y`, mm), `conditions`, `trial_nums`, `file_names`, the
placement settings and the trial numbers that were available per response group.

## Notebooks

### `NetPyne_3region-processing.ipynb`
- **Purpose:** build one technical replicate for one device per run.
- **Inputs:** NetPyNE trial folders in `SIM_DIR` (`cellsData.pkl` segment geometry and populations,
  `simData.pkl` membrane currents `iMembrane`); the device lead-field `.npz`; for Uprobe runs, the
  sibling DiSc placement map in `DATA_ROOT`.
- **Process:**
  1. Load the vector lead field L and convert it to a scalar lead field φ per electrode by solving
     ∇²φ = −∇·L (DST-I Poisson solver, φ = 0 on the grid faces). The sign is checked by rebuilding
     L = −∇φ for electrode 0. The Uprobe φ is rotated 90° in x/y, because its lead field and device are
     oriented differently in the file; this aligns both devices the same way.
  2. Build the placement grid, assign response groups, and draw a random trial for each point, avoiding
     repeats between neighbouring same-group points where possible. Uprobe maps are the DiSc map shifted
     −0.2 mm in y, plus Uprobe-only points. Set `RANDOM_SEED` for a reproducible draw.
  3. For each placed column, map every segment to a lead-field voxel (the morphology is centred on the
     lead-field centre, the depth axis is flipped, and the column's map position is applied as a voxel
     offset) and compute the voltage at each contact as Σ current × φ, separately for each population
     group.
  4. Sum all columns into the superposed recording.
- **Outputs:** `map-<replicate>.npz`, per-column `<device>-pt<NNN>-<trial>.pkl`,
  `<device>-<replicate>-superposed.pkl` and `metadata.pkl`. Placement maps and per-column files are
  reused, not overwritten (after a check that their settings match the run); the superposed file and
  the metadata are rewritten on every run.
- **Optional diagnostics** (Sections 2b-2c): φ heat maps, a single-column test trace, depth-orientation
  checks and a peak-column voxel-range check. They are useful for checking a new lead field and can be
  skipped.

### `NetPyne_3region-analyze.ipynb`
- **Purpose:** interactive analysis and QC of one saved replicate, plus a short summary across several
  replicates.
- **Inputs:** replicate folders in `DATA_ROOT` (superposed pkl, `metadata.pkl`, per-column pkls). The
  device is read from `metadata.pkl`. No lead fields or raw simulation data are needed.
- **Process:**
  - Section 2 loads the replicate and rebuilds per-response-group sums from the per-column files.
  - Section 3 plots MAX/RMS traces, Welch PSD, fCWT wavelet maps, layer RMS and (DiSc) directional RMS,
    for the full replicate and per response group.
  - Section 4 computes 1-300 Hz LFP QC metrics for every source column, with linked viewers: placement
    picker, CSD/trace viewer, subset comparison, spectral, directional, per-channel traces and
    single-column layer RMS.
  - Section 5 compares MAX/RMS traces, PSD and layer RMS across a list of replicates of one device.
- **Outputs:** inline figures. The "Save figure" buttons write 150-dpi PNGs to `FIG_DIR`
  (default `DATA_ROOT/figures/analyze/`), named `<replicate>_4d_csd_viewer.png` and so on.

### `NetPyne_3region-results.ipynb`
- **Purpose:** the cross-device figures and the reported values, computed over every replicate found.
- **Inputs:** replicate folders in `DATA_ROOT` (superposed pkl and `metadata.pkl`).
- **Process:** one pass over each replicate computes per-contact and per-depth band amplitudes, CSD,
  directional profiles and cosine distances between replicates. From these come the depth/direction
  variance split, directional scalars, the gain-versus-pattern split, the per-band region effect and
  depth-sensitivity ratio, laminar sampling counts, and Region separability (MDS, silhouette with a
  label permutation, leave-one-out assignment and the angular-to-radial ratio). Quantities that need
  more than one replicate per Region are reported as not computable when only one is present.
- **Outputs:** in `DATA_ROOT/results/`: nine figures (PNG and vector PDF) covering the Region layouts
  in 2-D and 3-D (plus a stand-alone x/y/z axis indicator for the 3-D view), the DiSc directional
  profiles, LFP/CSD grids for DiSc, inter-column averaged DiSc and Uprobe, MDS, and the Region
  cosine-distance matrices; `tables/` with the underlying CSVs; and
  `results_numbers.csv` plus `results_summary.txt`, each number paired with the statement it supports.

### `NetPyne_3region-uprobe_rotation.py`
- **Purpose:** supplemental test of the Uprobe with its contact face turned by 90° about the shank, so
  that it points along the x axis on which the three Regions differ instead of perpendicular to it.
  Regions 1 and 3 are mirror images about the device axis; the published orientation (contact face
  perpendicular to x) sees both the same way, the rotated one does not.
- **Inputs:** `process` reads the Uprobe placement maps `map-region{R}_rep{N}_Uprobe.npz` (the same
  216 source columns and trials as the published Uprobe replicates), the Uprobe lead field and the
  NetPyNE trial folders; `analyze` reads the superposed file and `metadata.pkl` of the published and
  rotated Uprobe replicates (and of the DiSc replicates, when present, as a reference).
- **Process:** `process` is the processing notebook's Uprobe pipeline with the x/y rotation of the
  scalar lead field changed from k = 1 (face +y of the lead-field grid) to k = 0 (`--facing +x`, the
  default) or k = 2 (`--facing -x`). In the placement-map frame the published face points to −y; the
  rotated face points to −x (towards the Region 1 centre) with the default, or to +x (Region 3) with
  `--facing -x`. Each simulation trial is loaded once and every pending column that uses it is computed.
  `validate` recomputes a few columns of a published Uprobe replicate with k = 1 and compares them with
  the stored files. `analyze` compares the orientations Region by Region: LFP/CSD grids, depth profiles
  of the LFP, CSD, BHA and MUA amplitudes, the rotated / published amplitude ratio per contact and
  overall (paired per replicate), and the Region-separability statistics of the results notebook
  (cosine-distance matrices, MDS, silhouette, mirror-pair test, leave-one-out assignment, gain vs shape).
- **Outputs:** `region{R}_rep{N}_Uprobe_rot90/` replicate folders (same file layout as the Uprobe
  replicates; the metadata also records the contact-face direction in both frames), and in
  `OUT_ROOT/results/uprobe_rotation/`: six figures (`figures/`, PNG + PDF), `tables/` and
  `uprobe_rotation_numbers.csv` / `uprobe_rotation_summary.txt`. `OUT_ROOT` (`--out-root`) defaults to
  `DATA_ROOT`; with a separate folder the published data is only read and every new file (replicate
  folders, pool maps, `trial_pool_p{N}.json`, `results/`) lands in that folder. `analyze` looks for the
  compared Uprobe sets in `OUT_ROOT` (then `DATA_ROOT`) and for the DiSc and published Uprobe references
  in `DATA_ROOT`.
- **Reduced trial pool (`--trial-pool N`):** each published replicate draws its 216 columns from ~70 of
  the 100 trials, so even one replicate per Region needs ~90 trial reads. With `--trial-pool N` the
  script chooses once, from all nine published Uprobe layouts, a fixed pool of N trial folders (per
  condition the trials used by the most columns; pool members per condition weighted by the square
  root of the condition's column count, at least one each; N = 20 gives 3 peak, 4 mid, 4 low, 9
  off-best), re-assigns every column whose trial is outside the pool to the pool trial of its condition
  with the fewest columns so far in that replicate, and computes **both** orientations of every column
  from the same loaded trial. The run therefore reads exactly N trials whatever the number of
  replicates, and the orientation comparison stays paired (identical columns and trials). What differs
  from the published replicates is the smaller set of distinct trials (each trial at more grid points);
  `analyze --trial-pool N` quantifies this in `tables/pool_fidelity.csv` (per-contact LFP pattern
  cosine similarity and gain ratio of the published-orientation pool replicate against the published
  replicate of the same base) and adds the published replicates as a reference set in the separability
  panels. Pool outputs: `region{R}_rep{N}_Uprobe_p{N}/`, `region{R}_rep{N}_Uprobe_rot90_p{N}/`,
  `map-region{R}_rep{N}_Uprobe_p{N}.npz`, `trial_pool_p{N}.json`, `results/uprobe_rotation_p{N}/`.
- **Run notes:** the trial files are ~12 GB each, so `process` is dominated by reading them (100 trials
  for the full set of nine replicates). Trials are read concurrently (`--parallel-loads`, default 3,
  about 25 GB of RAM per concurrent load). Interrupted runs resume from the per-column files already
  written.
- **Reproducing the supplemental (Figure S10):** the rotated and pool-mode replicates are not part of the
  data archive. With the archive as `DATA_ROOT`, the Uprobe lead field and the NetPyNE trial folders,
  run in order:
  1. `python NetPyne_3region-uprobe_rotation.py process --trial-pool 20 --facing +x --data-root <DATA_ROOT> --sim-dir <SIM_DIR> --out-root <OUT_ROOT>`
  2. `python NetPyne_3region-uprobe_rotation.py analyze --trial-pool 20 --data-root <DATA_ROOT> --out-root <OUT_ROOT>`
  3. `python NetPyne_3region-uprobe_rotation_figS10.py --trial-pool 20 --data-root <DATA_ROOT> --out-root <OUT_ROOT>`

  The trial pool is chosen from the Uprobe placement maps present in `DATA_ROOT`, so the reported figure
  (pool drawn from all nine maps) is reproduced exactly only with all nine Uprobe maps.
- **Figure S10 (`NetPyne_3region-uprobe_rotation_figS10.py`):** after `analyze --trial-pool N`, builds the
  two-panel supplemental figure `figures/uprobe_rotation_S10_summary.png/.pdf` in the same results
  folder: (A) the Region-by-Region cosine-distance matrices of the symmetric Uprobe, the rotated Uprobe
  and the DiSc (read from `tables/region_distance_matrix.csv`); (B) LFP amplitude against depth per
  Region for both Uprobe orientations and for the DiSc column facing the same map direction as each.
  The facing of the DiSc columns is determined from the data, not assumed (single-source per-column
  files on four sides of the probe plus the strongest column per Region; written to
  `tables/S10_disc_facing_check.csv`): Col 1 faces map −x (towards Region 1, like the rotated Uprobe),
  Col 7 faces map −y (like the symmetric Uprobe), Col 3 faces +y and Col 5 faces +x. Same
  `--data-root` / `--out-root` / `--trial-pool` as the rotation script; `--disc-columns SYM ROT` overrides.
  Depth placement in panel B follows the LFP/CSD grids of the results notebook: contact index 0 is the
  deepest contact at the bottom of the device range, pitch upwards, even DiSc columns 0.150 mm shallower.
  Ranges: Uprobe 0.00 to +2.20 mm and DiSc −1.18 to +3.32 mm, as in the results notebook
  (`--disc-depth-range` overrides the DiSc range).
  All contacts are drawn; `--depth-range` only sets the axis.

## Conventions

- **Depth axis:** mm, with 0 = top of L1 (pia) and positive = deeper. Cortical layer boundaries are those
  of the NetPyNE A1 model. Each device's contact depth range is `[display_shift, display_shift + span]`
  plus an alignment shift of the contacts to the model's layers:

  | Device | span | display shift | alignment shift | contact depth range |
  |---|---|---|---|---|
  | DiSc | 4.5 mm | −1.38 mm | +0.2 mm | −1.18 to 3.32 mm |
  | Uprobe | 2.2 mm | −0.30 mm | +0.3 mm | 0.00 to 2.20 mm |

  The display shifts differ between devices because each device's lead field is aligned differently to
  the device. Separately, the Uprobe voltages are computed with `LF_depth_compute_shift_mm = −0.3`
  (DiSc 0), which places the lead-field centre 0.3 mm shallower in the column than for the DiSc.
- **Population layers:** groups with a layer digit are assigned to L1-L6. The remaining groups (HTC,
  IRE, IREM, TC, TCM, TI, TIM) are thalamic input populations, labelled `Inputs`.
- **Filters:** 4th-order Butterworth, zero-phase. LFP = 1-300 Hz band-pass, broadband high-frequency
  activity = 80-150 Hz band-pass, MUA = 300 Hz high-pass (to the 5 kHz Nyquist limit), rectified.
  Common average reference is applied to the LFP and band-pass bands, not to the MUA.
- **CSD:** the negated, unnormalised second difference of the LFP along the contacts of one device
  column (not divided by pitch²), so raw values depend on contact spacing. Figures label it `CSD (a.u.)`.
- **Directions (DiSc):** Col k is at channel-group angle (k − 1) × 45°. Polar plots put 0° on the left
  (West) and run counter-clockwise.
- **Terminology:** *Region* = one of the three column layouts; *response group* = peak/mid/low/off_best;
  *source column* = one placed simulation trial (`pt###`); *Col 1-8* = DiSc electrode columns;
  *Uprobe* = the linear laminar probe, written UPROBE in the manuscript.

## Verification

The processing notebook regenerates the archived Uprobe per-column voltages bit for bit from the archived
placement maps, lead field and trial folders; the `validate` stage of the rotation script repeats that
check for a few columns. The results notebook regenerates every number in `results_summary.txt` from the
archived replicates. With replicate 1 alone, the quantities that need more than one replicate per Region
are reported as not computable.

## Citation and license

See [`CITATION.md`](CITATION.md). The code in this repository is released under the MIT license, see
[`LICENSE`](LICENSE).
