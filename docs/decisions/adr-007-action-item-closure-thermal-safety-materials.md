# ADR-007: Gen 2 Action-Item Closure, Thermal, Bearings, Burst Safety, Coil Material

**Status:** Accepted
**Date:** 2026-09-14
**Deciders:** Abul Aiman Shaa

## Why it came up

ADR-006 adopted the Gen 2 architecture and left 7 explicit action items open. This ADR closes what literature research and first-principles analysis can actually settle. It does not claim to close items that genuinely need physical Mars experimentation; those are restated as open, not quietly dropped. Four new artifacts back it: `thermal_management_gen2.py` (Module 8), `coil_infrastructure_costing.py` (Module 9), `hardware_spec/flywheel_safety_spec.md`, and `hardware_spec/coil_cluster_spec.md`.

## What I picked

Thermal architecture re-derived for Gen 2 (closes item 1). Gen 1's model was built around a PV receiver's waste heat during a rare long dock dwell, plus a 3-sol storm-safing margin. Neither applies: inductive coupling isn't attenuated by dust, so there's no "link goes dark" case to size against at all, and the heat load is continuous (frequent short coil-cluster passes) rather than spiky, so it converts from "buffer a spike with PCM" into "reject a continuous flow with a radiator."

Coil conductor material is aluminum, not copper (partially closes item 5). Copper isn't credibly ISRU-sourceable on Mars, and aluminum is independently the lighter choice for equal electrical resistance anyway, the same physics that makes it standard for terrestrial long-distance transmission.

Flywheel bearings are magnetic, not mechanical (closes item 4). Same reasoning ADR-002 used to reject gearboxes: any oil- or grease-lubricated bearing is a Martian-night failure point. Magnetic bearings have real spacecraft reaction-wheel heritage, though the cost is worth stating plainly: AMB needs continuous power draw and control electronics this repo hasn't sized at AEST's rotor scale, an Earth-sourced dependency the same way the Mars steel industry itself is.

Flywheel burst safety is prevention, not containment (closes item 6). An early instinct was a containment ring, and that doesn't survive contact with real flywheel engineering practice, where containment would multiply weight and cost past the point of being useful storage. I'm going with prevention instead: a design margin and a production speed cap below qualification speed.

A hybrid flywheel-plus-supercap buffer was evaluated and not adopted (resolves item 7). The flywheel alone already covers the gap-bridging requirement with headroom to spare, and a hybrid system would add a second storage technology's entire failure-mode and qualification burden for capability this architecture doesn't currently need.

## Numbers and trade-off

Eliminating storm-safing removes the single largest PCM mass driver in the Gen 1 budget, about 130kg, by itself. The result: a roughly 2m² steady-state radiator against Gen 1's 10m² plus 67.9kg of day-PCM, a night-only PCM requirement (single digits up to about 9kg depending on bay target, unchanged physics from Gen 1), and zero storm-safing mass. One input is still an open placeholder: `VEHICLE_SIDE_TRANSFER_LOSS_FRACTION = 0.50`, a flagged symmetric split with no real source behind it.

Mars crustal copper abundance is around 50ppm against Earth's ore-grade ~10,000ppm, with no confirmed concentrated deposit anywhere. Total aluminum conductor mass across a 100km corridor comes out to a few hundred kg even at the densest spacing evaluated (200m), trivial next to a single 6,000kg FSP unit, confirming conductor material isn't the coil-cluster cost bottleneck. Per-unit power electronics and installation labor, still uncosted, is the real one.

Sandia (SAND2015-10759) states that containment "would multiply the weight and cost... defeating the objective of providing cost effective energy storage." The adopted prevention approach: a design margin of 2.0 (burst stress against maximum allowable operating stress), production rotors capped at 70% of qualification test speed. That also gives Module 7's previously arbitrary `REAL_WORLD_REALIZATION_FRACTION = 0.40` discount a real engineering source to stand on. The flywheel alone covers 57-114kg at the recommended 500m-1km spacing, with headroom over the hybrid-buffer alternative.

## What would change my mind

If a future load case ever shows the flywheel alone falling short of the gap-bridging requirement, the hybrid-buffer rejection in item 7 is worth reopening, not treated as permanently settled. If real cable-run and power-electronics costing (still missing, see open items below) shows aluminum's ISRU argument doesn't actually translate into a cheaper buildout once labor and electronics dominate, the conductor-material decision itself still holds (it's independently the lighter choice), but the broader "coil clusters are cheap" framing would need walking back.

## What's genuinely still open

Two of ADR-006's seven action items can't be closed by literature research alone. Item 2, a spatially-resolved dynamic coupling efficiency profile, is still bracketed by only two ORNL data points (static 91.3%, dynamic midpoint around 50% of peak), not a validated curve, and needs a real test rig or EM simulation. Item 3, ISRU steel's real mechanical and fatigue properties, is directionally supported by lab-stage carbothermic-reduction literature but can't be resolved without real Mars-representative smelting and material testing.

New open items from this round: per-cluster power electronics (inverter, tuning capacitors, control system) are entirely uncosted and likely the real cost driver, not conductor mass; `VEHICLE_SIDE_TRANSFER_LOSS_FRACTION = 0.50` is an unsourced placeholder; AMB control-electronics mass and power draw at AEST's rotor scale is unquantified, with the AMB-versus-PMB trade deferred until real rotor dynamics exist; Mars regolith aluminum's ISRU-extractability at coil-winding scale, as opposed to just being mineralogically present, is unconfirmed; cable-run distribution losses from the FSP plant to each coil cluster aren't modeled anywhere, Module 6's chain efficiency starts after distribution, not before it; and no burst kinetic-energy-versus-occupant-safety-distance analysis exists for crewed variants.

## Delivered this round

- `simulations/thermal_management_gen2.py` (Module 8)
- `simulations/coil_infrastructure_costing.py` (Module 9)
- `hardware_spec/flywheel_safety_spec.md`
- `hardware_spec/coil_cluster_spec.md`
- `docs/literature_review.md`, sections 11 through 16
