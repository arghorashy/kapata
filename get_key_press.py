import os
import sys
import termios
import tty

from custom_logging import debug_log

special_key_mapping = {
    127: "backspace",
    10: "return",
    9: "tab",
    27: "esc",
    65: "up",
    66: "down",
    67: "right",
    68: "left",
}


def get_key_press():
    old_settings = termios.tcgetattr(sys.stdin)
    tty.setcbreak(sys.stdin.fileno())
    try:
        while True:
            b = os.read(sys.stdin.fileno(), 3).decode()
            if b == "\n":
                return "return"
            if b == "\x7f":
                return "backspace"
            if len(b) == 3 and ord(b[2]) in special_key_mapping.keys():
                return special_key_mapping[ord(b[2])]
            elif ord(b) in special_key_mapping.keys():
                return special_key_mapping[ord(b)]
            else:
                return b
    finally:
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)
