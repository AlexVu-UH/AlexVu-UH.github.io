"""What each part on the power board does. Values are from the rev 6 parts list; the jobs follow the schematic and TI's TPS54331 datasheet."""
NOTE = {
    'C1': ('Input capacitor', '10 µF', 'Holds charge close to the chip, so it can pull quick bursts of current.'),
    'C2': ('Input capacitor', '10 µF', 'Shares the work with C1.'),
    'C3': ('Input capacitor', '10 nF', 'A small one that catches the fastest spikes.'),
    'C4': ('Boost capacitor', '100 nF', 'Gives the chip the extra voltage it needs to turn its switch fully on.'),
    'C5': ('Soft-start capacitor', '10 nF', 'Makes the output rise gently, over about 4 thousandths of a second.'),
    'C6': ('Stability capacitor', '4,700 pF', 'Works with R3 to keep the output steady when the load changes.'),
    'C7': ('Stability capacitor', '39 pF', 'Filters fast noise out of the chip’s control signal.'),
    'C8': ('Output capacitor', '22 µF', 'Smooths the 5 V and covers sudden jumps in load.'),
    'C9': ('Output capacitor', '22 µF', 'Shares the work with C8.'),
    'D1': ('Diode', 'B340A', 'Gives the coil’s current a path while the chip’s switch is off, which is more than half of each cycle.'),
    'J1': ('Input terminal', '12 V in', 'Two screws for the wires from the 12 V supply.'),
    'J2': ('Output terminal', '5 V out', 'Two screws for the wires to whatever needs 5 V.'),
    'L1': ('Coil', '12 µH', 'Smooths the chip’s on and off pulses into a steady current.'),
    'R1': ('Start-up resistor', '332 kΩ', 'With R2, keeps the board off until the input reaches about 7 V.'),
    'R2': ('Start-up resistor', '68 kΩ', 'With R1, keeps the board off until the input reaches about 7 V.'),
    'R3': ('Stability resistor', '49.9 kΩ', 'Works with C6 to keep the output steady when the load changes.'),
    'R4': ('Link', '0 Ω', 'A plain bridge in the line that carries the output voltage back to the chip.'),
    'R5': ('Feedback resistor', '10.4 kΩ', 'With R6, tells the chip what the output is. This pair sets it to 5 V.'),
    'R6': ('Feedback resistor', '2 kΩ', 'With R5, tells the chip what the output is. This pair sets it to 5 V.'),
    'U1': ('Control chip', 'TPS54331D', 'Switches the 12 V on and off about 570,000 times a second. How long it stays on each time sets the output voltage.'),
}
SHAPE = {'C1': 'C1206', 'C2': 'C1206', 'C3': 'C0805', 'C4': 'C0805', 'C5': 'C0805', 'C6': 'C0805', 'C7': 'C0805', 'C8': 'C1210', 'C9': 'C1210', 'D1': 'DSMA', 'J1': 'TERM', 'J2': 'TERM', 'L1': 'L', 'R1': 'R0805', 'R2': 'R0805', 'R3': 'R0805', 'R4': 'R0805', 'R5': 'R0805', 'R6': 'R0805', 'U1': 'SOIC'}
