# SPDX-License-Identifier: CC-BY-NC-SA-4.0
"""Single bounded job to the one Linux usblp node mapped by the operator."""
import os
import stat
import sys


def write_job(data):
    fd = os.open('/dev/usb/lp0', os.O_WRONLY | os.O_NOFOLLOW)
    try:
        info = os.fstat(fd)
        if not (stat.S_ISCHR(info.st_mode) and os.major(info.st_rdev) == 180
                and os.minor(info.st_rdev) < 16):
            raise OSError('Expected a Linux USB printer')
        rest = memoryview(data)
        while rest:
            n = os.write(fd, rest)
            if n <= 0:
                raise OSError('Incomplete USB transfer')
            rest = rest[n:]
    finally:
        os.close(fd)


if __name__ == '__main__':
    write_job(sys.stdin.buffer.read())
