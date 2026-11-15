// Arduino Mega controller extracted from the working dual-MUX firmware.
// Protocol: N<master>,<slave>\n, where 1 <= master < slave <= 14.
// Source labels the hardware ADG1406; confirm ADG1206 vs ADG1406 on the bench.

constexpr uint8_t MASTER_ENABLE = 25;
constexpr uint8_t SLAVE_ENABLE = 35;
constexpr uint8_t MASTER_ADDRESS[] = {27, 29, 31, 33}; // A0..A3
constexpr uint8_t SLAVE_ADDRESS[] = {37, 39, 41, 43};  // A0..A3

void setAddress(uint8_t channel, const uint8_t pins[]) {
  for (uint8_t bit = 0; bit < 4; ++bit) {
    digitalWrite(pins[bit], channel & (1U << bit));
  }
}

void selectPair(uint8_t masterNode, uint8_t slaveNode) {
  setAddress(masterNode - 1, MASTER_ADDRESS);
  setAddress(slaveNode - 1, SLAVE_ADDRESS);
}

void setup() {
  Serial.begin(115200);
  pinMode(MASTER_ENABLE, OUTPUT);
  pinMode(SLAVE_ENABLE, OUTPUT);
  digitalWrite(MASTER_ENABLE, HIGH); // Preserved enable polarity from source.
  digitalWrite(SLAVE_ENABLE, HIGH);
  for (uint8_t bit = 0; bit < 4; ++bit) {
    pinMode(MASTER_ADDRESS[bit], OUTPUT);
    pinMode(SLAVE_ADDRESS[bit], OUTPUT);
  }
  selectPair(1, 2);
}

void loop() {
  if (!Serial.available()) return;
  String command = Serial.readStringUntil('\n');
  command.trim();
  int comma = command.indexOf(',');
  if (command.length() >= 4 && command[0] == 'N' && comma > 1) {
    int master = command.substring(1, comma).toInt();
    int slave = command.substring(comma + 1).toInt();
    if (master >= 1 && master < slave && slave <= 14) {
      selectPair((uint8_t)master, (uint8_t)slave);
      return; // Source emits no acknowledgement on success.
    }
  }
  Serial.println("ERROR");
}
