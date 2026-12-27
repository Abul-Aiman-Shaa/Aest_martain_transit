# ADR-003: Spot-Matched Beam Tracking and Dust-Storm Thermal Resilience

**Status:** Accepted
**Date:** 2026-09-09
**Deciders:** Abul Aiman Shaa

## Why it came up

Two things were carried forward from ADR-001 and ADR-002 as unresolved: actually build `beam_tracking_sim.py`, and quantify the dust-storm risk that got flagged but never sized. A naive diffraction-limited beam turned out to make pointing nearly impossible, and the "near-zero atmospheric loss" claim in the original spec, while true for CO2 gas, says nothing about suspended dust.

## What I picked

I sized the beam spot at about 40% of the receiver diameter instead of minimizing it, which means a smaller, cheaper transmit aperture rather than a tighter one. The receiver has to be a mosaic or tiled PV array with independent cells and bypass diodes, not one monolithic cell, so it still makes power under partial or off-center illumination. Beam safety is a hard, explicit requirement from here on: fail-safe cutoff on loss of retroreflector lock with OFF as the default state, exclusion zones sized to worst-case flux, independent range-gating before the beam fires.

For dust, I adopted tau=0.5 as the normal-operations design margin for all future power-budget work, replacing the implicit tau=0 that Modules 1-3 had been running on. At storm-level optical depth (tau≥2) I'm treating the link as a full outage, not derated, for both tiers. And I re-sized the PCM/MLI night-survival system from ADR-002 against a 3-sol (73.8 hour) zero-beam storm target instead of just a night.

## Numbers and trade-off

A diffraction-limited spot at 10km from a 30cm aperture is only about 6cm wide against a 1.5m receiver, which needs single-digit-microradian pointing. Spotting at 40% of the receiver diameter instead gives roughly 45 microradians of real tracking margin, 15 to 50 times more forgiving, at a manageable flux cost of single digits to tens of W/cm². Corridor hand-off (FSM slew rate, acquisition time) checks out comfortably against commercial hardware at any plausible hub standoff, provided the assumed 500m hub-to-hub overlap zone holds up against real terrain, which it hasn't been checked against yet.

Background dust at tau=0.3-0.5 already costs 26-39% of beam power, something none of Modules 1-3 budgeted for. Storm-level tau (2 or higher) means 86% to 99%-plus loss, which is why I'm calling it a full outage rather than a derated link; fission hubs solve the "hub still has power" half of the problem but not the "beam can't get through" half. The 3-sol storm-safing target at U≤0.10 W/m²K comes out to roughly 130kg of PCM, up from the day/night baseline of about 31kg. The same 3-sol target at U=0.15 nearly triples that to about 194kg, which is why insulation quality, not just adding PCM mass, is the highest-leverage thermal lever here.

## What would change my mind

If real terrain data (MOLA/HiRISE) shows the 500m hub-to-hub overlap zone doesn't hold on actual candidate corridors, the hand-off tracking conclusion needs re-checking, not just the route plan. If a real NIR-specific dust optical depth dataset comes in meaningfully different from the visible-wavelength tau=0.5 figure borrowed here, the whole power-budget margin needs re-deriving.

## Action items

1. [ ] Re-derive Modules 1-3's power budgets at a tau=0.5 dust margin (currently implicit tau=0).
2. [ ] Get a real NIR-specific Mars dust optical depth dataset and validate the assumed visible/NIR attenuation ratio.
3. [ ] Bring MOLA/HiRISE terrain data into the repo for real line-of-sight chain and viewshed validation (`docs/route_planning.md`).
4. [ ] Write a receiver-ports hardware spec incorporating the mosaic/tiled PV array requirement from this ADR.
5. [ ] Draft an initial beam-safety case, including interlock response times and exclusion zone sizing.
