# AEST: Active Energy Supplied Transit

## What this is

I'm modeling a Mars transit network that never carries a chemical battery: power comes from a fission plant, through trackside coil clusters, into a vehicle by near-field inductive coupling, with a steel flywheel bridging the gaps. None of this is built or flight-qualified. It's simulation code, decision records, and a couple of things I'm trying to measure on a bench.

## Why I dropped Gen 1 for Gen 2

- The PV-efficiency gap never closed. Gen 1 assumed 45-60% conversion at 975nm; the best real field demo (DARPA POWER, 2025) hit 20-25%. A 2x swing on every downstream number, and literature searching won't fix it (ADR-004, ADR-005).
- A dust storm doesn't dim Gen 1's laser link, it kills it: tau=5 is 99.3% power loss, a full outage. Gen 2's magnetic coupling doesn't notice dust at all.
- Gen 1's thermal load was spiky: a 10m² radiator plus 67.9kg of day-side PCM for the dock-charging spike, plus historically ~130kg more for storm-safing. Gen 2's load is a flat trickle instead: ~2m² radiator, no PCM.
- Shortening Gen 1's beam hops to survive storms isn't free: ADR-005 shows roughly 2.5x more reactor units for the same corridor length.
- Inductive coupling sidesteps beam-tracking entirely: no FSM, no LiDAR lock, no dust-shielded optics. Coil clusters bridged by a flywheel are simpler, though the range per cluster is much shorter.

## Key tables

Straight from `scripts/generate_readme_artifacts.py`. Nothing here is hand-typed.

**Table A: Gen 1 vs Gen 2**

| Metric | Gen 1 | Gen 2 |
|---|---|---|
| Chain efficiency, best case | 52.5% | 54.4% (unvalidated placeholder) |
| Chain efficiency, conservative case | 21.9% | 38.2% |
| Storage tech | Graphene supercap (SkelCap D60) | Steel flywheel (ISRU steel) |
| Storage specific energy | 6.8-11.1 Wh/kg | 2.8-10.6 Wh/kg |
| Radiator area | 10.0 m² | 1.99 m² |
| Day-tier PCM mass | 67.9 kg | 0 kg |
| 3-sol storm PCM mass | 55.9 kg (older ADR-003 figure was ~130kg, superseded) | 0 kg |

![Table A](docs/figures/table_a_gen1_vs_gen2.png)

**Table B: coil-cluster pitch sweep**

| Pitch (m) | Gap energy (Wh) | % of 1km-design bank | Clusters/100km | Al winding mass/100km (kg) |
|---|---|---|---|---|
| 250 | 53.8 | 8.3% | 371 | 150.3 |
| 500 | 107.5 | 16.7% | 193 | 78.2 |
| 1000 | 215.1 | 33.3% | 99 | 40.1 |
| 2000 | 430.1 | 66.7% | 50 | 20.3 |

![Table B](docs/figures/table_b_pitch_sweep.png)

**Table C: dynamic coupling efficiency sweep**

| Coupling | Grid-to-wheel efficiency | Status |
|---|---|---|
| 0.25 | 20.9% | |
| 0.45 | 37.7% | |
| 0.65 | 54.4% | design value, unvalidated |
| 0.85 | 71.2% | |

![Table C](docs/figures/table_c_coupling_sweep.png)

## How to run it

```
git clone <this-repo-url>
cd aest-mars-transit
pip install matplotlib
python3 scripts/verify_consistency.py
python3 scripts/generate_readme_artifacts.py
```

`verify_consistency.py` checks energy conservation and whether live numbers match the ADRs. `generate_readme_artifacts.py` prints the tables above and drops matching PNGs into `docs/figures/`.

## Where this could break

- The 65% dynamic coupling value is bracketed by two ORNL data points, not a measured curve (ADR-006 Action Item #2).
- ISRU steel's tensile strength and fatigue life are uncharacterized. The flywheel budget runs on a 400-1500 MPa sweep, not a measured sample (Action Item #3).
- No coil operating frequency is picked anywhere, blocking eddy-current loss and tuning-capacitor sizing (`docs/gen2_physics_checks.md`).
- Feeder cable loss and cold-soak survival for trackside electronics are scoped but not wired into any script. Heating alone could add 1.4-6.6 kWh per 100km-corridor-night.
- Per-cluster power electronics are uncosted. Module 9 only prices the conductor, probably not the expensive part.

## Tools

I used AI tools, Claude included, to scaffold scripts and clean up formatting. The design calls, sanity checks, and bench work are mine.

## License

MIT (see `LICENSE`).
