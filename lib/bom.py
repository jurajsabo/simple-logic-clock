import csv
import os
import tempfile
import openpyxl

from lib.kicad import run_kicad


def read_parts(KICAD_CLI, schematic):
    '''
    Ask KiCad for the parts, one line for each group of the same parts.

    Input:
        KICAD_CLI: the path to kicad-cli
        schematic: the path to clock.kicad_sch
    Output:
        a list of dictionaries, one for each line
    '''
    # KiCad can only write text, so use a temporary CSV that is deleted afterwards
    with tempfile.TemporaryDirectory() as temp_dir:
        bom_csv = os.path.join(temp_dir, 'bom.csv')
        args    = ['sch', 'export', 'bom', '--fields', 'Reference,Value,Footprint,Maker,Part,Shop,Shop code,${QUANTITY}', '--group-by', 'Value,Footprint', '--ref-range-delimiter', '', '--exclude-dnp', '--output', bom_csv, schematic]
        run_kicad(KICAD_CLI, args, 'The parts list export failed')

        with open(bom_csv, newline = '', encoding = 'utf-8') as f:
            return list(csv.DictReader(f))


def bom_row(maker, number, part):
    '''
    Make one line of the Excel file, the column names depend on the maker.

    Input:
        maker:  pcbway, jlcpcb or generic
        number: the line number
        part:   one dictionary from read_parts
    Output:
        a dictionary: column name -> value
    '''
    package  = part['Footprint'].split(':')[-1]
    quantity = int(part['QUANTITY'])
    mount    = 'Surface mount' if '_SMD' in part['Footprint'] else 'Thru-hole'

    if maker == 'pcbway':
        row = \
        {
            'Line#':                     number,
            'Quantity Per Part Number':  quantity,
            'Reference Designator':      part['Reference'],
            'Part Number':               part['Value'],
            'Part Description':          part['Part'],
            'Package':                   package,
            'Type':                      mount,
            'Manufacturers Name':        part['Maker'],
            'Manufacturers Part Number': part['Value'],
            'Distributors Part Number':  part['Shop'] + ' ' + part['Shop code']
        }

    elif maker == 'jlcpcb':
        row = \
        {
            'Comment':    part['Value'],
            'Designator': part['Reference'],
            'Footprint':  package,
            'LCSC PN':    ''
        }

    else:
        row = \
        {
            'Reference Designator':     part['Reference'],
            'Quantity':                 quantity,
            'Manufacturer Part Number': part['Value'],
            'Manufacturer':             part['Maker'],
            'Description':              part['Part'],
            'Value':                    part['Value'],
            'Package':                  package
        }

    return row


def make_bom(KICAD_CLI, schematic, bom_xlsx, maker):
    '''
    Make the parts list as an Excel file.

    Input:
        KICAD_CLI: the path to kicad-cli
        schematic: the path to clock.kicad_sch
        bom_xlsx:  the Excel file to make
        maker:     pcbway, jlcpcb or generic
    Output:
        nothing returned, writes the Excel file
    '''
    parts    = read_parts(KICAD_CLI, schematic)
    workbook = openpyxl.Workbook()
    sheet    = workbook.active

    for number, part in enumerate(parts, start = 1):
        row = bom_row(maker, number, part)
        if number == 1:
            sheet.append(list(row.keys()))     # the column names
        sheet.append(list(row.values()))

    workbook.save(bom_xlsx)
    print('Parts list:', bom_xlsx, '-', len(parts), 'lines for', maker)
