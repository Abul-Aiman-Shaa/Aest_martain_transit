# Flywheel Buffer: Bearing Selection and Burst-Safety Spec

**Status:** done (v1). Closes ADR-006 action items 4 and 6.
**Depends on:** `simulations/flywheel_buffer_sizing.py` (Module 7), ADR-006.

## 1. Bearing selection: magnetic, not mechanical

Gen 1 already established the reasoning pattern this follows. Mechanical gearboxes were rejected in favor of BLDC in-wheel direct-drive motors specifically to remove the lubricant cold-tolerance failure mode across Mars's -125°C to +50°C range (ADR-002). The flywheel rotor has the same problem in a different place: any oil- or grease-lubricated bearing is a Martian-night failure point.

We're going with magnetic bearings, either active magnetic bearings (AMB) or a hybrid active/passive configuration. This is established, if specialized, technology. Magnetic bearing reaction wheels have real spacecraft heritage going back decades [NASA Technical Reports Server, "Magnetic bearing reaction wheel," NTRS 19760020248], and they remain an active research area for satellite momentum and reaction wheels today.

Worth stating plainly what this costs: an AMB system needs its own control electronics and continuous power draw to maintain levitation. No specific power-draw figure exists yet at AEST's rotor scale; that's an open item, not something fabricated here. The control electronics package is, at least initially, an Earth-sourced component that AEST's ISRU-manufacturability goal (ADR-006) doesn't reach yet, a real, load-bearing dependency carried forward, the same way the Mars steel industry itself is.

Passive magnetic bearings (PMB) were considered as an alternative. They avoid the continuous power draw and control-electronics dependency, but they provide less stiffness and control authority than AMB. Not selected as the baseline here, though it's worth a dedicated trade study once real rotor mass and dynamics are fixed (see open items below).

## 2. Burst safety: prevention, not containment

An early design instinct here was "wrap it in a containment ring," and that doesn't survive contact with real flywheel engineering practice, so it's dropped rather than carried forward. Sandia National Laboratories' flywheel engineering guidance states plainly that "successful containment requires a structure many times more massive than the rotor itself," and that "the incorporation of adequate containment would multiply the weight and cost of the flywheel system defeating the objective of providing cost effective energy storage" [Sandia Report SAND2015-10759].

We're adopting a prevention-based safety philosophy instead, following that same source's recommended practice. The flywheel rotor gets treated as a safety-critical, life-critical component, engineered to avoid burst over the system's operating life rather than expected to fail safely into a containment structure. The design margin is 2.0, the ratio of burst stress to maximum allowable operating stress. And production rotors operate at no more than 70% of qualification test speed, meaning every flight or field rotor gets spun to a higher speed than it will ever see in service during qualification testing, with a real margin held in reserve for the rest of its life.

This directly informs `flywheel_buffer_sizing.py`'s `REAL_WORLD_REALIZATION_FRACTION = 0.40` engineering-margin discount in Module 7. That discount isn't just a generic "real systems underperform theory" placeholder. It's specifically consistent with operating at a fraction of burst-limited tip speed for safety margin, and it's now grounded in a real engineering source rather than an assumed fraction.

## 3. The hybrid buffer question (ADR-006 action item 7): resolved, not adopted

A hybrid flywheel-plus-small-supercapacitor buffer got flagged as unevaluated. The resolution here is quick: the flywheel alone already comfortably covers Module 6's gap-bridging requirement (57-114kg at the recommended 500m-1km spacing) with headroom to spare, and a hybrid system would add a second storage technology's worth of failure modes, qualification burden, and parts-list complexity for a capability this architecture doesn't currently need. Flywheels already excel at burst power, so faster response isn't the gap, and Module 7's parity finding means materially more energy density isn't either. Not adopted. Worth revisiting only if a future finding shows the flywheel alone falling short for some load case not yet identified.

## Open items

1. AMB control-electronics mass, power draw, and Earth-sourcing dependency aren't quantified yet at AEST's actual rotor scale.
2. The PMB-versus-AMB trade study is deferred until real rotor mass and dynamics exist.
3. This spec assumes a single-rotor-per-vehicle design. A multi-rotor configuration, smaller and distributed, might reduce individual-failure consequence at the cost of more bearings and control loops. Not evaluated here.
4. No burst kinetic-energy-versus-vehicle-occupant-safety-distance analysis has been done. The prevention-not-containment philosophy still needs a stated minimum keep-out or mounting-location requirement for occupied vehicle variants, deferred to a future crew-safety-specific pass.
