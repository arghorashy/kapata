import sys

'''
This class has some serious limitations:
  - You cannot safely print anything to stdout outside of this class.
  - Only printing single strings / newlines are supported.
  - You cannot safely print a char that sends the cursor to the next line.
'''
class CursorMgr:
    def __init__(self):
        self._cursor_pos = (1, 1)

    def print_lns(self, num: int):
        for _ in range(0, num):
            sys.stdout.write('\n')
        self._cursor_pos = (1, self._cursor_pos[1] + num)

    def print(self, char: str):
        sys.stdout.write(char)
        self._cursor_pos = (self._cursor_pos[0] + 1, self._cursor_pos[1])

    def move_cursor(self, x1: int, y1: int):
        x0, y0 = self._cursor_pos
        if x0 != x1:
            if x1 > x0:
                sys.stdout.write(u"\u001b[%dC" % (x1 - x0))
            else: 
                sys.stdout.write(u"\u001b[%dD" % (x0 - x1))
        if y0 != y1:
            if y1 > y0:
                sys.stdout.write(u"\u001b[%dB" % (y1 - y0))
            else:
                sys.stdout.write(u"\u001b[%dA" % (y0 - y1))
        self._cursor_pos = (x1, y1)

    def print_at(self, x1: int, y1: int, char: str):
        self.move_cursor(x1, y1)
        self.print(char)

    def flush(self):
        sys.stdout.flush()
