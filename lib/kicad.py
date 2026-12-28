import os
import shutil
import subprocess
import sys
import tempfile
from glob import glob


def version_number(exe):
    '''
    Turn the KiCad version in a path into numbers, so that 10.0 is newer than 9.0.

    Input:
        exe: the path to kicad-cli.exe, like ...\\KiCad\\10.0\\bin\\kicad-cli.exe
    Output:
        a tuple of numbers, like (10, 0)
    '''
    folder = os.path.basename(os.path.dirname(os.path.dirname(exe)))
    numbers = []

    for part in folder.split('.'):
        numbers.append(int(part))
    return tuple(numbers)


def find_kicad_cli():
    '''
    Find kicad-cli, first in PATH, then in the KiCad folders. The newest version wins.

    Input:
        nothing
    Output:
        the path to kicad-cli, or None if KiCad is not installed
    '''
    # try search in PATH
    found = shutil.which('kicad-cli')
    if found:
        return found
    # then program files
    else:
        matches = []
        program_files = os.path.join(os.environ.get('ProgramFiles', ''), 'KiCad')
        app_data = os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Programs', 'KiCad')

        for root in [program_files, app_data]:
            matches += glob(os.path.join(root, '*', 'bin', 'kicad-cli.exe'))

        if not matches:
            return None
        return max(matches, key = version_number)


def run_kicad(KICAD_CLI, arguments, error_message):
    '''
    Run one kicad-cli command. If it fails, print the messages and stop the program.

    Input:
        KICAD_CLI:     the path to kicad-cli
        arguments:     list of the arguments after kicad-cli
        error_message: what to print if the command fails
    Output:
        the result of subprocess.run, KiCad's text is in result.stdout
    '''
    result = subprocess.run([KICAD_CLI] + arguments, capture_output = True, text = True)

    if result.returncode != 0:
        print(result.stdout)
        print(result.stderr)
        print(error_message)
        sys.exit(1)

    return result


def check_setup(KICAD_CLI, PROJECT_DIR):
    '''
    Stop if KiCad or the project is missing, and prepare KiCad's libraries.

    Input:
        KICAD_CLI:   the path to kicad-cli, or None
        PROJECT_DIR: the KiCad project folder, or None
    Output:
        the temporary settings folder, or None if it was not needed.
        Keep it in a variable, the folder is deleted when nothing holds it.
    '''
    if KICAD_CLI is None:
        print('KiCad was not found, please install it')
        sys.exit(1)

    if PROJECT_DIR is None:
        print('Stopped: the KiCad clock project was not found')
        sys.exit(1)

    result = run_kicad(KICAD_CLI, ['version'], 'KiCad does not answer')
    print('KiCad version:', result.stdout.strip())

    return use_default_libraries(KICAD_CLI, result.stdout)


def use_default_libraries(KICAD_CLI, version_text):
    '''
    A KiCad that was never opened has no library list, then the board check reports
    every part. In that case use KiCad's default list from a temporary folder.

    Input:
        KICAD_CLI:    the path to kicad-cli
        version_text: the answer of 'kicad-cli version', like 10.0.9
    Output:
        the temporary folder, or None if it is not needed.
        Keep it in a variable, the folder is deleted when nothing holds it.
    '''
    version     = '.'.join(version_text.strip().split('.')[:2])    # '10.0.9' -> '10.0'
    KICAD_ROOT  = os.path.dirname(os.path.dirname(KICAD_CLI))
    config_home = os.environ.get('KICAD_CONFIG_HOME') or os.path.join(os.environ.get('APPDATA', ''), 'kicad')

    if os.path.isfile(os.path.join(config_home, version, 'fp-lib-table')):
        return None

    # use KiCad's default lists from a temporary folder, the settings on this computer stay as they are
    temp_config = tempfile.TemporaryDirectory()
    os.makedirs(os.path.join(temp_config.name, version))
    for name in ['fp-lib-table', 'sym-lib-table']:
        shutil.copy(os.path.join(KICAD_ROOT, 'share', 'kicad', 'template', name), os.path.join(temp_config.name, version))
    os.environ['KICAD_CONFIG_HOME'] = temp_config.name    # kicad-cli started from here reads it
    print('KiCad has no library list yet, using the default one')
    return temp_config
