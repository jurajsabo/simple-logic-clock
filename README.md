# The Clock

**Version:** 1.0

A six-digit digital clock built from through-hole CD4000 logic chips, with a DS3231 module, powered by USB or 3x AA batteries.
It was built on purpose with electronic logic only: no microcontroller and no software runs the clock.
The hardware and the code are open-source.

---

## Pictures

### Front

<img src="manufacturing/images/clock_front.png" width="810" alt="Front of the board">

### Back

<img src="manufacturing/images/clock_back.png" width="810" alt="Back of the board">

### Schematic

<img src="manufacturing/images/clock_schematic.svg" width="810" alt="Schematic of the clock">

---

## Order the board

Everything for the factory is in `manufacturing`:

- [clock_gerber.zip](manufacturing/clock_gerber.zip) - the board itself
- [clock_BOM.xlsx](manufacturing/clock_BOM.xlsx) - the parts
- [clock_placement.csv](manufacturing/clock_placement.csv) - where the parts go, if the factory solders them

The parts list and the placement file have generic columns. For PCBWay or JLCPCB, run the program below.

Choose a **black** board, and check the part numbers and positions before you order.

---

## Make the files again

You need KiCad 10 and Python 3.14, on Windows.

```text
pip install -r requirements.txt
python main.py            # generic, for any maker
python main.py pcbway     # PCBWay
python main.py jlcpcb     # JLCPCB
```

The KiCad design is in `hardware`; open [clock.kicad_pro](hardware/clock.kicad_pro) in KiCad.

---

## License

Copyright (C) 2026 Juraj Sabo

- Code: [GPL-3.0](LICENSE)
- Hardware design and manufacturing files: [CERN-OHL-S-2.0](LICENSE-HARDWARE)
