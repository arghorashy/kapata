import threading
import queue
from custom_logging import debug_log
import os
from get_key_press import SpecialKeyNames, get_key_press
from custom_logging import debug_log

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
    def __init__(self):
        self.current_input = ''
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
                    if k not in SpecialKeyNames:
                        debug_log(k)
                        self.current_input += k
                    elif k == 'backspace':
                        self.current_input = self.current_input[:-1]
                    self._unhandled_ip_signal.set_signal()

            except (KeyboardInterrupt, SystemExit):
                os.system('stty sane')
                    




    