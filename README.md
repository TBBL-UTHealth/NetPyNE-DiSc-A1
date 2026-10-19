# NetPyNE-DiSc-A1

## Publication

> **Biophysical modeling reveals how recording geometry shapes representations of cortical activity**
> Journal: *to be added* · Year: *to be added* · DOI: *to be added*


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

## Repository layout

| Folder | Part of the study | Manuscript |
|---|---|---|
| [`1_netpyne_model/`](1_netpyne_model/) | Thalamocortical model simulations and extracellular signal analysis | Figs. 1-3 |
| [`2_device_simulation/`](2_device_simulation/) | Device lead-field sampling of the simulated columns and the cross-device analysis | Fig. 4 |
| [`3_in_vivo_analysis/`](3_in_vivo_analysis/) | Analysis of the macaque DiSc and UPROBE recordings | Fig. 5 |

Each folder is self-contained: nothing imports across folders, and each README gives the requirements,
inputs, outputs and run order for that part. The data for each part lives in its own repository, pointed
to below and at the top of each folder's README.

### 1. NetPyNE model (`1_netpyne_model/`)

NetPyNE/NEURON simulations of the published macaque A1 thalamocortical model under the four
cortical-column conditions. Extracellular potentials are computed with
the NetPyNE line-source forward model at 100 µm laminar spacing, followed by the graded-recruitment
analysis (LFP, CSD, MUA hierarchy) and the population-specific contribution analysis.

*Code to be added by the collaborators who performed this work.*

> **Data repository**
> Name: *to be added* · Contents: *to be added* · DOI/URL: *to be added*

### 2. Device simulation (`2_device_simulation/`)

Three notebooks that project the compartment-level membrane currents of the simulated columns through
finite-element lead fields of the DiSc and UPROBE devices, place the columns into the three Region layouts
with randomised trial assignment (three technical replicates per Region and device), sum them into one
multi-column recording per replicate, and compute the cross-device figures and reported values (band
amplitudes, CSD, directional profiles, cosine-distance matrices, MDS, silhouette and separability).
See [`2_device_simulation/README.md`](2_device_simulation/README.md) for the pipeline, file formats and
conventions.

> **Data repository**
> Name: *to be added* · Contents: placement maps, per-column and superposed voltages for replicate 1 of
> every Region on both devices, and the two device lead fields · DOI/URL: *to be added*

### 3. In vivo analysis (`3_in_vivo_analysis/`)

Analysis of DiSc (six penetrations) and UPROBE (eight penetrations) recordings from the auditory cortex of
two macaques: event-wise MUA energy maps (8 × 8 depth by direction for DiSc, laminar profiles for UPROBE),
Pearson correlation of the broadband-noise map or profile with each tone-evoked one and with their mean,
bootstrap confidence intervals and sign-flip tests, and the descriptive highest-response-tone
classification.

*Code to be added by the collaborators who performed this work.*

> **Data repository**
> Name: *to be added* · Contents: *to be added* · DOI/URL: *to be added*

## Conventions shared across the repository

- **Devices:** DiSc has 8 directional electrode columns (Col 1-8, 45° apart) of 16 contacts each,
  0.300 mm vertical pitch within a column, with even-numbered columns offset by half a pitch. UPROBE is a
  single shank of 23 contacts at 0.100 mm pitch. In the stored arrays, contact index 0 is the deepest
  contact.
- **Column conditions / response groups:** `peak`, `mid`, `low`, `off_best` are the four cortical-column
  conditions of the model. Each has 25 stochastic background-input realizations (trials).
- **Regions:** the three multi-column layouts used for the device comparison, with the peak columns
  centred at x = −1.0, 0.0 and +1.0 mm from the device axis. Regions 1 and 3 are mirror images.
- **Signals:** LFP 1-300 Hz, broadband high-frequency activity (BHA) 80-150 Hz, MUA 300 Hz high-pass and
  rectified; fourth-order zero-phase Butterworth filters. CSD is the negative second spatial difference of
  the LFP along cortical depth, reported in arbitrary units.

## Citation

> **Biophysical modeling reveals how recording geometry shapes representations of cortical activity**
> Journal: *to be added* · Year: *to be added* · DOI: *to be added*

## License

MIT, see [`LICENSE`](LICENSE).
