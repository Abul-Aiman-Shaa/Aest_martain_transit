/*
 * bench_coupling_logger.ino
 *
 * Firmware for the AEST bench coupling validation kit.
 * See hardware_spec/bench_coupling_validation_kit.md for the full build,
 * wiring, and measurement procedure this sketch belongs to.
 *
 * What it does:
 *   - Waits for a single trigger button press (one key of the matrix pad,
 *     wired as a plain momentary switch to TRIGGER_PIN and GND).
 *   - Samples the biased, clamp-protected pickup-coil signal on A0 for a
 *     fixed window.
 *   - Computes the resting bias midpoint (motor off, measured at startup),
 *     peak voltage, RMS voltage, and signal frequency via zero-crossing
 *     counting around that midpoint.
 *   - Prints one row in the exact same 14-column order as
 *     data/bench_coupling_log.csv, so a row copied straight out of the
 *     Serial Monitor lands in the right columns with no manual re-mapping.
 *     Fields this sketch can't know (date_iso8601, notes) print blank.
 *     Fields it CAN know only if you set the constants below print blank
 *     too until you fill them in; everything else is measured live.
 *
 * This sketch has not been run against physical hardware in this session.
 * It follows standard Arduino ADC/ADC-timing practice but must be verified
 * on the real bench rig before any logged values are treated as data.
 *
 * Not implemented: full matrix-keypad decoding (OPEN, see hardware_spec doc),
 * and the green LED status display (OPEN, model/driver unspecified). A single
 * optional status LED can be added on STATUS_LED_PIN; it is not required.
 */

const int SIGNAL_PIN = A0;      // biased, AC-coupled, clamp-protected coil signal
const int TRIGGER_PIN = 2;      // one key of the matrix pad, wired INPUT_PULLUP to GND
const int STATUS_LED_PIN = 13;  // optional single status LED; built-in LED used as a safe default

const float ADC_REF_V = 5.0;
const float ADC_COUNTS = 1023.0;

const unsigned long BIAS_CAL_SAMPLES = 500;   // samples averaged at startup to find the real bias midpoint
const unsigned long SAMPLE_WINDOW_MS = 500;   // length of each triggered sampling window

const float UNSET = -1.0;  // sentinel: prints as a blank CSV cell, not the literal -1

// Fill these in per trial run if you want the sketch itself to stamp them
// into the printed row, matching data/bench_coupling_log.csv's columns.
// Leave any of them at UNSET (or CONDITION as "") to print blank and fill
// in by hand when transcribing into the CSV. date_iso8601 and notes have
// no firmware equivalent (no RTC, and notes is free text) and always print
// blank from this sketch.
float GAP_MM = UNSET;
int REPEAT_INDEX = -1;             // -1 prints blank; this one has no other valid negative value
String CONDITION = "";             // "" prints blank
int STEEL_BACKING_PRESENT = -1;    // -1 = blank, 0 = false, 1 = true
float STEEL_PLATE_SPACING_MM = UNSET;
float LOAD_RESISTANCE_OHM = UNSET;
float MOTOR_SUPPLY_VOLTAGE_V = UNSET;
float AMBIENT_TEMP_C = UNSET;

float biasMidpointV = 2.5; // overwritten by calibrateBias() at startup

void setup() {
  Serial.begin(115200);
  pinMode(TRIGGER_PIN, INPUT_PULLUP);
  pinMode(STATUS_LED_PIN, OUTPUT);
  digitalWrite(STATUS_LED_PIN, LOW);

  Serial.println(F("# bench_coupling_logger starting"));
  Serial.println(F("# motor must be OFF during startup bias calibration"));
  delay(1000);

  calibrateBias();

  Serial.print(F("# measured bias midpoint (V): "));
  Serial.println(biasMidpointV, 4);
  Serial.println(F("# ready. press trigger to sample a window."));
  Serial.println(F("trial_id,date_iso8601,condition,gap_mm,steel_backing_present,steel_plate_spacing_mm,repeat_index,load_resistance_ohm,motor_supply_voltage_v,measured_freq_hz,peak_voltage_v,rms_voltage_v,ambient_temp_c,notes"));
}

void calibrateBias() {
  // Averages SIGNAL_PIN with the motor off to find the real resting bias
  // midpoint. Real resistor tolerances mean the bias divider will not sit at
  // exactly ADC_REF_V/2, so this is measured rather than assumed.
  double sum = 0;
  for (unsigned long i = 0; i < BIAS_CAL_SAMPLES; i++) {
    sum += analogRead(SIGNAL_PIN);
    delay(1);
  }
  double meanCounts = sum / (double)BIAS_CAL_SAMPLES;
  biasMidpointV = (meanCounts / ADC_COUNTS) * ADC_REF_V;
}

long triggerCount = 0;

void loop() {
  if (digitalRead(TRIGGER_PIN) == LOW) {
    delay(20); // crude debounce
    if (digitalRead(TRIGGER_PIN) == LOW) {
      digitalWrite(STATUS_LED_PIN, HIGH);
      triggerCount++;
      sampleAndReport(triggerCount);
      digitalWrite(STATUS_LED_PIN, LOW);
      // wait for release so one press cannot fire twice
      while (digitalRead(TRIGGER_PIN) == LOW) {
        delay(5);
      }
    }
  }
}

void printFloatField(float v) {
  if (v == UNSET) {
    // print nothing: blank CSV cell
  } else {
    Serial.print(v, 4);
  }
}

void sampleAndReport(long trialId) {
  unsigned long startMs = millis();
  unsigned long nSamples = 0;
  double sumSquares = 0;
  float peakAbsV = 0;
  long zeroCrossings = 0;
  bool lastAboveMid = false;
  bool haveLast = false;

  while (millis() - startMs < SAMPLE_WINDOW_MS) {
    int raw = analogRead(SIGNAL_PIN);
    float v = (raw / ADC_COUNTS) * ADC_REF_V;
    float vCentered = v - biasMidpointV;

    float absV = fabs(vCentered);
    if (absV > peakAbsV) {
      peakAbsV = absV;
    }
    sumSquares += (double)vCentered * (double)vCentered;
    nSamples++;

    bool aboveMid = (vCentered >= 0);
    if (haveLast && aboveMid != lastAboveMid) {
      zeroCrossings++;
    }
    lastAboveMid = aboveMid;
    haveLast = true;
  }

  float windowSeconds = SAMPLE_WINDOW_MS / 1000.0;
  // Two zero crossings per full AC cycle.
  float freqHz = (zeroCrossings / 2.0) / windowSeconds;
  float rmsV = (nSamples > 0) ? sqrt(sumSquares / (double)nSamples) : 0.0;

  // Column order below matches data/bench_coupling_log.csv exactly:
  // trial_id,date_iso8601,condition,gap_mm,steel_backing_present,
  // steel_plate_spacing_mm,repeat_index,load_resistance_ohm,
  // motor_supply_voltage_v,measured_freq_hz,peak_voltage_v,rms_voltage_v,
  // ambient_temp_c,notes
  Serial.print(trialId);
  Serial.print(",");
  // date_iso8601: this sketch has no RTC, always blank.
  Serial.print(",");
  Serial.print(CONDITION);
  Serial.print(",");
  printFloatField(GAP_MM);
  Serial.print(",");
  if (STEEL_BACKING_PRESENT < 0) {
    // blank
  } else {
    Serial.print(STEEL_BACKING_PRESENT);
  }
  Serial.print(",");
  printFloatField(STEEL_PLATE_SPACING_MM);
  Serial.print(",");
  if (REPEAT_INDEX < 0) {
    // blank
  } else {
    Serial.print(REPEAT_INDEX);
  }
  Serial.print(",");
  printFloatField(LOAD_RESISTANCE_OHM);
  Serial.print(",");
  printFloatField(MOTOR_SUPPLY_VOLTAGE_V);
  Serial.print(",");
  Serial.print(freqHz, 2);
  Serial.print(",");
  Serial.print(peakAbsV, 4);
  Serial.print(",");
  Serial.print(rmsV, 4);
  Serial.print(",");
  printFloatField(AMBIENT_TEMP_C);
  Serial.print(",");
  // notes: free text, always blank from this sketch.
  Serial.println();
}
