# ADR-006: Architecture Generation 2, Dynamic Inductive Power Transfer, Centralized Fission, ISRU Carbon-Steel Vehicles

**Status:** Accepted
**Date:** 2026-09-10
**Deciders:** Abul Aiman Shaa

## Why it came up

A major pivot got proposed: reason from Mars-side manufacturing scale instead of Earth-launch-mass economy. Five claims came bundled together: optimize for Mars manufacturing, build vehicles from carbon steel, draw from a centralized fusion reactor core along a side-lane arrangement, drop the supercap bank, and move power through magnetic fields instead of a beam because fields can't be blocked by dust. Two of the five needed a real correction before anything could be built on them; three turned out sound and got adopted, one with a significant geometric correction along the way.

## What I picked

Fusion is rejected, centralized fission adopted. No fusion reactor has reached grid connection anywhere as of 2026, and a Mars deployment would need to be more mature than the very first Earth-grid-connected unit. I'm adopting NASA/DOE's Fission Surface Power program instead: fewer, larger, centralized units replacing Gen 1's per-hub Kilopower tiling.

Field-based transfer is sound, but the geometry needed correcting. Near-field magnetic coupling really is dust-immune, confirming the original intuition, but it doesn't behave like a collimated laser beam: useful coupling range is meters, set by coil diameter, not kilometers. I'm adopting sparse coil clusters (not continuous track) with an onboard flywheel bridging the powerless gaps between them, rather than the literal "discrete stations kilometers apart" picture the original proposal carried over from Gen 1.

A steel flywheel replaces the graphene supercap bank, roughly at parity on energy density, for reasons that have nothing to do with energy density: it's ISRU-manufacturable ordinary steel, its cold-temperature limits are mechanical (bearings, fracture toughness) rather than electrolyte chemistry, and once sized against the real gap-bridging requirement it comes out smaller than Gen 1's 150kg baseline.

Carbon-steel vehicle chassis is adopted, with the Mars steel industry itself stated as a precondition, not something I get to assume already exists. The underlying logic reversal: a vehicle manufactured on Mars never pays the roughly $10,000+/kg Earth-launch penalty to begin with, so optimizing for local, reliable manufacturability over Earth-launch-mass efficiency is a legitimately different, better-justified objective for this vehicle. I'm adopting that reversal as a standing design principle for Gen 2, not a one-off material choice.

## Numbers and trade-off

ORNL has demonstrated static wireless EV charging up to 270kW at 91.3% DC-to-battery efficiency, with a design rule of coil diameter at roughly 3x the magnetic air gap for useful coupling, which puts a vehicle-scale receiver coil's range at meters. ORNL's own dynamic (in-motion) analysis shows coupling dips to about 50% of peak at the midpoint between adjacent coils in the 70%-pitch spacing case, so transfer isn't the flat, constant-efficiency process a tracked laser spot was. Even so, a 1km powerless gap costs only about 215Wh of flywheel energy to cross, trivial against a bank sized in the hundreds of Wh, so cluster spacing from hundreds of meters to a couple of kilometers is viable. Grid-to-wheel chain efficiency: 76.4% static-aligned, 54.4% adopted dynamic design value (flagged, unvalidated), 38.2% conservative dynamic lower bound, against Gen 1's best case of 52.5%. The dynamic design value already beats Gen 1's best case, and there's no PV cell, no quantum defect, no adjacent-wavelength gap left to bridge at all.

Steel flywheel specific energy from first principles (e = K·sigma/rho, K=0.5, 60% real-world discount): 2.8 Wh/kg conservative ISRU-grade, 5.7 Wh/kg good structural steel, 10.6 Wh/kg high-strength steel, against the real graphene supercap range of 6.8-11.1 Wh/kg. Honestly a wash on energy density, not a decisive win, worth saying plainly. Sized against Module 6's actual requirement, the bank comes out to 57-114kg at 500m-1km cluster gaps versus Gen 1's 150kg baseline.

Real cost worth stating plainly: coil-cluster infrastructure is a large-quantity buildout, hundreds to low thousands of units per 100km depending on spacing, a fundamentally different capital profile than Gen 1's few dozen hubs, trading unit complexity for unit count. Whether that nets out cheaper depends on real per-unit coil manufacturing cost, which isn't costed here.

## What carries forward from Gen 1 and what doesn't

Superseded but kept as historical record: 975nm laser beaming and its wall-plug/dust-transmission modeling, InGaAs/VMJ photovoltaic receivers and the whole PV-efficiency-gap question, LiDAR/FSM beam tracking and spot-matching, the graphene supercap bank as primary storage, and Kilopower-tiled per-hub generation scaled to corridor length.

Carried forward and still load-bearing: the two-tier insight that peak power and average power are different problems (now coil-cluster transfer plus flywheel buffer instead of corridor-trickle plus dock), BLDC in-wheel direct-drive motors unchanged, the PCM-plus-MLI thermal architecture unchanged in method though its inputs need re-deriving, fission over any more exotic centralized source upgraded from Kilopower-class to FSP-class, and the underlying project discipline: cite real literature, carry conservative-versus-target scenarios, state costs honestly even when they complicate the original proposal.

## What would change my mind

If real per-unit coil manufacturing costing shows the hundreds-of-units buildout is actually more expensive than Gen 1's few dozen hubs net of unit complexity, the spacing recommendation here needs revisiting with real numbers, not the reactor/flywheel-mass proxy used so far. If ISRU steel's real mechanical properties, once measured, can't support the chassis or rotor loads this ADR assumes, both the chassis and flywheel decisions above need re-opening, not patched around.

## Action items

1. [ ] Re-derive `thermal_management.py` against Gen 2's actual waste-heat sources (coil/rectifier I²R losses, flywheel windage and bearing losses) instead of the Gen 1 PV-receiver model.
2. [ ] Find or commission a real spatially-resolved dynamic coupling efficiency profile, not just the two ORNL bracket points used here, to replace the flagged 65% design-value placeholder.
3. [ ] Characterize real ISRU steel mechanical properties (tensile strength, fatigue life) once a Mars-representative smelting process exists. Both the chassis and the flywheel rotor depend on this.
4. [ ] Decide the cold-temperature flywheel bearing solution (magnetic bearings or an alternative) and its control-electronics dependency.
5. [ ] Cost the coil-cluster infrastructure buildout in real terms (conductor mass, power electronics per cluster, cable run losses) to validate or overturn the spacing recommendation.
6. [ ] Draft a burst-containment safety case for the flywheel bank, parallel to ADR-003's beam-safety requirement.
7. [ ] Revisit whether a hybrid buffer, a small flywheel plus a small supercap, beats either pure option. Not yet evaluated.

## Delivered this round

- `simulations/inductive_transfer_sim.py`, new, Module 6: dynamic inductive transfer chain efficiency, FSP reactor sizing against concurrent fleet size, coil-cluster gap-bridging economics.
- `simulations/flywheel_buffer_sizing.py`, new, Module 7: steel flywheel first-principles specific energy and bank sizing.
