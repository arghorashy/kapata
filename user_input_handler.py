import threading
import queue
import os
import signal
import sys
from get_key_press import special_key_mapping, get_key_press
from enum import Enum
from inspect_mgr import InspectMgr
from mode_state import AppMode, ModeState

WORK_TOKEN = object()


class ThreadSafeSignal:
    def __init__(self):
        self._queue = queue.Queue()

    def set_signal(self):
        self._queue.put(WORK_TOKEN)

    def wait_for_signal(self, timeout_ms) -> bool:
        q = self._queue
        try:
            _ = q.get(timeout=float(timeout_ms)/1000)
            self._clear_signal
            return True
        except queue.Empty:
            return False

    def _clear_signal(self):
        q = self._queue
        try:
            while True:
                _ = q.get()
        except queue.Empty:
            pass

class UserInputHandler(threading.Thread):
    def __init__(self, inspect_mgr: InspectMgr):
        self._inspect_mgr = inspect_mgr

        self.current_input = ''
        self.mode_state = ModeState(AppMode.RESOURCES)

        self._unhandled_ip_signal = ThreadSafeSignal()

        threading.Thread.__init__(self)
        self.thread_name = 'user_input_handler'
        self.thread_ID = 1000

    def wait_for_user_input(self, timeout_ms: int) -> bool:
        return self._unhandled_ip_signal.wait_for_signal(timeout_ms)

    def run(self):
        while True:
            try:
                while True:
                    k = get_key_press()
                    if self.mode_state.capture_keystrokes:
                        continue
                    elif self.mode_state.mode == AppMode.INSPECT:
                        self._handle_inspect_keystrokes(k)
                    elif k not in special_key_mapping.values():
                        self.current_input += k
                    elif k == 'backspace':
                        self.current_input = self.current_input[:-1]
                    elif k == 'esc':
                        self.current_input = ''
                    elif k == 'return':
                        cmd = self.current_input
                        self.current_input = ''
                        self._parse_cmd(cmd)
                    self._unhandled_ip_signal.set_signal()

            except (KeyboardInterrupt, SystemExit):
                os.system('stty sane')

    def _parse_cmd(self, cmd: str):
        if cmd == 'show resources':
            self.mode_state = ModeState(AppMode.RESOURCES)
        elif cmd == 'show jobs':
            self.mode_state = ModeState(AppMode.JOBS)
        elif cmd == 'show activities':
            self.mode_state = ModeState(AppMode.ACTIVITIES)
        elif cmd == 'inspect':
            self.mode_state = ModeState(AppMode.INSPECT)
        elif cmd == 'q' or cmd == 'quit':
            # Move cursor all the way down and to the left before killing.
            sys.stdout.write(u"\u001b[%dD" % 1000) # left
            sys.stdout.write(u"\u001b[%dB" % 1000) # down
            sys.stdout.flush()
            os.kill(os.getpid(), signal.SIGTERM)

    def _handle_inspect_keystrokes(self, k: str) -> None:
        if k == 'esc':
            self.mode_state = ModeState(AppMode.NONE)
        elif k == 'up':
            self._inspect_mgr.up()
        elif k == 'down':
            self._inspect_mgr.down()
        elif k == 'left':
            self._inspect_mgr.left()
        elif k == 'right':
            self._inspect_mgr.right()

                    




    