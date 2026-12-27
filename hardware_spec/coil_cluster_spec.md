# Coil-Cluster Transmitter Spec

**Status:** done (v1). Replaces the Gen 1 `receiver_ports.md` and `transmitter_hub.md` concepts, which were laser/PV-specific and are superseded per ADR-006.
**Depends on:** `simulations/inductive_transfer_sim.py` (Module 6), `simulations/coil_infrastructure_costing.py` (Module 9), ADR-006.

## What a coil cluster is

It's a short sequence of primary (transmit) coils embedded in or alongside the route surface, spaced at 70%-pitch within a cluster, following ORNL's dynamic-charging design practice (ADR-006), and energized by a power cable run back to the centralized FSP fission plant. Unlike a Gen 1 hub, it isn't an independent generation site on its own. Clusters sit hundreds of meters to a few kilometers apart (Module 6), and the onboard flywheel bridges the powerless gap between them.

## Core requirements

The conductor material is aluminum, not copper (Module 9). Copper isn't credibly ISRU-sourceable on Mars, with crustal abundance around 50ppm against Earth's ore-grade roughly 10,000ppm. Aluminum is tied up in common feldspar minerals, abundant in basaltic regolith, and it's also independently the lighter choice for equal electrical resistance regardless of the ISRU argument.

Energization is fail-safe default-OFF. Each coil segment energizes only when a vehicle's presence is confirmed overhead, which parallels Gen 1's beam-safety default-OFF requirement from ADR-003. This matters for both transmission efficiency, since no power gets wasted on empty track, and safety, since there's no standing field where none is needed.

Per-cluster power rating is sized to AEST's per-vehicle grid draw, about 5.5kW at the dynamic-design chain-efficiency scenario (Module 6), not to the SAE J2954 11kW passenger-EV reference, which only serves as a scaling anchor for conductor mass in Module 9. A real coil design would re-derive from AEST's actual power level through FEA, not linear scaling. That's flagged as an open item in Module 9.

Coupling geometry follows ORNL design practice: coil diameter at roughly 3x the magnetic air gap (ADR-006). The vehicle's ground clearance sets the air gap, which in turn sets the minimum practical coil diameter. The vehicle ground-clearance requirement for rough Martian terrain hasn't been reconciled against this constraint yet. That's an open item.

On dust tolerance, near-field magnetic coupling isn't meaningfully attenuated by suspended dust, which is ADR-006's central finding. But slow accumulation of magnetically susceptible dust fines directly on the coil or core surface is a separate, monitorable risk, not a blocking one. Mars dust's bulk saturation magnetization, about 4 A·m²/kg, largely non-magnetic silicate with a minor magnetic fraction, suggests this is a slow degradation mode rather than an acute failure mode, though it hasn't been quantified here.

## What this spec doesn't cover

Power electronics per cluster (inverter, resonant tuning capacitors, control system) are entirely uncosted, Module 9's biggest caveat. The real EM coil design (turns count, ferrite core geometry, frequency) isn't worked out either; this document uses a scaled terrestrial reference design (SAE J2954/WiTricity) rather than a from-scratch design. Structural mounting and the Martian-terrain installation method aren't addressed at all. Cable run distribution losses from the centralized FSP plant to each cluster aren't modeled; `inductive_transfer_sim.py`'s chain efficiency starts at "grid," after distribution, not at the reactor busbar.

A real spatially-resolved dynamic coupling efficiency profile, the single biggest open item from ADR-006's action item 2, still isn't here. This spec relies on the same two-point ORNL bracket (static 91.3%, dynamic midpoint at 50% of peak) rather than a validated curve, and that's a different and much coarser number than anything a bench-scale rig like `hardware_spec/bench_coupling_validation_kit.md` could produce: the bench kit runs at tens of Hz with hand-wound coils, this spec's real coupling happens in the kHz range with a from-scratch EM design. One doesn't substitute for the other.
