# Reproducing the Laya experiments

From a fresh copy of this directory, run `timeout 40m bash setup-run.sh`. It verifies the frozen files, clones Laya at e61e9238bb45e4b75543104b429bff61e9ef8170, creates a virtualenv, downloads the pinned model and runs offline CPU inference. All third-party commands use a cleared environment. Dependencies other than the Laya code and model are not pinned by the setup script; `results/metadata.json` records the versions used.

Then run `python3 evaluate.py` and `python3 verify.py` to calculate and verify the metrics. `baseline.py` reruns the terraphim-grep baseline and requires the original Kimiko workspace at `/workspace/kimiko-workspace`; the saved baseline is included. `recheck.py` repeats six predictions and uses the original path `/workspace/laya-exp/bundle`.

Model weights and virtual environments are not included.

## Publication changes

The Python scripts were edited after the experiments solely to satisfy UBS; see `../PUBLICATION-CHANGES.md`. `frozen.sha256` lists the published scripts. `frozen.sha256.original` is the record frozen for the experiment and matches only after the original scripts are restored. To restore them, work on a copy of the research folder and run `patch -p1 < restore-original-scripts.diff` from its root, then `sha256sum -c frozen.sha256.original` from `experiment/`.
