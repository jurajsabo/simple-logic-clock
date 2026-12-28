import csv
import os
import tempfile

from lib.kicad import run_kicad


def read_positions(KICAD_CLI, board):
    '''
    Ask KiCad where each part goes and how it is turned.

    Input:
        KICAD_CLI: the path to kicad-cli
        board:     the path to clock.kicad_pcb
    Output:
        a list of dictionaries, one for each part, in millimetres
    '''
    with tempfile.TemporaryDirectory() as temp_dir:
        pos_csv = os.path.join(temp_dir, 'pos.csv')
        args    = ['pcb', 'export', 'pos', '--format', 'csv', '--units', 'mm', '--exclude-dnp', '--output', pos_csv, board]
        run_kicad(KICAD_CLI, args, 'The placement export failed')

        with open(pos_csv, newline = '', encoding = 'utf-8') as f:
            return list(csv.DictReader(f))


def make_placement(KICAD_CLI, board, placement_csv, maker):
    '''
    Make the placement file with the column names of the maker.

    Input:
        KICAD_CLI:     the path to kicad-cli
        board:         the path to clock.kicad_pcb
        placement_csv: the CSV file to make
        maker:         pcbway, jlcpcb or generic
    Output:
        nothing returned, writes the CSV file
    '''
    positions = read_positions(KICAD_CLI, board)

    with open(placement_csv, 'w', newline = '', encoding = 'utf-8') as f:
        writer = csv.writer(f)

        if maker == 'jlcpcb':
            writer.writerow(['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'])
            for p in positions:
                writer.writerow([p['Ref'], p['PosX'], p['PosY'], p['Side'].title(), p['Rot']])

        else:    # pcbway and generic use the same columns
            writer.writerow(['Designator', 'X', 'Y', 'Rotation', 'Side'])
            for p in positions:
                writer.writerow([p['Ref'], p['PosX'], p['PosY'], p['Rot'], p['Side'].title()])

    print('Placement file:', placement_csv, '-', len(positions), 'parts')
