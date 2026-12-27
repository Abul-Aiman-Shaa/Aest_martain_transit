import math

print("="*78)
print("(a) FEEDER CABLE DISTRIBUTION LOSS -- 40kWe FSP plant, 100km corridor, Al conductor")
print("="*78)
RHO_AL = 2.65e-8      # ohm*m, same value used in coil_infrastructure_costing.py
DENSITY_AL = 2700.0   # kg/m^3, same value used in coil_infrastructure_costing.py
P_TOTAL_W = 40_000.0  # one FSP unit, full rated output committed to one feeder run
L_M = 100_000.0       # 100km corridor, one-way feeder length (worst-case: load at far end)
LOSS_FRACTIONS = [0.05, 0.10]
VOLTAGES = [48, 120, 400, 1000, 3000, 6000]

print(f"\n{'V(DC)':>8} {'I(A)':>10} {'loss frac':>10} {'A_cond(mm^2)':>14} {'cable mass(kg)':>16}")
for f in LOSS_FRACTIONS:
    for V in VOLTAGES:
        I = P_TOTAL_W / V
        # A = rho * P_total * L / (f * V^2)   [derived: P_loss=f*P=I^2*rho*L/A, I=P/V]
        A_m2 = (RHO_AL * P_TOTAL_W * L_M) / (f * V**2)
        A_mm2 = A_m2 * 1e6
        mass_kg = A_m2 * L_M * DENSITY_AL
        print(f"{V:>8} {I:>10.1f} {f:>10.2f} {A_mm2:>14.2f} {mass_kg:>16.1f}")
    print()

print("[Paschen-breakdown note]")
print("Mars ambient ~610 Pa, ~95% CO2. Classical Paschen's law gives a MINIMUM")
print("breakdown voltage at a characteristic pressure*gap (p*d) product -- for air")
print("this minimum sits near p*d ~ 0.5-1.0 Pa*m (order), at only ~300-400V breakdown")
print("potential, and this minimum is a known hazard band for exposed medium-voltage")
print("spacecraft/surface hardware (neither full vacuum nor 1-atm air is the worst")
print("case -- the LOW-PRESSURE MINIMUM is). No source in this repo's literature")
print("review gives the actual CO2-at-610Pa Paschen curve or its minimum (V, p*d) point.")
print("STATUS: OPEN / UNVERIFIED -- flagged, not estimated further without a real source.")

print()
print("="*78)
print("(b) EDDY-CURRENT LOSS -- pickup coil mounted beneath ISRU carbon-steel chassis")
print("="*78)
# Classical thin-plate eddy current loss per unit volume (lamination limit, t << skin depth):
# P_v = (sigma * pi^2 * f^2 * B_pk^2 * t^2) / 6   [W/m^3]
RHO_STEEL_GENERIC = 1.7e-7   # ohm*m, generic mild/carbon-steel handbook value (NOT
                              # ISRU-steel-specific -- that property is uncharacterized,
                              # same open item as ADR-006/007)
SIGMA_STEEL = 1.0 / RHO_STEEL_GENERIC
FREQ_HZ = 85_000.0   # SAE J2954 WPT standard nominal frequency -- ASSUMED; this repo
                      # states NO coil operating frequency anywhere in Modules 6-9 or
                      # the hardware specs. Flagged as a genuine missing parameter.
B_FIELD_T_RANGE = [0.0005, 0.001, 0.005, 0.010]   # 0.5-10 mT, plausible stray-field
                                                     # range at the chassis plate -- NOT
                                                     # sourced from a real coil design
PLATE_THICKNESS_M_RANGE = [0.002, 0.003, 0.005]    # 2-5mm structural steel sheet

print(f"\nAssumed: f={FREQ_HZ/1000:.0f}kHz (SAE J2954 nominal, UNVERIFIED for AEST -- repo states no frequency), generic carbon steel rho={RHO_STEEL_GENERIC:.1e} ohm*m (UNVERIFIED for ISRU steel)")
print(f"\n{'B_pk(mT)':>10} {'t(mm)':>8} {'P_v(W/m^3)':>14} {'P per 0.3x0.3m patch(W)':>26}")
for B in B_FIELD_T_RANGE:
    for t in PLATE_THICKNESS_M_RANGE:
        Pv = (SIGMA_STEEL * math.pi**2 * FREQ_HZ**2 * B**2 * t**2) / 6.0
        patch_area_m2 = 0.3*0.3
        patch_volume_m3 = patch_area_m2 * t
        P_patch_w = Pv * patch_volume_m3
        print(f"{B*1000:>10.2f} {t*1000:>8.1f} {Pv:>14.2f} {P_patch_w:>26.3f}")

print("""
[SYNTHESIS]
Even at the low end of this swept range (0.5mT, 2mm plate), eddy-current
heating in a steel chassis patch directly under the coil footprint is a
real, nonzero, continuous loss term -- and at the high end (10mT, 5mm) it
is tens of watts per 0.09 m^2 patch, i.e. potentially comparable to or
exceeding the entire vehicle-side receiver+rectifier loss budget (965W
total, Module 8) if the coupling footprint is larger than one small patch.
This loss term is PRESENT IN ZERO of this repo's efficiency or thermal
models (Modules 6 and 8 treat 100% of transfer loss as
receiver-coil+rectifier, with no chassis-eddy-current term at all).

Real WPT pad designs (ORNL/SAE-class, cited in docs/literature_review.md
section 12) universally place a ferrite flux-guide plus a non-ferrous
(often aluminum) eddy-shield BETWEEN the receiver coil and any conductive
vehicle structure for exactly this reason -- but this repo's literature
review does not include shield-mass or shield-efficacy data, so the mass
penalty of adding that shield is OPEN, not estimated here with invented
numbers.
""")

print("="*78)
print("(c) COLD-SOAK SURVIVAL -- per-cluster inverter + resonant tuning capacitors")
print("="*78)
STEFAN_BOLTZMANN = 5.670374419e-8
MLI_EFF_EMISSIVITY = 0.02           # reused from thermal_management_gen2.py for consistency
MARS_AMBIENT_NIGHT_K = -125.0 + 273.15
MARS_NIGHT_HOURS = 12.3             # reused from thermal_management_gen2.py
BAY_TARGET_C = -40.0                # reused "commercial" baseline from thermal_management_gen2.py

enclosure_area_m2 = 0.42   # ASSUMED small trackside box ~0.3x0.3x0.2m -- no repo source,
                            # no coil-cluster enclosure spec exists anywhere in this repo
t_bay_k = BAY_TARGET_C + 273.15
q_loss_w = MLI_EFF_EMISSIVITY * STEFAN_BOLTZMANN * enclosure_area_m2 * (t_bay_k**4 - MARS_AMBIENT_NIGHT_K**4)
wh_per_night = q_loss_w * MARS_NIGHT_HOURS

print(f"\nAssumed enclosure area {enclosure_area_m2}m^2 (UNVERIFIED -- no coil-cluster enclosure spec in this repo)")
print(f"Active-heater power to HOLD {BAY_TARGET_C:.0f}C against Mars night ambient "
      f"({MARS_AMBIENT_NIGHT_K-273.15:.0f}C), same MLI quality (eps*={MLI_EFF_EMISSIVITY}) as the vehicle:")
print(f"  Q_heater = {q_loss_w:.2f}W continuous  ->  {wh_per_night:.1f}Wh per cluster per night")

for label, n_clusters in {"1km spacing": 99, "500m spacing": 193, "200m spacing": 455}.items():
    total_wh = wh_per_night * n_clusters
    print(f"  {label:<14}: {n_clusters} clusters/100km -> {total_wh/1000:.2f}kWh/night "
          f"total infrastructure keep-alive heater energy per 100km corridor")

print(f"""
[PASSIVE case -- no heater]
coil_cluster_spec.md requires fail-safe DEFAULT-OFF energization: a cluster
with no vehicle overhead draws no transfer power and (per this repo) has no
stated standing/idle dissipation of its own. With zero internal heat
generation, an unheated enclosure has no equilibrium floor above ambient --
it cold-soaks toward {MARS_AMBIENT_NIGHT_K-273.15:.0f}C over a full night. Standard
commercial power electronics (IGBT/MOSFET gate drivers, electrolytic or film
resonant-tuning capacitors) are commonly rated only to about -40C operating,
some down to -55C storage -- NONE are COTS-rated anywhere near -125C.
Passive (unheated) survival at the Mars night low is therefore a FAIL
against standard commercial component ratings, not a close call. Aerospace-
qualified cold-rated parts exist (same category of Earth-sourced,
higher-cost dependency already flagged for AMB control electronics in
ADR-007) but are not currently specified anywhere in this repo.

[WHAT THIS MEANS FOR THE REPO]
This repo's only power-budget model (Module 6) sizes the FSP plant against
MOVING-VEHICLE fleet draw. Trackside infrastructure keep-alive heating is a
real, separate, continuous standing load that scales with CLUSTER COUNT
(not fleet size) and is currently absent from every sizing calculation in
this repo -- the same class of gap as feeder cable loss (a) above.
""")
