# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Juraj Sabo


import os
import sys

from lib.project     import find_project_dir
from lib.kicad       import find_kicad_cli, run_kicad, use_default_libraries
from lib.check       import check_board, copy_design
from lib.gerbers     import export_gerbers, pack_zip
from lib.bom         import make_bom
from lib.placement   import make_placement
from lib.pictures    import make_pictures, make_schematic_picture

# THE CLOCK: from the design to the factory
#
# We designed our clock in KiCad, and the design files are ready.
# Now we want a PCB maker (in Europe, America or Asia) to make the board.
# Its factory needs its own set of files. This program makes them for us, so we never have to
# prepare them by hand.


# STEP 1: Say where things are
# What:   Finds the KiCad project, kicad-cli and the folders, and reads the maker's name.
# Why:    Every later step needs these, and nobody has to type paths by hand.
# Input:  the KiCad projects folder, and the KiCad program folders on this computer.
# Output: no files, only the paths kept in the program (also the one to kicad-cli).

if '__file__' in globals():      # running main.py as a file
    SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
else:                            # Python Console: there is no file
    SCRIPT_DIR = os.getcwd()

HARDWARE_DIR      = os.path.join(SCRIPT_DIR, 'hardware')
MANUFACTURING_DIR = os.path.join(SCRIPT_DIR, 'manufacturing')

PROJECT_DIR = find_project_dir(SCRIPT_DIR)
KICAD_CLI   = find_kicad_cli()

print('PROJECT', PROJECT_DIR)
print('CLI', KICAD_CLI)
print('MANUFACTURING', MANUFACTURING_DIR)

# the maker's name is optional: python main.py jlcpcb
maker = 'generic'                                    # default
if '__file__' in globals() and len(sys.argv) > 1:    # only when run as a file
    maker = sys.argv[1].lower()

if maker not in ['pcbway', 'jlcpcb', 'generic']:
    print('No special format for', maker + ', using the generic one')
    maker = 'generic'


# STEP 2: Check that KiCad is installed
# What:   Checks that KiCad and the project were found, and prepares the remaining paths.
# Why:    Better to stop here with a clear message than to fail in the middle.
# Input:  the path to kicad-cli from step 1.
# Output: no files, a message in the console (the version, or 'KiCad was not found').

if KICAD_CLI is None:
    print('KiCad was not found, please install it')
    sys.exit(1)

if PROJECT_DIR is None:
    print('Stopped: the KiCad clock project was not found')
    sys.exit(1)

result = run_kicad(KICAD_CLI, ['version'], 'KiCad does not answer')
print('KiCad version:', result.stdout.strip())

temp_config = use_default_libraries(KICAD_CLI, result.stdout)

# inputs, always from the hardware folder, so it works the same for everybody
board     = os.path.join(HARDWARE_DIR, 'clock.kicad_pcb')
schematic = os.path.join(HARDWARE_DIR, 'clock.kicad_sch')

# outputs
report        = os.path.join(MANUFACTURING_DIR, 'drc_report.txt')
zip_path      = os.path.join(MANUFACTURING_DIR, 'clock_gerber.zip')
bom_xlsx      = os.path.join(MANUFACTURING_DIR, 'clock_BOM.xlsx')
placement_csv = os.path.join(MANUFACTURING_DIR, 'clock_placement.csv')
image_dir     = os.path.join(MANUFACTURING_DIR, 'images')
gerber_dir    = os.path.join(MANUFACTURING_DIR, 'gerber')
drill_dir     = os.path.join(MANUFACTURING_DIR, 'drill')

os.makedirs(MANUFACTURING_DIR, exist_ok = True)


# STEP 3: Copy the design and check the board
# What:   Copies the KiCad project into hardware, then runs KiCad's design rules check on it.
# Why:    All later steps work from hardware, and we never pay a factory for a board with mistakes.
# Input:  the KiCad project folder (nothing is copied if we already work from hardware).
# Output: the design in hardware, and drc_report.txt (KiCad's report).
copy_design(PROJECT_DIR, HARDWARE_DIR)
check_board(KICAD_CLI, board, report)


# STEP 4: Make the Gerber and drill files
# What:   Exports the copper, mask, paste, silkscreen and outline layers, and the holes.
# Why:    The factory makes the empty board from these files.
# Input:  clock.kicad_pcb
# Output: Gerber files (.gbr) and drill files (.drl) in the manufacturing folder.
files = export_gerbers(KICAD_CLI, board, gerber_dir, drill_dir)


# STEP 5: Pack them into one zip file
# What:   Puts the Gerber and drill files into one zip file.
# Why:    The factory wants one upload with everything in it.
# Input:  the .gbr and .drl files from step 4.
# Output: clock_gerber.zip
pack_zip(files, zip_path)


# STEP 6: Make the parts list
# What:   Writes an Excel list of the parts, with the column names of the chosen maker.
# Why:    It tells the factory which parts to buy, and how many.
# Input:  clock.kicad_sch, and the maker's name.
# Output: clock_BOM.xlsx
make_bom(KICAD_CLI, schematic, bom_xlsx, maker)


# STEP 7: Make the placement file (pick and place)
# What:   Writes where each part goes on the board and how it is turned.
# Why:    The factory needs it when it also solders the parts.
# Input:  clock.kicad_pcb, and the maker's name.
# Output: clock_placement.csv
make_placement(KICAD_CLI, board, placement_csv, maker)


# STEP 8: Make pictures of the board and the schematic
# What:   Draws the front and the back of the board on a white background, and the schematic.
# Why:    So we can see the finished board before we order it.
# Input:  clock.kicad_pcb, clock.kicad_sch
# Output: clock_front.png, clock_back.png and clock_schematic.svg in the manufacturing folder.
make_pictures(KICAD_CLI, board, image_dir)
make_schematic_picture(KICAD_CLI, schematic, image_dir)


# STEP 9: Show the result
# What:   Prints where all the new files are.
# Why:    So we look at them before we send them to the maker.
# Input:  nothing new, the names of the files made above.
# Output: a message in the console.

results = \
[
    ('Design (KiCad)', HARDWARE_DIR),
    ('Board check report', report),
    ('Gerber and drill zip', zip_path),
    ('Parts list', bom_xlsx),
    ('Placement file', placement_csv),
    ('Front picture', os.path.join(image_dir, 'clock_front.png')),
    ('Back picture', os.path.join(image_dir, 'clock_back.png')),
    ('Schematic picture', os.path.join(image_dir, 'clock_schematic.svg')),
]


print('Done. Files made for', maker + ':')
for title, path in results:
    print(f'  {title}: {path}')
print('Please look at them before you send them to the maker.')
