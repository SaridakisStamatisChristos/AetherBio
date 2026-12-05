# AetherBio

**Local mathematical systems-biology workstation — release candidate 1.0.0rc1**

> Synthetic mathematical predictions, not empirical biological observations, clinical forecasts or operational recommendations. No sequence design, biological engineering objectives, real pathogen calibration or wet-lab workflows.

```mermaid
flowchart LR
    Editor[Local browser editor] --> SDK[Typed Python SDK]
    CLI[CLI] --> SDK
    SDK --> Core[Model compiler]
    Core --> ODE[SciPy ODE]
    Core --> SSA[Integer-count SSA]
    Core --> Bool[Synchronous Boolean]
    ODE --> Store[Checked immutable results]
    SSA --> Store
    Bool --> Store
    Store --> Visual[SVG / PNG / MP4]
    Store --> Exchange[CSV / NPZ / neutral evidence]
```

| Lab | Models |
|---|---|
| Population | Exponential, logistic, predator–prey, logistic prey, competition |
| Reaction | Fixed-volume elementary mass action, saturation, reversible transfer, catalyst incidence, open networks |
| Stochastic | Explicit integer-count mass action and seeded repeated observations |
| Regulation | Abstract Hill response and synchronous Boolean truth tables |
| Compartments | Hypothetical, dimensionless aggregate teaching models |

## License

Original AetherBio code and authored examples: [Apache-2.0](LICENSE). Dependencies remain separately licensed; see [third-party notices](THIRD_PARTY_NOTICES.md).

## Start

Python 3.11 or 3.12 is the intended initial qualification target. Installation needs wheels; the runtime needs no remote service.

```sh
python -m venv .venv
# Linux: . .venv/bin/activate
# Windows PowerShell: .venv/Scripts/Activate.ps1
python -m pip install .
aetherbio doctor --json
aetherbio examples list
aetherbio new lab --template reversible-transfer
aetherbio run lab/project.json --out run-transfer
aetherbio analyze run-transfer --kind conservation
aetherbio render run-transfer --plot trajectory --out transfer.svg
aetherbio exchange run-transfer --format neutral --out packet
aetherbio serve --workspace workspace --port 8772
```

Visit `http://127.0.0.1:8772`. The editor saves immutable model revisions and executes actual SDK jobs; exported animation uses recorded observations, never inferred event timings. Optional FFmpeg and ffprobe are needed for MP4. The CLI `animate` command also supports numbered PNG frame directories.

See the complete [master handoff](docs/AetherBio-Master-Implementation-Handoff.md), [implementation evidence](verification/release-AF.json), and [limitations](docs/limitations.md). **This is not a qualified v1.0 release.** The A–F evidence ledger governs qualification; G–L remain reserved for later expansion.
