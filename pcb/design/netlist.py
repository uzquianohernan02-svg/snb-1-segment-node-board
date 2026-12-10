"""
Segment Node Board (SNB-1) - single source of truth for schematic, PCB and BOM.

24 V Class 2 feed in  ->  4 A T fuse -> reverse-polarity P-FET -> TVS -> LM5116 sync buck
-> 12 V / 6 A out to WS2815 strip injection points.
Optional (node 1 of each run only): RS-485 receiver -> 5 V pixel data (DI) + BI handling.

Each component: ref -> dict(value, sym, fp, pins{pin_number: net}, mpn, desc, dnp_variant)
'variant' : "ALL"  = fitted on every node board
            "RX"   = fitted only on the first node of a run (RS-485 receiver section)
"""

GND = "GND"

C = {}

# ------------------------------------------------------------------ 12 V OUTPUTS + LED
part("J3", "12V OUT A", "Screw_Terminal_01x02",
     "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-3-2-5.08_1x02_P5.08mm_Horizontal",
     {"1": "+12V", "2": GND}, "Phoenix 1711026", "12 V to strip injection (start)", block="output")
part("J4", "12V OUT B", "Screw_Terminal_01x02",
     "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-3-2-5.08_1x02_P5.08mm_Horizontal",
     {"1": "+12V", "2": GND}, "Phoenix 1711026", "12 V to strip injection (mid/end)", block="output")
part("R13", "4.7k", "R", "Resistor_SMD:R_0805_2012Metric", {"1": "+12V", "2": "LEDA"},
     "", "LED resistor (~2 mA)", block="output")
part("D4", "GRN", "LED", "LED_SMD:LED_0805_2012Metric", {"1": GND, "2": "LEDA"},
     "", "12 V present", block="output")

# ------------------------------------------------------------------ RS-485 RX (node 1 only)
part("U2", "L78L05", "LDO_SOT89", "Package_TO_SOT_SMD:SOT-89-3",
     {"1": "+5V", "2": GND, "3": "+12V"}, "ST L78L05ABUTR", "5 V LDO for receiver",
     variant="RX", block="rx")
part("C20", "1uF 25V", "C", "Capacitor_SMD:C_0805_2012Metric", {"1": "+12V", "2": GND},
     "", "LDO input", variant="RX", block="rx")
part("C21", "1uF 25V", "C", "Capacitor_SMD:C_0805_2012Metric", {"1": "+5V", "2": GND},
     "", "LDO output", variant="RX", block="rx")
part("U3", "THVD1450DR", "RS485", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",
     {"1": "RXO", "2": GND, "3": GND, "4": GND, "5": GND, "6": "RS485_A", "7": "RS485_B",
      "8": "+5V"}, "TI THVD1450DR (SOIC-8)", "RS-485 transceiver 50 Mbps, receive-only", variant="RX", block="rx")
part("C22", "100nF", "C", "Capacitor_SMD:C_0603_1608Metric", {"1": "+5V", "2": GND},
     "", "U3 decoupling", variant="RX", block="rx")
part("J2", "RS485 IN", "Screw_Terminal_01x03",
     "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-3-5.08_1x03_P5.08mm_Horizontal",
     {"1": "RS485_A", "2": "RS485_B", "3": GND}, "Phoenix 1715734",
     "Twisted-pair data from controller TX", variant="RX", block="rx")
part("D5", "SM712", "SM712", "Package_TO_SOT_SMD:SOT-23",
     {"1": "RS485_A", "2": "RS485_B", "3": GND}, "Semtech SM712.TCT", "RS-485 line TVS",
     variant="RX", block="rx")
part("R14", "120", "R", "Resistor_SMD:R_0805_2012Metric", {"1": "RS485_A", "2": "TERM"},
     "", "Line termination", variant="RX", block="rx")
part("JP1", "TERM", "SolderJumper_2",
     "Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm",
     {"1": "TERM", "2": "RS485_B"}, "", "Close to terminate (end of line)", variant="RX", block="rx")
part("R15", "33", "R", "Resistor_SMD:R_0603_1608Metric", {"1": "RXO", "2": "DO"},
     "", "Data series resistor", variant="RX", block="rx")
part("JP2", "BI SEL", "SolderJumper_3",
     "Jumper:SolderJumper-3_P1.3mm_Open_RoundedPad1.0x1.5mm",
     {"1": GND, "2": "BI", "3": "DO"}, "", "Bridge 1-2 at assembly: BI = GND (default); 2-3: BI = DI", variant="RX", block="rx")
part("J5", "DATA OUT", "Screw_Terminal_01x03",
     "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-3-5.08_1x03_P5.08mm_Horizontal",
     {"1": "DO", "2": "BI", "3": GND}, "Phoenix 1715734", "To strip DI / BI / GND",
     variant="RX", block="rx")

# ------------------------------------------------------------------ MECHANICAL
for i in range(1, 5):
    part(f"H{i}", "M3", "MountingHole", "MountingHole:MountingHole_3.2mm_M3",
         {}, "", "Mounting hole, not bonded (Class 2 output not earthed)", block="mech")


def nets():
    n = {}
    for ref, p in C.items():
        for pin, net in p["pins"].items():
            n.setdefault(net, []).append((ref, pin))
    return n


if __name__ == "__main__":
    for net, conns in sorted(nets().items()):
        print(f"{net:10s} {len(conns):3d}  " + " ".join(f"{r}.{p}" for r, p in conns))
