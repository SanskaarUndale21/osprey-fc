"""
Osprey FC: the circuit as data. Every part, its footprint, and the net on each pin.

The schematic and the board are both generated from this table, so they cannot
disagree. Pins not listed get an explicit no-connect marker.
"""

R0402, C0402 = "Resistor_SMD:R_0402_1005Metric", "Capacitor_SMD:C_0402_1005Metric"
C0805, C1206 = "Capacitor_SMD:C_0805_2012Metric", "Capacitor_SMD:C_1206_3216Metric"
JST = "Connector_JST:JST_SH_SM{:02d}B-SRSS-TB_1x{:02d}-1MP_P1.00mm_Horizontal"

PARTS = {}      # ref -> dict(lib, value, fp, nets, section, mpn)
SECTIONS = {}   # name -> note shown on the schematic


def section(name, note=""):
    SECTIONS[name] = note
    section.now = name


def add(ref, lib, value, fp, nets, mpn=""):
    PARTS[ref] = dict(lib=lib, value=value, fp=fp, nets={str(k): v for k, v in nets.items()},
                      section=section.now, mpn=mpn)


def R(ref, value, a, b, mpn=""):
    add(ref, "Device:R", value, R0402, {1: a, 2: b}, mpn)


def C(ref, value, a, fp=C0402, b="GND", mpn=""):
    add(ref, "Device:C", value, fp, {1: a, 2: b}, mpn)


def conn(ref, value, nets):
    n = len(nets)
    add(ref, f"Connector_Generic_MountingPin:Conn_01x{n:02d}_MountingPin", value, JST.format(n, n),
        {**{i + 1: x for i, x in enumerate(nets)}, "MP": "GND"}, f"SM{n:02d}B-SRSS-TB")


# ---------------------------------------------------------------- USB
section("USB-C", "5.1k on each CC pin asks the host for 5 V. U1 absorbs static discharge.")
add("J1", "Connector:USB_C_Receptacle_USB2.0_16P", "USB-C", "Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12",
    {**{p: "GND" for p in ("A1", "A12", "B1", "B12", "S1")}, **{p: "VBUS" for p in ("A4", "A9", "B4", "B9")},
     "A5": "CC1", "B5": "CC2", "A6": "USB_D+", "B6": "USB_D+", "A7": "USB_D-", "B7": "USB_D-"}, "TYPE-C-31-M-12")
add("U1", "Power_Protection:USBLC6-2SC6", "USBLC6-2SC6", "Package_TO_SOT_SMD:SOT-23-6",
    {1: "USB_D-", 6: "USB_D-", 3: "USB_D+", 4: "USB_D+", 5: "VBUS", 2: "GND"}, "USBLC6-2SC6")
R("R1", "5.1k", "CC1", "GND")
R("R2", "5.1k", "CC2", "GND")

# ---------------------------------------------------------------- power
section("Power input", "Battery (2S to 4S) or USB, whichever is higher. D3 clamps motor spikes.")
SMA = "Diode_SMD:D_SMA"
add("D1", "Device:D_Schottky", "B340A", SMA, {1: "VIN", 2: "VBAT"}, "B340A-13-F")
add("D2", "Device:D_Schottky", "B340A", SMA, {1: "VIN", 2: "VBUS"}, "B340A-13-F")
add("D3", "Device:D_Zener", "SMAJ18A", SMA, {1: "VBAT", 2: "GND"}, "SMAJ18A")
R("R7", "100k", "VBAT", "VBAT_ADC")
R("R8", "10k", "VBAT_ADC", "GND")
C("C20", "100n", "VBAT_ADC")


def buck(u, part, out, sw, bst, parts):
    cin, cin2, cb, l, co1, co2 = parts
    add(u, f"Regulator_Switching:{part}", part, "Package_TO_SOT_SMD:TSOT-23-6",
        {1: out, 2: "VIN", 3: "VIN", 4: "GND", 5: sw, 6: bst}, part + "-7")
    C(cin, "10u 50V", "VIN", C1206)
    C(cin2, "100n 50V", "VIN")
    C(cb, "100n 50V", bst, C0402, sw)
    add(l, "Device:L", "4.7u 2A", "Inductor_SMD:L_Bourns-SRN4018", {1: sw, 2: out}, "SRN4018-4R7M")
    C(co1, "22u 10V", out, C0805)
    C(co2, "22u 10V", out, C0805)


section("5 V supply", "Synchronous buck, 1.1 MHz, 2 A. Feeds receiver, GPS and buzzer.")
buck("U2", "AP63205WU", "+5V", "SW5", "BST5", ("C1", "C2", "C3", "L1", "C4", "C5"))
section("3.3 V supply", "Synchronous buck, 1.1 MHz, 2 A. Feeds the processor and sensors.")
buck("U3", "AP63203WU", "+3V3", "SW3", "BST3", ("C6", "C7", "C8", "L2", "C9", "C10"))

# ---------------------------------------------------------------- processor
section("Processor", "ESP32-S3: two cores at 240 MHz, WiFi and Bluetooth. IO35 to IO37 are left free for PSRAM variants.")
add("U4", "RF_Module:ESP32-S3-WROOM-1", "ESP32-S3-WROOM-1-N8R2", "RF_Module:ESP32-S3-WROOM-1", {
    1: "GND", 40: "GND", 41: "GND", 2: "+3V3", 3: "EN", 27: "BOOT",
    13: "USB_D-", 14: "USB_D+",
    18: "IMU_CS", 19: "IMU_MOSI", 20: "IMU_SCK", 21: "IMU_MISO", 22: "IMU_INT",
    12: "I2C_SDA", 17: "I2C_SCL",
    4: "M1_MCU", 5: "M2_MCU", 6: "M3_MCU", 7: "M4_MCU",
    39: "VBAT_ADC", 38: "CURR_ADC", 23: "ESC_TELEM",
    8: "GPS_RX", 9: "GPS_TX", 10: "RC_RX", 11: "RC_TX",
    31: "BUZZER", 24: "LED_RED", 25: "LED_BLUE", 37: "UART0_TX", 36: "UART0_RX"}, "ESP32-S3-WROOM-1-N8R2")
C("C12", "22u 10V", "+3V3", C0805)
C("C13", "100n", "+3V3")
R("R3", "10k", "+3V3", "EN")
C("C14", "1u", "EN")
R("R4", "10k", "+3V3", "BOOT")
BTN = "Button_Switch_SMD:SW_SPST_B3U-1000P"
add("SW1", "Switch:SW_Push", "RESET", BTN, {1: "EN", 2: "GND"}, "B3U-1000P")
add("SW2", "Switch:SW_Push", "BOOT", BTN, {1: "BOOT", 2: "GND"}, "B3U-1000P")
add("TP1", "Connector:TestPoint", "TX0", "TestPoint:TestPoint_Pad_D1.0mm", {1: "UART0_TX"})
add("TP2", "Connector:TestPoint", "RX0", "TestPoint:TestPoint_Pad_D1.0mm", {1: "UART0_RX"})

# ---------------------------------------------------------------- sensors
section("Motion sensor", "Gyroscope and accelerometer on its own SPI bus, up to 24 MHz.")
add("U5", "Sensor_Motion:IIM-42652", "IIM-42652", "Package_LGA:Bosch_LGA-14_3x2.5mm_P0.5mm",
    {1: "IMU_MISO", 14: "IMU_MOSI", 13: "IMU_SCK", 12: "IMU_CS", 4: "IMU_INT", 5: "+3V3", 8: "+3V3", 6: "GND", 7: "GND"},
    "IIM-42652")
C("C15", "100n", "+3V3")
C("C16", "2.2u", "+3V3")
C("C17", "10n", "+3V3")
section("Barometer", "Air pressure gives height. Shares the I2C bus with an external compass.")
add("U6", "Sensor_Pressure:BMP280", "BMP280", "Package_LGA:Bosch_LGA-8_2x2.5mm_P0.65mm_ClockwisePinNumbering",
    {1: "GND", 7: "GND", 2: "+3V3", 3: "I2C_SDA", 4: "I2C_SCL", 5: "GND", 6: "+3V3", 8: "+3V3"}, "BMP280")
C("C18", "100n", "+3V3")
R("R5", "4.7k", "+3V3", "I2C_SDA")
R("R6", "4.7k", "+3V3", "I2C_SCL")

# ---------------------------------------------------------------- connectors
section("Motors (4-in-1 ESC)", "Digital motor commands. 47 ohm resistors damp ringing on the cable.")
conn("J2", "ESC", ["VBAT", "GND", "CURR", "ESC_TELEM", "M1", "M2", "M3", "M4"])
for i in range(4):
    R(f"R{9 + i}", "47", f"M{i + 1}_MCU", f"M{i + 1}")
R("R13", "1k", "CURR", "CURR_ADC")
C("C21", "100n", "CURR_ADC")
# pin order of the ESC, receiver and GPS plugs follows the Betaflight connector standard
section("Receiver and GPS", "5 V supply, 3.3 V signals. RX and TX are named from this board's side.")
conn("J3", "RECEIVER", ["+5V", "GND", "RC_RX", "RC_TX"])
conn("J4", "GPS", ["+5V", "GND", "GPS_RX", "GPS_TX", "I2C_SDA", "I2C_SCL"])
section("Buzzer and lights", "D4 absorbs the kick from a magnetic buzzer when it switches off.")
conn("J5", "BUZZER", ["+5V", "BUZ-"])
add("Q1", "Transistor_FET:AO3400A", "AO3400A", "Package_TO_SOT_SMD:SOT-23", {1: "BUZ_G", 2: "GND", 3: "BUZ-"}, "AO3400A")
add("D4", "Device:D", "1N4148W", "Diode_SMD:D_SOD-123", {1: "+5V", 2: "BUZ-"}, "1N4148W")
R("R14", "100", "BUZZER", "BUZ_G")
R("R15", "10k", "BUZ_G", "GND")
LED = "LED_SMD:LED_0603_1608Metric"
for d, r, name, src in (("D5", "R16", "GREEN", "+3V3"), ("D6", "R17", "BLUE", "LED_BLUE"), ("D7", "R18", "RED", "LED_RED")):
    add(d, "Device:LED", name, LED, {1: "GND", 2: f"LED_{name[0]}_A"})
    R(r, "1k", src, f"LED_{name[0]}_A")

section("Mounting", "M3 holes, 30.5 x 30.5 mm, connected to ground.")
for i in range(1, 5):
    add(f"H{i}", "Mechanical:MountingHole_Pad", "M3", "MountingHole:MountingHole_3.2mm_M3_Pad_Via", {1: "GND"})

# added after routing, so it stays last: keeps the numbering in routing.ses valid
section("USB-C", SECTIONS["USB-C"] + " R19 drains what leaks back through D2.")
R("R19", "1k", "VBUS", "GND")

POWER_FLAGS = ["GND", "VBUS", "VBAT", "VIN", "+5V", "+3V3"]
POWER_SYMBOLS = {"GND": "GND", "+5V": "+5V", "+3V3": "+3V3"}
