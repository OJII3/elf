from pathlib import Path

from joints import joints
from model import build, command
from pelvis import pelvis
from shells import legs, waist

if __name__ == '__main__':
    pelvis()
    joints()
    legs()
    waist()
    command('browser.visibility', folder='sketches', visible=False)
    build(Path(__file__).resolve().parents[2] / 'cad' / 'direct-knee.sc')
