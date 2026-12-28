import os
from glob import glob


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
