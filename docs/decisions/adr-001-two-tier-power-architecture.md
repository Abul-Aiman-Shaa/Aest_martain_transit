# ADR-001: Two-Tier Optical Power Architecture (Corridor Trickle + Dock Fast-Charge)

**Status:** Accepted
**Date:** 2026-09-08 (accepted 2026-09-09)
**Deciders:** Abul Aiman Shaa
**Project renamed:** MSTN to AEST (Active Energy Supplied Transit).

## Why it came up

Module 1 (`photon_conversion.py` v1) showed continuous drive-while-beaming at the original 50kW wheel-power target needs about 125.6kW of optical power at the receiver and dumps roughly 65.3kW of waste heat the whole time. That's about 98m² of rover radiator to reject it, which doesn't fit on any plausible vehicle. Around the same time the mission profile got set to long-range exploration, not fixed-route transit, and graphene supercaps (chosen for specific power, not specific energy) only run 5-40Wh/kg, capping supercap-only range at tens to low hundreds of km. Single-tier continuous beaming can't do either job.

## What I picked

A two-tier architecture. A corridor-trickle tier (hub towers at 10km-or-less line-of-sight) beams a low, continuous, thermally sustainable power level while the rover drives, indefinitely. A dock tier delivers a full recharge over a bounded dwell time, sized in ADR-002 against energy replenishment instead of peak power. The supercap bank's job changes: burst power above the trickle floor and a bounded sortie range, not carrying the whole mission alone. Range comes from infrastructure reach, not stored energy density, which keeps the zero-chemical-battery premise intact.

I considered single-tier continuous full power (the original spec) and rejected it outright on the 98m² radiator. I also looked at a hybrid Li-ion-capacitor storage option for better specific energy and closed that one fast: it reintroduces the exact cryogenic degradation risk AEST exists to get rid of.

## Numbers and trade-off

With a 4m² rover radiator, the corridor tier works out to roughly 5.1kW optical in for about 2.0-2.3kW continuous at the wheels (full v2 numbers in ADR-002). The 10km transit-tier line-of-sight assumption checks out geometrically: a 2m rover beacon plus a roughly 5.9m hub tower clears 10km of Mars curvature on flat terrain, so the real constraint is terrain masking (craters, dunes, boulders), not planetary curvature. That makes it a route-planning problem, not a physics wall. The trade is infrastructure density against vehicle autonomy: more hubs, closer together, buys more corridor range and less dependence on sortie mode, at the cost of a real hub-to-hub handoff and route-planning problem that didn't exist before.

## What would change my mind

If terrain masking turns out to be severe enough that 10km hub spacing is routinely unachievable on real candidate corridors, the spacing assumption (and the whole hub-density economics in ADR-005) would need redoing. If a chemistry ever solved supercapacitor cryogenic degradation without the capacity penalty Option C implied, the hybrid-storage rejection would be worth revisiting.

## Action items

1. [x] Dock-tier power target resolved in ADR-002, sized against energy replenishment instead of peak power.
2. [ ] Confirm the laser wall-plug efficiency assumption (40% in v2) against a real fiber-laser datasheet.
3. [x] Repo renamed from `mstn-mars-transit` to `aest-mars-transit`.
4. [x] `simulations/supercap_sizing.py` built.
5. [ ] Scope `simulations/beam_tracking_sim.py` for corridor handoff. Not yet built at the time of this decision.
6. [x] Day/night thermal survival addressed in ADR-002 and `thermal_management.py`. Dust-storm storm-safing sizing was a follow-on trade study.
