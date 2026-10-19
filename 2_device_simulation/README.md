# NetPyNE simulated device recordings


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

```mermaid
flowchart LR
    SIM[NetPyNE simulation trials<br/>cellsData.pkl / simData.pkl] --> PROC[processing.ipynb]
    LF[Device lead fields<br/>.npz] --> PROC
    PROC --> MAP[(map-*.npz<br/>placement maps)]
    PROC --> REP[(replicate folders<br/>region*_rep*)]
    REP --> AN[analyze.ipynb]
    REP --> RES[results.ipynb]
```

## Concepts

- **Simulation trial.** One NetPyNE run of one cortical column. All trials have the same cells and cell
  positions but different wiring, and therefore different sensitivity to inputs. Trials belong to one
  of four **response groups** (`peak`, `mid`, `low`, `off_best`): cortical-column response groups to a
  given stimulus. Trial folders are named `{group}_trial_{N}`. In the code and data files the response
  group is stored as `condition`.
- **Region.** A layout of source columns around the device. Columns sit on a 0.2 mm grid (outer radius
  1.7 mm, none closer than 0.60 mm (DiSc) or 0.30 mm (Uprobe) to the device axis). Each column's response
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

None of the notebooks import anything else from this repository. [`requirements.txt`](requirements.txt) in
this folder lists these packages (`pip install -r requirements.txt`).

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
├── figures/analyze/                           PNGs saved from the analyze notebook (FIG_DIR)
└── results/                                   figures, tables and summary from the results notebook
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
- **Outputs:** in `DATA_ROOT/results/`: eight figures (PNG and vector PDF) covering the Region layouts
  in 2-D and 3-D, the DiSc directional profiles, LFP/CSD grids for DiSc, inter-column averaged DiSc and
  Uprobe, MDS, and the Region cosine-distance matrices; `tables/` with the underlying CSVs; and
  `results_numbers.csv` plus `results_summary.txt`, each number paired with the statement it supports.

## Conventions

- **Depth axis:** mm, with 0 = top of L1 (pia) and positive = deeper. Cortical layer boundaries are those
  of the NetPyNE A1 model. Each device's contact depth range is `[display_shift, display_shift + span]`
  plus an alignment shift of the contacts to the model's layers:

  | Device | span | display shift | alignment shift | contact depth range |
  |---|---|---|---|---|
  | DiSc | 4.5 mm | −1.38 mm | +0.2 mm | −1.18 to 3.32 mm |
  | Uprobe | 2.2 mm | −0.30 mm | 0 | −0.30 to 1.90 mm |

  The display shifts differ between devices because each device's lead field is aligned differently to
  the device. Separately, the Uprobe voltages are computed with the morphology moved 0.3 mm shallower
  relative to the lead field (`LF_depth_compute_shift_mm = −0.3`; DiSc 0).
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
  *source column* = one placed simulation trial (`pt###`); *Col 1-8* = DiSc electrode columns.
