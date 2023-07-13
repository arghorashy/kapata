import os

from utils import nonethrows

LOGS_DIRECTORY = "logs"


def debug_log(*stuff):
    if (len) == 0:
        return
    output = None
    for part in stuff:
        if output is None:
            output = str(part)
        else:
            output += ' ' + str(part)
    if not os.path.exists(LOGS_DIRECTORY):
        os.makedirs(LOGS_DIRECTORY)
    f = open(LOGS_DIRECTORY + "/debug.log", "a")
    f.write(nonethrows(output) + '\n')
    f.close()