import os
import re
import shutil
import tempfile
from PIL import Image

from lib.kicad import run_kicad


def copy_board(board, board_copy, model_dir):
    '''
    The board asks for .stpZ models, some computers have only the .step ones.
    Copy the board and change the names where needed.

    Input:
        board:      the path to clock.kicad_pcb
        board_copy: where to save the copy
        model_dir:  the 3D model folder of KiCad
    Output:
        a set of the models which are not installed
    '''
    no_model = set()

    def installed_model(match):
        '''
        Choose the model name for one place in the board file.

        Input:
            match: the found model name, from re.sub
        Output:
            the text to put into the copy of the board
        '''
        path = os.path.join(model_dir, match.group(1))
        if os.path.isfile(path + '.stpZ'):
            return match.group(0)
        if not os.path.isfile(path + '.step'):
            no_model.add(match.group(1))
        return match.group(0).replace('.stpZ"', '.step"')

    with open(board, encoding = 'utf-8') as f:
        text = f.read()

    with open(board_copy, 'w', encoding = 'utf-8') as f:
        f.write(re.sub(r'\$\{KICAD10_3DMODEL_DIR\}/([^"]+)\.stpZ"', installed_model, text))

    return no_model


def on_white(render, picture_path):
    '''
    Put the picture of the board on a plain white background.

    Input:
        render:       the picture from KiCad, with a transparent background
        picture_path: where to save the result
    Output:
        nothing returned, writes the picture
    '''
    with Image.open(render) as picture:
        picture = picture.convert('RGBA')
        white   = Image.new('RGBA', picture.size, 'white')
        # the board on top of white
        white.alpha_composite(picture)
        white.convert('RGB').save(picture_path)


def make_pictures(KICAD_CLI, board, image_dir):
    '''
    Draw the front and the back of the board.

    Input:
        KICAD_CLI: the path to kicad-cli
        board:     the path to clock.kicad_pcb
        image_dir: the folder for the pictures
    Output:
        nothing returned, writes clock_front.png and clock_back.png
    '''
    os.makedirs(image_dir, exist_ok = True)
    model_dir = os.path.join(os.path.dirname(os.path.dirname(KICAD_CLI)), 'share', 'kicad', '3dmodels')

    with tempfile.TemporaryDirectory() as temp_dir:
        board_copy = os.path.join(temp_dir, 'clock.kicad_pcb')
        no_model   = copy_board(board, board_copy, model_dir)

        for side, name in [('top', 'clock_front.png'), ('bottom', 'clock_back.png')]:
            render = os.path.join(temp_dir, name)
            # size and zoom fit the shape of our board, so it fills the picture
            args   = ['pcb', 'render', '--side', side, '--width', '3200', '--height', '1700', '--zoom', '1.9', '--background', 'transparent', '--use-board-stackup-colors', '--output', render, board_copy]
            run_kicad(KICAD_CLI, args, 'The picture export failed')
            on_white(render, os.path.join(image_dir, name))

    print('Pictures: clock_front.png and clock_back.png')

    if no_model:
        print('Warning: these 3D models are not installed, so parts are missing in the pictures:')
        for name in sorted(no_model):
            print('  ', name)


def make_schematic_picture(KICAD_CLI, schematic, image_dir):
    '''
    Draw the schematic as an SVG picture, it stays sharp when we zoom in.

    Input:
        KICAD_CLI: the path to kicad-cli
        schematic: the path to clock.kicad_sch
        image_dir: the folder for the pictures
    Output:
        nothing returned, writes clock_schematic.svg
    '''
    os.makedirs(image_dir, exist_ok = True)

    with tempfile.TemporaryDirectory() as temp_dir:
        args = ['sch', 'export', 'svg', '--exclude-drawing-sheet', '--output', temp_dir, schematic]
        run_kicad(KICAD_CLI, args, 'The schematic picture export failed')
        shutil.move(os.path.join(temp_dir, 'clock.svg'), os.path.join(image_dir, 'clock_schematic.svg'))

    print('Pictures: clock_schematic.svg')
