# ADR-005: Hop-Length Selection and Multijunction (VMJ) Receiver Adoption

**Status:** Accepted
**Date:** 2026-09-09
**Deciders:** Abul Aiman Shaa

## Why it came up

A proposal bundled two claims together: shorten the hub-to-hub beaming distance away from ADR-001's 10km baseline to be "more economical," and raise PV receiver efficiency above 50% through "modular" power beaming with "multiple intake ports," while worrying that the second idea might reopen the beam-pointing complexity ADR-003 had just resolved. They turn out to be independent questions with independent answers, not one architectural change.

## What I picked

For efficiency: a vertical multi-junction (VMJ) receiver, several subcells in series inside one chip fed by one beam, replacing the single-junction assumption from ADR-004. The "multiple intake ports" idea actually maps onto multiple subcells inside one receiver, not multiple transmitters, so it closes the efficiency gap with zero new beam-pointing complexity. I checked the remaining worry directly instead of assuming it away: a smaller, higher-intensity spot needed for the VMJ efficiency band doesn't cost any tracking margin, it actually gains some, since margin scales with receiver-to-spot clearance and that clearance grows as the spot shrinks.

For hop length: I'm adopting roughly 3km as the new baseline hub-to-hub spacing (2-5km as a defensible range), justified specifically by storm-availability economics, not by capital efficiency and not by any claimed link to PV efficiency. I rejected both extremes: 0.5-1km buys only a marginal transmission gain over 3km at 3 to 15 times the hub capital cost, and the original 10km baseline is cheapest but leaves the corridor fully dark during any global dust storm, the single worst failure mode ADR-003 already flagged. I also rejected a literal multi-beam transmitter for closing the efficiency gap. Real literature supports phased-array beaming for mass/redundancy reasons, but it isn't what closes this particular gap and it reintroduces pointing complexity for no benefit here; it's left open as a possible future addition on its own separate merits.

## Numbers and trade-off

`photon_conversion.py` v4 adds `PV_EFF_MULTIJUNCTION_CONSERVATIVE = 0.45` and `PV_EFF_MULTIJUNCTION_TARGET = 0.60` alongside ADR-004's single-junction 0.25/0.50 pair. At the standard 4m² radiator, the multijunction-target scenario delivers about 3500W at the wheels, for the first time enough to cover the assumed 3000W average cruise draw without touching the supercap bank. The multijunction-conservative scenario, about 1909W, doesn't fully close the gap but roughly doubles the single-junction-conservative figure of about 778W. A 16.8cm spot needed to reach 30 W/cm² gives 67 microradians of geometric tracking margin, better than ADR-003's 45-microradian baseline.

On hop length, normal-day transmission barely moves with distance (69.7% at 10km, 89.8% at 3km, 96.5% at 1km), a secondary effect. Storm transmission is the real story: at 10km a global storm (tau_v~5) leaves 1.1% transmission, a full outage; at 3km the same storm leaves about 26%, degraded but alive; at 1km about 64%. But hub capital cost gets worse as hops shorten: Kilopower's 8kWe unit granularity means a 100km corridor needs roughly 40 reactor units at 10km hops, about 100 at 3km, about 300 at 1km, about 600 at 0.5km. The recommended 3km spacing costs roughly 2.5x the hub capital of the 10km baseline, a real, non-trivial cost the original "economical" framing didn't anticipate cutting the other way.

## What would change my mind

If a real dollar-costing exercise (reactor procurement, transmitter optics, structure, Mars launch mass) shows the 2.5x capital multiplier at 3km is actually unaffordable relative to the storm-resilience benefit, the hop-length recommendation needs redoing with real numbers instead of the reactor-unit proxy used here. If 975nm-specific VMJ characterization comes in well below the 45/60% scenarios used here, the trickle-tier self-sufficiency conclusion doesn't hold.

## Action items

1. [ ] Commission or fund 975nm-specific VMJ receiver characterization. Supersedes ADR-004's action item 1, now with a specific target technology.
2. [ ] Decide the target hop length within 2-5km using a real dollar-costing exercise rather than the reactor-unit proxy used here.
3. [ ] Re-evaluate whether a literal multi-beam or phased-array transmitter is worth adding later for redundancy or multi-vehicle servicing.
4. [ ] Write a receiver-ports hardware spec around the VMJ mosaic array, incorporating both the ADR-003 tracking-margin requirement and this ADR's intensity-window finding.
5. [ ] Revisit day/night/storm PCM sizing end to end now that the binding constraint has shifted from the day heat-spike toward night and storm survival under the multijunction dock scenario.

## Delivered this round

- `simulations/corridor_economics.py`, new Module 5: hop-length dust transmission and hub-density economics.
- `simulations/photon_conversion.py` v4, with multijunction PV scenarios.
- `simulations/supercap_sizing.py` v3, with multijunction scenarios threaded through corridor-trickle and dock sizing.
- `simulations/thermal_management.py` v3, with the multijunction dock PCM scenario and the binding-constraint-shift finding.
- `simulations/beam_tracking_sim.py` v2, with the intensity-vs-tracking-margin check.
- `docs/atmospheric_optics.md`, with the hop-length-dependent transmission model.
- `docs/literature_review.md`, items 9 and 10: multijunction receiver literature and Mars dust scale height.
