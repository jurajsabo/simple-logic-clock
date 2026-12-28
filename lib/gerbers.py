import os
import zipfile
from glob import glob

from lib.kicad import run_kicad


def export_gerbers(KICAD_CLI, board, gerber_dir, drill_dir):
    '''
    Make the Gerber and drill files of the board.

    Input:
        KICAD_CLI:  the path to kicad-cli
        board:      the path to clock.kicad_pcb
        gerber_dir: the folder for the Gerber files
        drill_dir:  the folder for the drill file
    Output:
        a list of the paths of all .gbr and .drl files
    '''
    os.makedirs(gerber_dir, exist_ok = True)
    os.makedirs(drill_dir,  exist_ok = True)

    layers  = 'F.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts'
    gerbers = run_kicad(KICAD_CLI, ['pcb', 'export', 'gerbers', '--no-protel-ext', '--layers', layers, '--output',  gerber_dir, board], 'The Gerber export failed')
    drill   = run_kicad(KICAD_CLI, ['pcb', 'export', 'drill', '--output',  drill_dir, board], 'The Drill export failed')

    print('GERBERS:')
    print(gerbers.stdout.strip())
    print('DRILL:')
    print(drill.stdout.strip())

    gerber_files = glob(os.path.join(gerber_dir, '*.gbr'))
    drill_files  = glob(os.path.join(drill_dir, '*.drl'))
    return gerber_files + drill_files


def pack_zip(files, zip_path):
    '''
    Pack the files into one zip file, without their folders.

    Input:
        files:    a list of file paths
        zip_path: the zip file to make
    Output:
        nothing returned, writes the zip file
    '''
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as archive:
        for file in files:
            archive.write(file, os.path.basename(file))

    print('Zip file:', zip_path)
