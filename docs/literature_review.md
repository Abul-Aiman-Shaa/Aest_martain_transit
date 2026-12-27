# Literature Review: Validating AEST's Open Parameters

Five parameters got flagged across ADR-001 through ADR-003 as assumed or swept rather than measured. This records what the literature search found, with sources, and what changed in the code. More items got added as the architecture evolved, so it's a running record, not a one-time pass.

## 1. Supercapacitor specific energy

Original assumption (v1): a parametric sweep, 8-40Wh/kg, with no real anchor.

The Skeleton Technologies SkelCap D60 curved-graphene ultracapacitor, the market-leading commercial graphene supercapacitor product, specifies 6.8-11.1 Wh/kg gravimetric energy density. [Skeleton Technologies SkelCap product page](https://www.skeletontech.com/skelcap-ultracapacitor-cells)

There are academic claims of much higher density floating around too, 60-100+ Wh/kg, including the widely cited ["Graphene-Based Supercapacitor with an Ultrahigh Energy Density" (Nano Letters, 2010)](https://pubs.acs.org/doi/10.1021/nl102661q), but these are material and cell-level lab results, not validated pack-engineering numbers, so they're aspirational rather than a design baseline.

`supercap_sizing.py` now uses the real 6.8-11.1Wh/kg range as its baseline sweep, lowering sortie-range and dock-energy numbers from v1's speculative 20Wh/kg mid-estimate.

## 2. Supercapacitor specific power

Original architecture spec assumed 10kW/kg. The same SkelCap D60 datasheet specifies 22.1-28.4 kW/kg, up to 80kW/kg in some configurations, 2 to 8 times higher. [Skeleton Technologies SkelCap product page](https://www.skeletontech.com/skelcap-ultracapacitor-cells) Updated in `supercap_sizing.py`. This strengthens the existing finding that peak power is never really the bank-sizing constraint; real hardware is even less power-limited than assumed.

## 3. Supercapacitor operating temperature, and the architecture's -100C claim doesn't survive this check

Original spec assumed -100C to +50C. Real commercial hardware (SkelCap D60) is rated -40C to +65C. [Skeleton Technologies SkelCap product page](https://www.skeletontech.com/skelcap-ultracapacitor-cells) The best documented cold-temperature research result sits at -75C, a specialized acetonitrile/1,3-dioxolane co-solvent electrolyte, but capacitance drops to about 50% of room-temperature value there, with increased ESR cutting power too. [NASA Tech Briefs / NTRS 20090011272, "Low-Temperature Supercapacitors"](https://ntrs.nasa.gov/api/citations/20090011272/downloads/20090011272.pdf) No source supports -100C operation for any supercapacitor chemistry.

This is a genuine correction to the architecture's own spec, not a refinement of an AEST assumption. `thermal_management.py` now uses -40C as the baseline bay-temperature target, matching real hardware, and reports -75C as an explicit "aggressive R&D" alternative with its capacity penalty stated plainly. The original -100C figure should be considered unsupported until someone finds a contradicting source.

## 4. Laser wall-plug efficiency (electrical to optical)

Design value: 40%, already conservative against industry claims. IPG Photonics, the market-leading fiber laser manufacturer, states wall-plug efficiency "over 50%" for its YLS-ECO high-power CW fiber laser line. [IPG YLS-ECO product page](https://www.ipgphotonics.com/en/products/lasers/high-power-cw-fiber-lasers/1-micron-3/yls-eco-1-10-kw) RP Photonics confirms "best cases ~50%" for high-power fiber lasers generally, diode-pumped solid-state more typically around 25%, thin-disk above 30%. [RP Photonics: Wall-plug Efficiency](https://www.rp-photonics.com/wall_plug_efficiency.html) No action needed; the 40% design value sits comfortably below the roughly 50% ceiling, the intended margin. Confirmed, not changed.

## 5. Photovoltaic receiver efficiency, probably the most consequential finding in this document

v2 assumption: a 48-50% design target, citing the architecture doc's own 45-50% claim.

There's a real gap between lab records and field demonstrations. Lab records at adjacent wavelengths show over 50% at 1064nm at room temperature [Vasil'ev et al., "Optimization of photoelectric parameters of InGaAs metamorphic laser (1064nm) power converters with over 50% efficiency," Solar Energy Materials and Solar Cells, 2021](https://www.sciencedirect.com/science/article/abs/pii/S0927024820303093), and up to 67.5% at 1470nm at 77K liquid-nitrogen temperature only [Photonics 11(2):130, 2024](https://www.mdpi.com/2304-6732/11/2/130). A real outdoor field demonstration, DARPA's POWER program in 2025, delivering 800W over 8.6km, measured only ">20%" optical-to-electrical efficiency at its best case, at shorter distances. [DARPA POWER program news release, 2025](https://www.darpa.mil/news/2025/darpa-program-distance-record-power-beaming)

No 975nm-specific data turned up in either category. 1064nm and 1470nm are the closest matches, a real gap for AEST's actual operating wavelength.

A 50%-versus-20% split isn't a rounding difference; it roughly doubles or halves every downstream power and thermal number. `photon_conversion.py` v3 now carries both as named scenarios, `PV_EFFICIENCY_CONSERVATIVE = 0.25` (rounded up slightly from the demonstrated >20% floor) and `PV_EFFICIENCY_TARGET = 0.50` (the lab-record-supported aspiration), instead of picking one and hiding the uncertainty. All downstream modules (`supercap_sizing.py`, `thermal_management.py`) compute both explicitly. See ADR-004.

## 6. MLI effective emissivity (a bonus finding that corrects the v1 thermal model itself)

v1 assumption: an ad hoc linear "U-value" sweep, 0.05-0.3 W/m²K, not how MLI performance actually gets characterized.

Real spacecraft MLI is characterized by an effective emissivity (eps*) used directly in the Stefan-Boltzmann radiative form. Measured values for real spacecraft MLI, with normal seams, penetrations, and mounting hardware, run eps* = 0.015-0.03 [COBEM 2013 experimental paper, 25-layer Mylar/Dacron MLI](https://www.abcm.org.br/anais/cobem/2013/PDF/1126.pdf); [TTU thesis on MLI blanket performance](https://ttu-ir.tdl.org/server/api/core/bitstreams/c10fabaa-e1b4-40b0-b62b-f166e87480cc/content). A lab-only best case, not realistic for a fielded vehicle, gets down to eps* = 0.005.

`thermal_management.py` v2 replaces the v1 U-value model with the physically correct radiative form, eps* = 0.02 (middle of the real-world range). Night heat-loss numbers came out lower than v1's ad hoc model, even at the warmer, corrected -40C bay target, a genuine improvement that surfaced because the model itself got checked, not just the input numbers.

## 7. Mars dust optical depth (validates ADR-003, with one correction)

ADR-003 assumed background tau = 0.3-0.5, storm tau >= 2 treated as a full outage, with a hedge that NIR might run lower than visible.

Background/clear conditions sit at tau = 0.3-0.5 at 0.67 micron. [JPL DESCANSO, "Martian Dust Storms and Their Effects on Propagation"](https://descanso.jpl.nasa.gov/propagation/mars/MarsPub_sec5.pdf) Global storm conditions run tau = 4-6, locally up to 10, corroborated by the [2018 Mars global dust storm](https://en.wikipedia.org/wiki/2018_Mars_global_dust_storm) record (tau up to 5, locally 10-plus) that ended Opportunity's mission. On wavelength dependence, contrary to the ADR-003 hedge, the MSL optical-depth record paper found "visible and near-infrared optical depth ratios do not typically vary much for Mars's dust." [arXiv:2309.07378, MSL record of optical depth measurements](https://arxiv.org/pdf/2309.07378)

The tau = 0.5 normal-ops margin and tau >= 2 storm-outage threshold are confirmed by an authoritative NASA/JPL source and need no change. The implicit "NIR gets a discount" hedge is removed: apply the same tau to 975nm as to visible measurements.

## 8. Mars terrain elevation data (a methodology question, not a single value)

MOLA global topography is public through USGS Astrogeology and NASA PDS at 463m/pixel, with a MOLA+HRSC blended product at 200m/pixel in some regions. [USGS Astrogeology: Mars MGS MOLA DEM 463m](https://astrogeology.usgs.gov/search/map/mars_mgs_mola_dem_463m); [USGS Astrogeology: Mars MGS MOLA-MEX HRSC Blended DEM 200m](https://astrogeology.usgs.gov/search/map/mars_mgs_mola_mex_hrsc_blended_dem_global_200m)

200-463m/pixel is far too coarse for meter-scale terrain features (boulders, ridges, crater rims) that matter for a 2m-tall rover beacon's line-of-sight at hub spacing of a few km. HiRISE-derived stereo DEMs reach about 1m/pixel but only for specifically targeted campaigns, not globally; a real siting effort needs new targeted HiRISE coverage of candidate routes. Recorded in `docs/route_planning.md` as the next step once candidate sites are chosen, not resolved here.

## 9. Multijunction (VMJ) receiver efficiency, the "modular beaming" question resolved

Prompted by the original proposal to close the PV-efficiency gap (item 5) through "modular" power beaming with "multiple intake ports."

The real mechanism is a receiver-chip technology, not a multi-beam architecture. One device reaches 65-67% efficiency at 30-75 W/cm², still above 64% at 160 W/cm², up to 242 W/cm² on small devices, at 808-811nm, GaAs, six series-connected subcells in one receiver chip, room temperature. It trades photocurrent for voltage across the subcells to avoid I²R losses that limit single-junction converters at high intensity. ["65% Efficient Multijunction Photovoltaic Laser Power Converters Operating over 150 W/cm²," Photonics 13(3):246](https://www.mdpi.com/2304-6732/13/3/246)

Critically, this isn't just a high-intensity result. A companion device from the same VMJ family demonstrated 59.4% efficiency at only 10W input with the beam covering about 7% of chip area, 60% at 20W with about 22% coverage, 61% at about 35% coverage, with "relatively minor" penalties for a smaller, peaky beam. A second device, InP at 1470nm, showed only 1.8% relative efficiency variation across 23-88% illumination coverage. ["Vertical Multi-Junction Laser Power Converters with 61% Efficiency at 30W Output Power and with Tolerance to Beam Non-Uniformity, Partial Illumination, and Beam Displacement"](https://www.researchgate.net/publication/373205649)

Corroborating results at other wavelengths: 66.5% at 21 W/cm² ["Photovoltaic laser power converters producing 21 W/cm² at a conversion efficiency of 66.5%," Cell Reports Physical Science](https://www.cell.com/cell-reports-physical-science/fulltext/S2666-3864(24)00568-X), and over 50% in the short-wavelength infrared ["Multi-junction laser power converters exceeding 50% efficiency in the short wavelength infrared," Cell Reports Physical Science](https://www.cell.com/cell-reports-physical-science/fulltext/S2666-3864(25)00209-7).

This resolves the original worry directly: the efficiency mechanism is internal to a single receiver chip, not multiple separately tracked beams, and is robust to low intensity and partial/off-center illumination. AEST doesn't need a second beam or a reopened tracking-margin trade. See `simulations/beam_tracking_sim.py` Module 4 for the check that a spot small enough to enter the peak efficiency band actually improves geometric tracking margin against ADR-003's baseline.

Still open: no 975nm-specific multijunction data exists anywhere, 808nm and 1470nm the closest analogs, and these are lab test-cell results, not a fielded mosaic tested under dust, thermal cycling, and radiation. `photon_conversion.py` v4 adds `PV_EFF_MULTIJUNCTION_CONSERVATIVE = 0.45` and `PV_EFF_MULTIJUNCTION_TARGET = 0.60` as a second scenario pair, not a replacement for the single-junction pair. See ADR-005.

## 10. Mars dust vertical scale height, needed to model hop-length effects

The Martian atmosphere's dust vertical scale height has "an average value of 11.1 km," used in Mars Exploration Rover mission analysis to convert dust column measurements into a density-versus-altitude profile. [NTRS 20160013317](https://ntrs.nasa.gov/api/citations/20160013317)

`docs/atmospheric_optics.md` and `simulations/corridor_economics.py` (Module 5) use this to convert vertical column optical depths from item 7 into a horizontal near-surface extinction coefficient, enabling a real hop-length-versus-dust-transmission model instead of applying the vertical column value directly. See ADR-005 for the resulting hop-length recommendation.

## 11. Fusion versus fission for a centralized Mars power source (ADR-006)

Prompted by the original proposal of a "centralized fusion reactor core."

No fusion reactor has been connected to an electrical grid anywhere as of 2026. The most advanced private programs, Commonwealth Fusion Systems' SPARC and Helion, target first grid connections in the late 2020s to early 2030s, on Earth, with the industry estimating tens of billions more needed before a first commercial plant. ["The State of Fusion Energy in 2026," Earth911](https://earth911.com/eco-tech/the-state-of-fusion-energy-in-2026-real-reactors-real-grids-real-caveats/)

Adopted NASA/DOE's Fission Surface Power (FSP) program instead: 40kWe per unit, under 6 metric tons, 10-year design life, explicitly scoped by NASA to extend from lunar demonstration to Mars. ["NASA's Fission Surface Power Project Energizes Lunar Exploration," NASA Glenn](https://www.nasa.gov/centers-and-facilities/glenn/nasas-fission-surface-power-project-energizes-lunar-exploration) See ADR-006.

## 12. Dynamic inductive (wireless) power transfer for moving vehicles

ORNL has demonstrated static wireless EV charging up to 270kW, and validated 91.31% DC-input-to-battery efficiency at 120kW in its 200kW dynamic-charging system design. ["Design and Analysis of a 200 kW Dynamic Wireless Charging System for Electric Vehicles," ORNL](https://www.ornl.gov/publication/design-and-analysis-200-kw-dynamic-wireless-charging-system-electric-vehicles); ["Polyphase wireless power transfer system achieves 270-kilowatt charge," ORNL](https://www.ornl.gov/news/polyphase-wireless-power-transfer-system-achieves-270-kilowatt-charge-sets-another-world)

The critical geometry finding comes from ORNL's own dynamic (in-motion) analysis: coupling drops to about 50% of peak at the midpoint between adjacent primary coils (70%-pitch spacing case), with a design rule of coil diameter at roughly 3x the magnetic air gap for useful coupling. ["ORNL Experience and Challenges Facing Dynamic Wireless Power Charging of EV's"](https://www.osti.gov/servlets/purl/1265561)

This is what forced the sparse-hub Gen 1 geometry to be corrected into dense coil clusters bridged by an onboard flywheel. See decision 2 of ADR-006 and `simulations/inductive_transfer_sim.py`.

## 13. Mars regolith carbothermic reduction to iron and steel (ISRU)

Active 2025-era lab research demonstrates pure iron formation (around 1000°C) and liquid iron-silicon alloy formation (around 1400°C) from Mars regolith simulant, using atmospheric CO2 as the reducing carbon source. ["How to make metals from Martian dirt," CSIRO](https://www.csiro.au/en/news/All/Articles/2025/August/Metals-out-of-martian-dirt); ["Iron (alloy) extraction on Mars through carbothermic reduction of regolith," ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0094576525002814); ["Metals extraction on Mars through carbothermic reduction: MGS-1 simulant characterization," ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0094576525002498)

Still open: this is explicitly lab-simulant-only. No real-Mars-surface demonstration exists, and the mechanical (tensile and fatigue) properties of the resulting product are uncharacterized against structural or flywheel-rotor requirements. Adopted as the chassis and flywheel rotor material with this precondition stated plainly, not assumed resolved. See decision 4 of ADR-006.

## 14. Martian dust magnetic properties: does dust interfere with inductive coupling?

Martian dust contains a magnetic mineral component, probably maghemite (γ-Fe2O3), directly studied by the Viking, Pathfinder, and MER magnetic-properties experiments. Measured bulk saturation magnetization comes out to only about 4 A·m²/kg, low relative to pure magnetic iron oxides (magnetite ~92-100 A·m²/kg, maghemite ~60-80 A·m²/kg), consistent with dust being dominated by non-magnetic silicates with just a minor magnetic fraction. ["Magnetic Properties Experiments on the Mars Pathfinder Lander," Science](https://science.sciencemag.org/content/278/5344/1768)

Reassuring for near-field magnetic coupling: bulk dust is only weakly magnetic and unlikely to meaningfully perturb the field. Flagged as a slow, monitorable risk rather than an acute blocking one, in case magnetic fines accumulate on coil surfaces over time. Not quantified further here. See `hardware_spec/coil_cluster_spec.md`.

## 15. Flywheel physics: specific energy, and burst-safety engineering practice

Specific energy is a strength-to-density question, not a material-name question. Flywheel theoretical specific energy follows e = K·sigma/rho, K a rotor-shape factor, with real engineered systems achieving only a fraction of this ceiling. Commercial systems commonly cite around 11 Wh/kg against composite theoretical maxima of 100-130-plus Wh/kg. ["Flywheel energy storage," Wikipedia](https://en.wikipedia.org/wiki/Flywheel_energy_storage)

Burst containment is a dead end, with prevention the real engineering practice: "successful containment requires a structure many times more massive than the rotor itself... [it] would multiply the weight and cost of the flywheel system defeating the objective of providing cost effective energy storage." Real practice treats the rotor as safety-critical, with a design margin of 2.0 (burst stress over max allowable stress) and production units at no more than 70% of qualification test speed. ["SAND2015-10759, Sandia National Laboratories"](https://www.sandia.gov/ess-ssl/publications/SAND2015-10759.pdf)

Magnetic bearing reaction wheels have real spacecraft heritage, a mature if specialized technology line, directly applicable to a cold-tolerant, no-lubricant flywheel bearing. ["Magnetic bearing reaction wheel," NASA NTRS 19760020248](https://ntrs.nasa.gov/citations/19760020248)

`simulations/flywheel_buffer_sizing.py` (Module 7) and `hardware_spec/flywheel_safety_spec.md` use a steel flywheel sizing with a 40% realization-fraction engineering discount, grounded in the Sandia margin and speed-derate practice, magnetic bearings adopted and containment rejected in favor of prevention. See ADR-006 and ADR-007.

## 16. Mars copper versus aluminum ISRU-sourceability

Mars crustal copper abundance is only about 50ppm against Earth ore-grade concentrations of about 10,000ppm, roughly 200 times more dilute, with no confirmed concentrated Mars copper deposit. Aluminum is tied up in common feldspar and plagioclase minerals and is "much more common than copper, by many orders of magnitude" in Mars regolith. ["Copper," Marspedia](https://marspedia.org/Copper)

`simulations/coil_infrastructure_costing.py` (Module 9) evaluates aluminum instead of copper for coil-cluster windings. An independent first-principles check, an equal-resistance mass comparison, confirms aluminum is also the lighter choice regardless of the ISRU argument, the same physics that makes it standard for terrestrial long-distance power transmission. See ADR-007.

## What's still genuinely open

No 975nm-specific data exists anywhere for InGaAs monochromatic PV efficiency. 1064nm and 1470nm are the closest analogs. AEST would need to fund or commission cell-level characterization at the actual operating wavelength to close this.

The PV-efficiency gap itself, 20% demonstrated against 50% lab-record-adjacent, is the single biggest unresolved risk in the whole architecture. Closing it is a hardware R&D program, not something more literature searching can fix.

The -75C aggressive supercap scenario depends on a specific research electrolyte that's NASA-funded but not commercialized. Adopting it as a baseline would be a real technology bet, not a documented product choice.

No 975nm-specific multijunction receiver data exists either, the same fundamental gap as the single-junction case, just with a stronger and more specific mechanism behind the extrapolation now.

And the hub-density economics in `corridor_economics.py` use a "Kilopower reactor units" proxy, not real dollar costing. An actual costing exercise, covering reactor procurement, transmitter optics, structure, and launch mass to Mars, would sharpen or possibly overturn the roughly 3km hop recommendation in ADR-005.
