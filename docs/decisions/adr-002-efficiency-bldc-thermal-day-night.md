# ADR-002: Efficiency Chain Upgrade, BLDC Direct-Drive, and Day/Night Thermal Survival

**Status:** Accepted
**Date:** 2026-09-09
**Deciders:** Abul Aiman Shaa

## Why it came up

Three things needed deciding together rather than left open: whether graphene supercaps stay (confirming ADR-001's Option C rejection), how to improve overall chain efficiency, and how to handle the Martian night, which the original spec never addressed at all, only the day-side heat-rejection problem. Working through these together turned up a deeper issue in ADR-001's own dock-power number: it assumed beam power must instantaneously match peak wheel power, which is the wrong model once a supercap bank exists as an energy buffer. Fixing that modeling error mattered more than any single component swap.

## What I picked

BLDC in-wheel direct-drive traction motors, dropping the gearbox entirely. That raises raw efficiency a little (93% single-stage against roughly 90% for motor-plus-gearbox) but more importantly removes a lubricant cold-tolerance failure mode: gearbox grease has to stay functional from -125°C to +50°C, and that's a real, historically documented risk the original spec never touched. Peak torque at low speed becomes a real constraint for in-wheel BLDC, but it's solved, mature commercial technology already (EV in-wheel motors, robotics), not a research risk.

I re-derived dock-hub reactor sizing against the right physical model: the supercap bank supplies peak power by discharging, so the beam only needs to satisfy average energy replenishment over a chosen dwell time, not match peak power in real time.

For night survival, in order of preference: park within fission-hub corridor coverage and keep the trickle beam running at token wattage through the night (free, since ADR-001 already picked fission hubs that don't care about daylight); let the day-sizing PCM buffer double as a night thermal battery, since it's already charged from the day's dock heat; and, only as a contingency, a radioisotope heater unit for vehicles whose mission profile needs routine overnight stays outside corridor coverage. I explicitly did not make an RHU standard equipment on every vehicle. At fleet scale that's a real cost, licensing, and launch-safety liability for a problem the first option already solves on-corridor, and off-corridor sorties are already time- and range-bounded.

## Numbers and trade-off

Chain efficiency goes from 39.8% (v1) to 43.75% (v2): InGaAs PV unchanged at the 45-50% target's upper end (50%, still unvalidated against a real cell), supercap round-trip unchanged at 97%, power electronics up from 95% to 97% (SiC/GaN controllers), traction up from 90% (generic motor+gearbox) to 93% (BLDC direct-drive). That's +3.9 points, real but modest on its own.

The bigger move is the dock-power correction. Re-sized against energy replenishment instead of peak power (`supercap_sizing.py`), a 150kg bank at roughly 20Wh/kg (3.0kWh) with a 30-minute full recharge needs about 13.7kW optical, roughly 37.7kWe of hub electrical demand, and about 4.7 Kilopower-class units, down an order of magnitude from v1's ~49 units. The gap exists entirely because the old number was answering the wrong question.

On the day side, the dock session's waste heat (about 6.9kW over 30 minutes) exceeds what a 6m² radiator can reject in real time, so a ~31kg PCM buffer (paraffin or salt-hydrate class, ~200kJ/kg latent heat) absorbs it and bleeds it back out through the LHP loop during the following corridor leg. At good MLI (U ~0.05-0.10 W/m²K) that same 31kg, ~1.7kWh latent capacity covers a full 12.3-hour night's heat loss (~600Wh) with margin. At worse insulation (U=0.3) it falls short by about 1.9kWh.

## What would change my mind

If a real MLI stack-up design can't actually hit U ~0.05-0.10 W/m²K, the whole dual-use PCM/night-survival story weakens and either better insulation or a supplemental heat source becomes mandatory, not optional. If real PV or supercap datasheet numbers come in meaningfully below the 50% PV / 20Wh/kg targets used here, the dock-sizing numbers in this ADR need re-deriving, not just re-labeling as conservative.

## Action items

1. [ ] Validate the PV efficiency target (50%) and laser wall-plug efficiency (40%) against real component datasheets.
2. [ ] Get real supercap specific-energy data (Wh/kg) from a vendor or lab source. Currently swept parametrically (8-40Wh/kg), not measured.
3. [ ] Define and size a storm-safing scenario (N sols, zero beam) for the PCM and MLI system.
4. [ ] Scope `beam_tracking_sim.py` for corridor hand-off tracking, carried over from ADR-001.
5. [ ] Validate the U ~0.05-0.10 W/m²K MLI target against a real insulation stack-up design.
