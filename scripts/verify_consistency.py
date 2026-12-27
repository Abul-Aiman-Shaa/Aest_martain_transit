#!/usr/bin/env python3
"""
verify_consistency.py
======================================================================
AEST Task 2 — Automated consistency checks for the Gen 2 simulation
suite (Modules 6-9).

Imports the real Gen 2 simulation modules directly and recomputes every
checked quantity from their functions/constants. Nothing here is a
hand-typed snapshot of a prior run's output — if a module's constants
change, these checks re-derive against the NEW values and will fail if
something has drifted out of sync with ADR-006/ADR-007's quoted figures
or with another module's independently-declared copy of the same
constant (see docs/gen2_physics_checks.md for why that
duplication exists and the structural risk it carries).

Prints PASS/FAIL per check with actual vs expected. Exits non-zero if
any check fails.

Run: `python3 scripts/verify_consistency.py` (from the repo root).
"""
from __future__ import annotations
import sys
import os
import math

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_SIM_DIR = os.path.join(_THIS_DIR, "..", "simulations")
sys.path.insert(0, _SIM_DIR)

import inductive_transfer_sim as m6         # noqa: E402
import flywheel_buffer_sizing as m7         # noqa: E402
import thermal_management_gen2 as m8        # noqa: E402
import coil_infrastructure_costing as m9    # noqa: E402

FAILURES: list[str] = []
CHECKS_RUN = 0


def check(name: str, condition: bool, actual, expected) -> None:
    global CHECKS_RUN
    CHECKS_RUN += 1
    status = "PASS" if condition else "FAIL"
    print(f"  [{status}] {name}")
    print(f"         actual={actual}   expected={expected}")
    if not condition:
        FAILURES.append(name)


def main() -> int:
    print("=" * 78)
    print("AEST scripts/verify_consistency.py — Gen 2 simulation suite checks")
    print("=" * 78)

    # -----------------------------------------------------------------
    # [1] Energy-conservation bounds: every efficiency value across the
    # four Gen 2 modules must satisfy 0 < eff < 1 (a physical law, not
    # a module-specific expectation).
    # -----------------------------------------------------------------
    print("\n[1] Energy-conservation bounds (0 < efficiency < 1)")
    effs = {
        "m6.STATIC_TRANSFER_EFF": m6.STATIC_TRANSFER_EFF,
        "m6.DYNAMIC_TRANSFER_EFF_DESIGN": m6.DYNAMIC_TRANSFER_EFF_DESIGN,
        "m6.DYNAMIC_TRANSFER_EFF_LOWBOUND": m6.DYNAMIC_TRANSFER_EFF_LOWBOUND,
        "m6.FLYWHEEL_ROUNDTRIP_EFF": m6.FLYWHEEL_ROUNDTRIP_EFF,
        "m6.MOTOR_EFF": m6.MOTOR_EFF,
        "m6.CHAIN_EFF_STATIC": m6.CHAIN_EFF_STATIC,
        "m6.CHAIN_EFF_DYNAMIC_DESIGN": m6.CHAIN_EFF_DYNAMIC_DESIGN,
        "m6.CHAIN_EFF_DYNAMIC_LOWBOUND": m6.CHAIN_EFF_DYNAMIC_LOWBOUND,
        "m8.MOTOR_EFF": m8.MOTOR_EFF,
        "m8.FLYWHEEL_ROUNDTRIP_EFF": m8.FLYWHEEL_ROUNDTRIP_EFF,
        "m8.DYNAMIC_TRANSFER_EFF": m8.DYNAMIC_TRANSFER_EFF,
        "m8.VEHICLE_SIDE_TRANSFER_LOSS_FRACTION": m8.VEHICLE_SIDE_TRANSFER_LOSS_FRACTION,
    }
    for name, v in effs.items():
        check(f"0 < {name} < 1", 0.0 < v < 1.0, f"{v:.4f}", "(0, 1)")

    # -----------------------------------------------------------------
    # [2] Flywheel speed-limit / design-margin consistency.
    # hardware_spec/flywheel_safety_spec.md (ADR-007 Decision 4): design
    # margin 2.0 on burst stress, production rotors operated at <=70% of
    # qualification speed. Hoop stress in a spinning rotor scales ~ v^2,
    # so a stress margin of 2.0 corresponds to a speed ratio of
    # 1/sqrt(2.0) — these are two statements of the same physical rule
    # and should agree.
    # -----------------------------------------------------------------
    print("\n[2] Flywheel speed-limit / design-margin consistency "
          "(hardware_spec/flywheel_safety_spec.md, ADR-007 Decision 4)")
    SPEED_FRACTION_LIMIT = 0.70
    DESIGN_MARGIN = 2.0
    speed_from_margin = 1.0 / math.sqrt(DESIGN_MARGIN)
    check(
        "stated <=70% speed limit matches 1/sqrt(design margin 2.0) within 1%",
        abs(SPEED_FRACTION_LIMIT - speed_from_margin) < 0.01,
        f"{SPEED_FRACTION_LIMIT:.4f}",
        f"{speed_from_margin:.4f} (1/sqrt(2.0))",
    )
    # REAL_WORLD_REALIZATION_FRACTION is the fraction of theoretical
    # K*sigma/rho energy actually realized. Stored energy ~ v^2, so if
    # the discount were driven ONLY by the speed derate, it could not
    # exceed 0.70^2 = 0.49 — any additional derate (non-structural mass,
    # other margins) can only push it lower, never higher.
    upper_bound = SPEED_FRACTION_LIMIT ** 2
    check(
        "m7.REAL_WORLD_REALIZATION_FRACTION <= (speed limit)^2 upper bound",
        m7.REAL_WORLD_REALIZATION_FRACTION <= upper_bound,
        f"{m7.REAL_WORLD_REALIZATION_FRACTION:.2f}",
        f"<= {upper_bound:.2f}",
    )

    # -----------------------------------------------------------------
    # [3] Mass / power positivity across all four modules' key outputs.
    # -----------------------------------------------------------------
    print("\n[3] Mass / power positivity")
    total_kwe, units = m6.reactor_units_for_fleet(100, m6.CHAIN_EFF_DYNAMIC_DESIGN)
    check("m6 FSP total demand > 0 (100 concurrent vehicles)", total_kwe > 0,
          f"{total_kwe:.1f}kWe", "> 0")
    check("m6 FSP unit count > 0 (100 concurrent vehicles)", units > 0, units, "> 0")
    for gap in (200, 500, 1000, 3000):
        wh = m6.gap_bridging_energy_wh(gap)
        check(f"m6.gap_bridging_energy_wh({gap}) > 0", wh > 0, f"{wh:.1f}Wh", "> 0")

    p_grid, recv_loss, fw_loss, motor_loss = m8.gen2_continuous_heat_loads_w()
    for label, v in [("p_grid", p_grid), ("recv_loss", recv_loss),
                     ("fw_loss", fw_loss), ("motor_loss", motor_loss)]:
        check(f"m8 {label} > 0", v > 0, f"{v:.1f}W", "> 0")

    ratio = m9.conductor_mass_ratio_equal_resistance("aluminum", "copper")
    check("m9 Al/Cu conductor mass ratio > 0", ratio > 0, f"{ratio:.4f}", "> 0")

    for label, sigma in m7.TENSILE_STRENGTH_MPA_SWEEP.items():
        e_theo = m7.theoretical_specific_energy_wh_kg(sigma)
        check(f"m7 theoretical specific energy > 0 ({label})", e_theo > 0,
              f"{e_theo:.2f}Wh/kg", "> 0")

    # -----------------------------------------------------------------
    # [4] Cross-module number agreement. Modules 7, 8, 9 each hold their
    # own hardcoded copy of values Module 6 can compute live (see
    # docs/gen2_physics_checks.md). These checks confirm
    # today's copies still match the live computation; a future FAIL
    # here is exactly the silent-drift failure mode that audit flags.
    # -----------------------------------------------------------------
    print("\n[4] Cross-module number agreement (hardcoded copy vs. live computation)")
    gap_key_map = {
        200: "200m coil-cluster gap",
        500: "500m coil-cluster gap",
        1000: "1000m coil-cluster gap",
        3000: "3000m coil-cluster gap (aggressive sparse spacing)",
    }
    for gap_m, key in gap_key_map.items():
        live = m6.gap_bridging_energy_wh(gap_m)
        hardcoded = m7.GAP_BRIDGING_TARGETS_WH[key]
        check(
            f"m7.GAP_BRIDGING_TARGETS_WH[{gap_m}m] matches live m6.gap_bridging_energy_wh()",
            abs(live - hardcoded) < 0.1,
            f"{hardcoded:.1f}Wh (hardcoded)",
            f"{live:.1f}Wh (live)",
        )

    cluster_key_map = {1000: "1km spacing", 500: "500m spacing", 200: "200m spacing"}
    for gap_m, key in cluster_key_map.items():
        live_clusters = m6.coil_clusters_per_100km(gap_m)
        hardcoded_clusters = m9.CLUSTER_SCENARIOS_PER_100KM[key]
        check(
            f"m9.CLUSTER_SCENARIOS_PER_100KM[{key!r}] matches live m6.coil_clusters_per_100km()",
            live_clusters == hardcoded_clusters,
            hardcoded_clusters,
            live_clusters,
        )

    check(
        "m9.AEST_PER_VEHICLE_GRID_W matches live m8-computed grid draw (within 1W)",
        abs(m9.AEST_PER_VEHICLE_GRID_W - p_grid) < 1.0,
        f"{m9.AEST_PER_VEHICLE_GRID_W:.1f}W (hardcoded)",
        f"{p_grid:.1f}W (live)",
    )

    for label, a, b in [
        ("MOTOR_EFF", m6.MOTOR_EFF, m8.MOTOR_EFF),
        ("FLYWHEEL_ROUNDTRIP_EFF", m6.FLYWHEEL_ROUNDTRIP_EFF, m8.FLYWHEEL_ROUNDTRIP_EFF),
        ("DYNAMIC_TRANSFER_EFF (design)", m6.DYNAMIC_TRANSFER_EFF_DESIGN, m8.DYNAMIC_TRANSFER_EFF),
    ]:
        check(f"m6.{label} == m8.{label} (independently-declared copies)", a == b, a, b)

    # -----------------------------------------------------------------
    # [5] Agreement with key figures quoted in ADR-006 / ADR-007 /
    # README.md.
    # -----------------------------------------------------------------
    print("\n[5] Agreement with figures quoted in ADR-006 / ADR-007 / README.md")
    check("Static chain efficiency matches ADR-006 (76.4%)",
          abs(m6.CHAIN_EFF_STATIC * 100 - 76.4) < 0.05,
          f"{m6.CHAIN_EFF_STATIC*100:.1f}%", "76.4%")
    check("Dynamic design chain efficiency matches ADR-006 (54.4%)",
          abs(m6.CHAIN_EFF_DYNAMIC_DESIGN * 100 - 54.4) < 0.05,
          f"{m6.CHAIN_EFF_DYNAMIC_DESIGN*100:.1f}%", "54.4%")
    check("Dynamic lower-bound chain efficiency matches ADR-006 (38.2%)",
          abs(m6.CHAIN_EFF_DYNAMIC_LOWBOUND * 100 - 38.2) < 0.05,
          f"{m6.CHAIN_EFF_DYNAMIC_LOWBOUND*100:.1f}%", "38.2%")
    check("1km gap-bridging energy matches ADR-006 (~215Wh)",
          abs(m6.gap_bridging_energy_wh(1000) - 215.1) < 0.5,
          f"{m6.gap_bridging_energy_wh(1000):.1f}Wh", "~215Wh")

    e_design = (m7.theoretical_specific_energy_wh_kg(
        m7.TENSILE_STRENGTH_MPA_SWEEP["good structural steel (refined process)"])
        * m7.REAL_WORLD_REALIZATION_FRACTION)
    for gap_m, key, lo, hi in [(500, "500m coil-cluster gap", 56.0, 58.0),
                               (1000, "1000m coil-cluster gap", 113.0, 115.0)]:
        bank_mass = (m7.GAP_BRIDGING_TARGETS_WH[key] * m7.CONTINGENCY_MULTIPLE) / e_design
        check(f"Flywheel bank mass at {gap_m}m gap within ADR-006's 57-114kg range",
              lo <= bank_mass <= hi, f"{bank_mass:.1f}kg", f"[{lo}, {hi}]kg")

    central_load = recv_loss + fw_loss
    radiator_area = central_load / m8.net_radiative_flux_w_m2()
    check("Radiator area matches ADR-007 (~2m^2)",
          abs(radiator_area - 2.0) < 0.1, f"{radiator_area:.2f}m^2", "~2.0m^2")

    q_night = m8.night_heat_loss_w(-40.0)
    wh_night = q_night * m8.MARS_NIGHT_HOURS
    pcm_kg = (wh_night * 3600) / m8.PCM_LATENT_HEAT_J_KG
    check("Night PCM mass at -40C matches ADR-007 (~9.3kg)",
          abs(pcm_kg - 9.3) < 0.2, f"{pcm_kg:.1f}kg", "~9.3kg")

    check("Al/Cu conductor mass ratio matches Module 9 output (0.475)",
          abs(ratio - 0.475) < 0.001, f"{ratio:.4f}", "0.475")

    # -----------------------------------------------------------------
    print("\n" + "=" * 78)
    print(f"RESULT: {CHECKS_RUN - len(FAILURES)}/{CHECKS_RUN} checks passed.")
    if FAILURES:
        print(f"FAILED ({len(FAILURES)}):")
        for f in FAILURES:
            print(f"  - {f}")
        print("=" * 78)
        return 1
    print("All consistency checks passed.")
    print("=" * 78)
    return 0


if __name__ == "__main__":
    sys.exit(main())
