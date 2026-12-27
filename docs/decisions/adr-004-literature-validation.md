# ADR-004: Literature Validation of the Five Open Parameters

**Status:** Accepted
**Date:** 2026-09-09
**Deciders:** Abul Aiman Shaa

## Why it came up

ADR-002 and ADR-003 flagged five parameters as assumed or swept rather than measured: supercap specific energy, laser wall-plug efficiency, MLI effective U-value, Mars NIR dust optical depth, and terrain data availability. This ADR records what the literature search actually found (full citations in `docs/literature_review.md`) and what changed as a result.

## What I picked

Supercap specific energy: 6.8-11.1 Wh/kg from the real SkelCap D60 datasheet, replacing the unanchored 8-40Wh/kg sweep. Supercap operating envelope: a genuine correction, not a refinement. -40C to +65C on real hardware, with -75C only available as an aggressive R&D path at a real capacity cost. No source anywhere supports the architecture's original -100C claim, and I'm flagging that as an error in the project's own founding spec, not a modeling choice AEST made on its own. Laser wall-plug efficiency: the 40% design value is confirmed adequate, no change needed. PV receiver efficiency: I'm carrying two scenarios instead of picking one, a conservative field-demonstrated 25% and a target lab-record 50%, because the gap between them is real technology risk, not noise. MLI thermal model: replaced the ad hoc U-value sweep with the physically correct radiative form. Mars dust optical depth: confirmed at background tau 0.3-0.5, storm tau 4-6, and I dropped the "NIR gets a discount" hedge since the literature says visible and NIR ratios don't vary much for Mars dust. Terrain data: MOLA is real but too coarse for meter-scale line-of-sight work; recorded as a scoped next step, not resolved here.

## Numbers and trade-off

The PV-efficiency finding is the load-bearing one. At the conservative 25% end, the corridor-trickle tier's sustainable power roughly halves, from 2333W down to 778W at the wheels on a 4m² radiator, against v2's single-number assumption. Under conservative PV the trickle tier can no longer cover the assumed 3000W average cruise draw on its own, so most of every corridor leg's energy now has to come from the bank instead of the beam unless real PV efficiency lands closer to the target scenario. That makes this the single biggest open risk in the architecture, and it's a hardware R&D question, not something more modeling fixes.

The good news: the corrected radiative MLI model gives lower night and storm heat-loss numbers than the cruder v1 model did, even at the corrected, warmer -40C bay target. And the day-tier PCM buffer, resized for the conservative-PV dock scenario at about 68kg with margin, comfortably covers nightly heat loss and the full 3-sol storm target at the same time, one component doing three jobs. Sortie range comes out lower than v2 claimed too, roughly 10-40km on a 150kg bank against the earlier unvalidated 45-90km, a direct consequence of using the real 6.8-11.1 Wh/kg instead of an optimistic 20Wh/kg placeholder.

## What would change my mind

If 975nm-specific PV characterization ever lands close to the 50% target rather than the 25% conservative floor, the trickle-tier sizing in this whole architecture gets meaningfully easier and some of the bank-dependency conclusions above would need loosening. If it lands at or below 25%, the programmatic question in action item 2 below stops being optional.

## Action items

1. [ ] Commission or fund 975nm-specific InGaAs/graphene PV receiver characterization. Probably the single highest-value validation AEST could do, since no source at the actual operating wavelength exists anywhere.
2. [ ] Decide whether AEST's roadmap targets the 25% conservative baseline (buildable sooner, weaker corridor performance) or commits to closing the gap toward 50% (stronger, real R&D risk). A programmatic call, not something this repo settles by itself.
3. [ ] Evaluate whether the -75C aggressive supercap path is even worth pursuing, given the day-tier PCM already comfortably covers the -40C baseline.
4. [ ] Bring targeted HiRISE stereo imaging into scope once candidate corridor sites are chosen.
5. [ ] Formally correct the -100C claim in any future whitepaper or external-facing document.

## Delivered this round

- `docs/literature_review.md`, new, with full citations for all five parameters plus one.
- `simulations/photon_conversion.py` v3, with dual PV-efficiency scenarios.
- `simulations/supercap_sizing.py` v2, with real SkelCap D60 datasheet numbers.
- `simulations/thermal_management.py` v2, with the corrected radiative MLI model and corrected bay-temperature scenarios.
