import os
import sys
from glob import glob


def find_script_dir():
    '''
    Find the folder of this program, also from the Python Console.

    Input:
        nothing
    Output:
        the folder of main.py
    '''
    lib_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.dirname(lib_dir)    # main.py is one folder above lib


def read_maker():
    '''
    Read the maker's name from the command line, like python main.py jlcpcb.

    Input:
        nothing, reads sys.argv
    Output:
        'pcbway', 'jlcpcb' or 'generic' (also when no name or an unknown one is given)
    '''
    maker = 'generic'                                                        # default
    if len(sys.argv) > 1 and os.path.basename(sys.argv[0]) == 'main.py':    # only when run as a file
        maker = sys.argv[1].lower()

    if maker not in ['pcbway', 'jlcpcb', 'generic']:
        print('No special format for', maker + ', using the generic one')
        maker = 'generic'

    return maker


def find_project_dir(SCRIPT_DIR):
    '''
    Find the folder of the KiCad clock project. Our own folders are tried first,
    the hardware folder of this program last.

    Input:
        SCRIPT_DIR: the folder of main.py
    Output:
        the first folder which has clock.kicad_pcb, or None
    '''
    home  = os.path.expanduser('~')
    clock = os.path.join('KiCad', '*', 'projects', 'clock')

    # check suspicious folders
    mine     = os.path.join(home, 'KiCadProjects', 'clock')
    default  = os.path.join(home, 'Documents', clock)
    onedrive = os.path.join(home, 'OneDrive', 'Documents', clock)

    repo     = os.path.join(SCRIPT_DIR, 'hardware')    # for others, the design that comes with the program

    patterns = [mine, default, onedrive, repo]
    for pattern in patterns:
        for folder in glob(pattern):
            if os.path.isfile(os.path.join(folder, 'clock.kicad_pcb')):
                return folder
    return None
