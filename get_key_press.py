import sys, tty, os, termios
from custom_logging import debug_log

key_mapping = {
    127: 'backspace',
    10: 'return',
    32: 'space',
    9: 'tab',
    27: 'esc',
    65: 'up',
    66: 'down',
    67: 'right',
    68: 'left'
}

SpecialKeyNames = set(key_mapping.values())

def get_key_press():
    old_settings = termios.tcgetattr(sys.stdin)
    tty.setcbreak(sys.stdin.fileno())
    try:
        while True:
            b = os.read(sys.stdin.fileno(), 3).decode()
            if b == '\n':
                return 'return'
            if b == '\x7f':
                return 'backspace'
            if b == chr(27):
                return 'esc'
            elif len(b) == 3:
                k = ord(b[2])
            else:
                return b
            return key_mapping.get(k, chr(k))
    finally:
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)
