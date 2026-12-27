# Route Planning: Terrain Line-of-Sight Masking

## What's already validated

ADR-001 checked the 10km transit-tier line-of-sight assumption against planetary curvature only: a 2m rover beacon plus a roughly 5.9m hub tower clears 10km of Mars curvature on flat terrain. That check holds. Mars curvature isn't the constraint here.

## What isn't validated yet

Real Martian terrain isn't flat. Crater rims, dune fields, boulder fields, and channel walls can all break line-of-sight locally at ranges far shorter than the curvature limit, regardless of tower height. A hub sited without checking this can have "10km LOS" on paper and a dead zone 2km out in practice.

## Recommended methodology (a scope note, not yet executed)

Use existing Mars orbital elevation data, MOLA global topography or HiRISE DEMs for candidate corridor regions, to compute a line-of-sight viewshed from each candidate hub site before committing to its placement. This is a standard GIS viewshed calculation, nothing novel.

Prefer topographic highs for hub siting, crater rims and ridgelines, over crater floors or channel bottoms. This is consistent with the tower-height-versus-range relationship already validated in ADR-001: siting on a natural elevation either reduces the tower height needed for a given LOS range, or extends the achievable range for a given tower height.

Treat the hub-to-hub overlap zone assumed in `beam_tracking_sim.py` (500m) as a placeholder, not a validated number. It needs checking against the actual viewshed at each hub pair once real terrain data is brought in, since local masking could shrink or eliminate that assumed overlap entirely.

And corridor route selection should really be a joint optimization between "shortest or most useful path" and "maximizes LOS chain reliability." Choosing for terrain access alone and hoping it works optically afterward isn't the right order of operations.

## Status

This is a placeholder document identifying the methodology and the specific numbers in this repo (hub tower height, the 500m overlap zone) that depend on it. No orbital data has been brought into this repository yet. That's flagged as a concrete next step once real site candidates are chosen, not before.
