## Domain note: engineering/modeling scripts (HEC-RAS, InfoWorks ICM, GIS, data pipelines)

The same method applies when the "app" is a model run or a processing script:

- **Verify skill** = launch the run headless, wait for completion, extract result files, and check them against thresholds (continuity/volume balance, convergence, warning counts, expected ranges, hydrograph shape) — not the agent asserting the run looked fine.
- **Feature map** = reviewer language → model objects, result fields, and the exact check for each ("outfall surcharges early" → node, field, check).
- **Hard checks** = a run package with a failing threshold cannot be marked ready, whatever the summary says. Separate engine/run code from reporting code and check the dependency direction mechanically.
- **Eval set** = seeded-defect models (known wrong invert, missing link, out-of-range roughness) the QC skill must catch, plus clean models it must not flag.
- **One-way door** = any output that feeds a sealed design, permit or floodplain decision. Auto-accept only the programmatically verifiable parts; the engineering judgment stays with the licensed engineer.
