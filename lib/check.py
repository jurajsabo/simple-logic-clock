import os
import shutil
from glob import glob

from lib.kicad import run_kicad

# the files of the design, kept in the hardware folder
DESIGN_FILES = ['clock.kicad_sch', 'clock.kicad_pcb', 'clock.kicad_pro', 'clock.kicad_dru', 'clock.kicad_sym','sym-lib-table', 'fp-lib-table']


def check_board(KICAD_CLI, board, report):
    '''
    Run the design rules check of KiCad. Errors and warnings stop the program.

    Input:
        KICAD_CLI: the path to kicad-cli
        board:     the path to clock.kicad_pcb
        report:    where to save the report
    Output:
        nothing returned, writes the report file and prints the summary
    '''
    os.makedirs(os.path.dirname(report), exist_ok = True)    # the first file we write there

    check = run_kicad(KICAD_CLI, ['pcb', 'drc', '--output', report, '--severity-all', '--schematic-parity', '--exit-code-violations', board], 'The board check failed, see ' + report)
    print('KiCad check:', check.stdout)


def copy_design(PROJECT_DIR, HARDWARE_DIR):
    '''
    Keep a copy of the design, others need it to change the clock.
    Does nothing when we already work from that copy.

    Input:
        PROJECT_DIR:  the KiCad project folder
        HARDWARE_DIR: the folder for the copy
    Output:
        nothing returned, writes the files into HARDWARE_DIR
    '''
    if PROJECT_DIR == HARDWARE_DIR:    # we already work from the hardware folder
        return

    os.makedirs(HARDWARE_DIR, exist_ok = True)

    for name in DESIGN_FILES:
        shutil.copy2(os.path.join(PROJECT_DIR, name), HARDWARE_DIR)

    # our own footprints, emptied first so removed parts do not stay behind
    footprint_dir = os.path.join(HARDWARE_DIR, 'clock.pretty')
    for old in glob(os.path.join(footprint_dir, '*.kicad_mod')):
        os.remove(old)
    shutil.copytree(os.path.join(PROJECT_DIR, 'clock.pretty'), footprint_dir, dirs_exist_ok = True)
    print('Design copied to', HARDWARE_DIR)
