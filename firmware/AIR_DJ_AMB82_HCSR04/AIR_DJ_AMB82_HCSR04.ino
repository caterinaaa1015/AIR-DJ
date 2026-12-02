// AIR DJ distance sender — AMB82-mini (RTL8735B/RTL8735BDM) + HC-SR04
// Based on the user's verified AMB82-mini test wiring.
// IMPORTANT: HC-SR04 ECHO is 5 V. Insert a 1:2 voltage divider or a
// level shifter BEFORE pin 1; never connect HC-SR04 ECHO directly to AMB82.

const int TRIG_PIN = 2;      // AMB82 Arduino pin 2 (PF7)
const int ECHO_PIN = 1;      // AMB82 Arduino pin 1 (PF6), after level shifting
const unsigned long TIMEOUT_US = 30000;
const unsigned long SAMPLE_INTERVAL_MS = 80;

float readDistanceCm() {
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);

  const unsigned long duration = pulseIn(ECHO_PIN, HIGH, TIMEOUT_US);
  if (duration == 0) return -1;

  const float cm = duration * 0.0343f / 2.0f;
  // Physical plausibility gate. The PC independently uses its 8--40 cm
  // interaction window; values outside this broad HC-SR04 sanity range are bad.
  if (cm < 2.0f || cm > 400.0f) return -1;
  return cm;
}

void setup() {
  Serial.begin(115200);
  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  digitalWrite(TRIG_PIN, LOW);
  delay(500);
  Serial.println("AIR_DJ_DISTANCE_READY");
}

void loop() {
  const float d = readDistanceCm();
  // A machine-readable, one-line protocol. Do not print diagnostic prose here;
  // the PC serial adapter can safely parse only these two forms.
  if (d < 0) {
    Serial.println("DIST_CM:INVALID");
  } else {
    Serial.print("DIST_CM:");
    Serial.println(d, 1);
  }
  delay(SAMPLE_INTERVAL_MS);
}
