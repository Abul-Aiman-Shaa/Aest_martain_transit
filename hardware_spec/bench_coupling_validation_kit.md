# Bench Coupling Validation Kit

This is a tabletop electromagnetic coupling proxy experiment for ADR-006 Action Item #2 (the dynamic coupling efficiency profile, currently a flagged placeholder in `simulations/inductive_transfer_sim.py`). It uses parts already on hand plus a small list of cheap additions. It does not require an oscilloscope, function generator, or LCR meter. Companion files: `firmware/bench_coupling_logger/bench_coupling_logger.ino`, `data/bench_coupling_log.csv`, `scripts/plot_bench_data.py`.

One thing up front, because it's easy to blur: every number this rig produces is a bench-scale number, tens of Hz, hand-wound coils, unverified steel composition. Nothing here is an AEST full-scale design figure, and nothing in `hardware_spec/coil_cluster_spec.md` should ever cite a result from this kit as if it were one.

## What this measures

A spinning magnet passing a stationary pickup coil induces an AC voltage by Faraday's law. This rig sweeps the gap between the magnet and the coil and measures how the induced voltage and power fall off with distance, with and without a steel plate behind the pickup coil. It is a proxy for near-field inductive coupling attenuation with distance and for eddy-current and flux-shunting loss from a steel backing, the two physical effects named in `docs/gen2_physics_checks.md` items (b) and (a precursor to) the AEST chassis eddy-current gap.

It runs at a frequency set by toy-motor RPM, on the order of tens of Hz. AEST's dynamic coupling design operates in the kHz range (ADR-006, `hardware_spec/coil_cluster_spec.md`). What this difference means for interpreting the result is stated explicitly below.

## What this proxy can and cannot show

It can show whether induced voltage and power fall off with gap distance, and what functional form that fall-off takes over 5-40mm, fit as a power law by `scripts/plot_bench_data.py`. It can show whether a steel plate behind the pickup coil measurably attenuates the signal relative to an unbacked (air) baseline at the same gap, and roughly how much. And it can show whether the signal-conditioning and logging method itself (the bias network, clamp protection, zero-crossing frequency count, repeat-and-average protocol) actually works end to end, which is reusable for a future higher-frequency rig regardless of what this one measures.

It cannot show the coupling efficiency AEST's real kHz-range resonant coil clusters will actually achieve. Eddy-current loss and coil reactance both scale with frequency, and a tens-of-Hz signal sits in a completely different electromagnetic regime from a kHz signal, so a decay exponent measured here doesn't transfer numerically to ADR-006's `DYNAMIC_TRANSFER_EFF_DESIGN`. It can't show any Mars-specific effect either: cryogenic coil resistance and core permeability change, low-pressure corona or Paschen-regime behavior, or the composition of real ISRU steel versus an off-the-shelf mild-steel sheet of unknown alloy (the bench steel sheet's composition is unverified unless you happen to have a datasheet for the specific stock used). And it cannot show absolute power or efficiency numbers applicable to AEST vehicle hardware, since the coil geometry, turn count, core material, and drive electronics here are all different from the final design.

## Bill of materials

Already owned, used as specified:

| Part | Role in this rig |
|---|---|
| Arduino Nano | ADC sampling, zero-crossing frequency count, serial logging |
| Small toy-RC brushed DC motor | Spins the magnet rotor at a repeatable RPM |
| 2x neodymium magnets | Mounted at 180 degrees on the rotor disk, opposite poles facing the pickup coil |
| Cardboard | Rotor disk, pickup-coil bobbin, motor mount, adjustable-gap slide/rail |
| Jumper wire | Signal and power wiring between Arduino, motor circuit, and pickup coil terminals |
| Basic resistors | Bias divider (two resistors), coupling/protection resistor, motor-side current limiting if needed |
| Matrix button pad (one key used) | Manual trigger for a sampling window (see firmware notes; full matrix decoding is not required) |
| Green LED display | Optional status indicator; exact driver/model is OPEN, see firmware notes |

Not owned, small addition (approximate India retail cost, not a verified quote):

| Part | Why it is needed | Approx. cost |
|---|---|---|
| Enameled magnet wire, 36-40 AWG, small spool | Jumper wire is too thick-gauge and too stiffly insulated to hand-wind a usable multi-turn pickup coil. Magnet wire is the standard material for this. | INR 60-100 |
| 2x small signal diodes (e.g., 1N4148 or equivalent) | Clamp the ADC input to the 0-5V rail against transients, protecting the Arduino pin | INR 5-10 |
| 1x small ceramic or electrolytic capacitor, 1-10uF | AC-couples the coil signal onto the bias midpoint | INR 5-10 |
| Small mild-steel sheet or plate (or a steel washer/ruler already on hand) | The A/B steel-backing condition | INR 0-50 |

Running total: well under the INR 300 cap. Exact prices vary by local supplier; these are planning estimates, not quotes.

## Build

### 1. Rotor and transmitter

Cut a cardboard disk sized to the motor shaft. Mount the two neodymium magnets on the disk rim at 180 degrees apart, with opposite poles facing the same axial direction (one N-out, one S-out), so the pickup coil sees one full AC cycle per revolution. Mount the motor so the disk spins in a plane facing the pickup coil location.

Drive the motor directly from a small battery pack (for example 2xAA). This avoids needing a motor driver IC that is not on the owned-parts list. Use the same battery pack and a fresh or freshly-measured battery voltage for every trial in a run, and log `motor_supply_voltage_v` per trial. This is the primary drift control: if the motor speed drifts across a session (battery sag), the logged `measured_freq_hz` for each trial shows it directly, since the pickup coil signal is itself used to derive RPM (frequency times 60, for the two-magnet 180-degree layout described above).

### 2. Pickup coil

Wind 100-300 turns of the magnet wire on a small cardboard bobbin, inner diameter sized to roughly match the magnet footprint. Mount the bobbin on a cardboard slide or rail so the air gap between the rotor plane and the coil face can be set and read off a ruler scale marked on the rail, in 5mm steps from 5mm to 40mm. Record the actual turn count and, if a multimeter is available, the coil's DC resistance, as free-text in the `notes` column of the log; if no multimeter is available, record `notes` as `coil resistance not measured (no multimeter)`.

### 3. Load and signal conditioning

Connect a known resistor (`load_resistance_ohm`, pick a value from the basic-resistor kit and keep it fixed for the entire data set) across the coil terminals. This is the load the induced AC voltage drives.

Bias the coil output so the Arduino ADC, which only reads 0-5V and cannot read negative voltage, sees the full AC swing:

```
 +5V ---[R1]---+---[R2]--- GND         (R1 = R2, bias midpoint ~2.5V, exact value set by
                |                       real resistor tolerance -- measure it, do not assume 2.500V)
                |
  coil ---[Cc]--+--- A0 (Arduino analog input)
  (one           |
   terminal)     +--[D1]-- +5V   (clamp high)
                 +--[D2]-- GND   (clamp low)
  coil other terminal --- GND (shares ground with bias network and Arduino)
```

`Cc` is the small coupling capacitor; `D1`/`D2` are the clamp diodes. This is a standard AC-coupled, biased, clamp-protected single-ended ADC front end. It has not been built or bench-tested as physical hardware in this session; build and verify it with the motor off before running any logging, by confirming A0 reads close to the measured bias midpoint with no AC signal present.

### 4. Trigger and status

Wire one key of the matrix button pad as a simple momentary switch: one terminal to a digital pin configured `INPUT_PULLUP`, the other terminal to GND. This works regardless of the pad's full row/column matrix size, which is not specified here and is not needed for a single-button trigger. Full matrix decoding (reading the pad as a keypad) is out of scope and marked OPEN.

The green LED display's exact model and driver chip are not specified and are OPEN. Wire a single LED segment or indicator, if accessible, as a basic on/steady-during-sampling status signal via `digitalWrite`. This is optional. The Serial Monitor output is the primary and required feedback channel and does not depend on the display.

## Measurement procedure

For each gap in `{5, 10, 15, 20, 25, 30, 35, 40}` mm, for each condition in `{baseline_air, steel_backed}`:

1. Set the gap using the cardboard rail scale.
2. For `steel_backed`, place the steel sheet directly behind the pickup coil at a fixed, recorded spacing (`steel_plate_spacing_mm`), kept constant across all `steel_backed` trials.
3. Start the motor at the fixed supply voltage.
4. Press the trigger key. The firmware samples a fixed window, computes peak voltage, RMS voltage, and frequency, and prints one CSV row to serial.
5. Repeat step 4 at least 5 times (`repeat_index` 1 through 5 or more) without changing the gap or condition, to characterize trial-to-trial noise.
6. Stop the motor between gap settings to avoid unnecessary wear and to let the rig cool; log `ambient_temp_c` if a thermometer is available, otherwise leave it blank and note why in `notes`.

Re-run the `baseline_air` condition at one fixed reference gap (for example 20mm) periodically during the session (for example every 15 minutes) as a drift check. If the repeated reference reading drifts outside the trial-to-trial noise band seen within a single gap's repeats, note it in `notes` and treat later trials in that session with caution.

Append every row to `data/bench_coupling_log.csv`. Do not pre-fill or simulate any row. The file ships with headers only.

## Analysis

Run:

```
python3 scripts/plot_bench_data.py data/bench_coupling_log.csv
```

This computes mean and standard deviation of RMS power across repeats for each (condition, gap) pair, fits a power-law decay exponent separately for `baseline_air` and `steel_backed`, and plots the measured points with error bars against the fitted curves. See the script's own header comment for the exact fit method.

The script has been tested against a synthetic smoke-test CSV built only to check the code runs without errors. That synthetic file is not part of this repository and its numbers are not a result. No real bench data has been collected as of this writing.
