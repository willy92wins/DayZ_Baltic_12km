"""Bounded LZO1X block reader; reports consumed input for embedded WRP blocks.

Derived from the local, previously exercised PAA reader. The PAA reader remains
unchanged. A prefix ends at the explicit 11 00 00 marker, not at file EOF.
"""


def decompress(src, size, check=None):
    if check is not None:
        check()
    if not 0 < size <= 33554432 or not src:
        raise ValueError('LZO_SIZE')
    dst = bytearray()
    ip = 0

    def byte():
        nonlocal ip
        if check is not None and ip & 4095 == 0:
            check()
        if ip >= len(src):
            raise ValueError('LZO_INPUT')
        value = src[ip]
        ip += 1
        return value

    def literals(count):
        nonlocal ip
        if check is not None:
            check()
        if count < 0 or ip+count > len(src) or len(dst)+count > size:
            raise ValueError('LZO_LITERAL_BOUNDS')
        dst.extend(src[ip:ip+count])
        ip += count

    def match(pos, count):
        if not 0 <= pos < len(dst) or count < 0 or len(dst)+count > size:
            raise ValueError('LZO_MATCH_BOUNDS')
        for index in range(count):
            if check is not None and index & 16383 == 0:
                check()
            dst.append(dst[pos])
            pos += 1

    t = 0
    if src[0] > 17:
        t = byte()-17
        literals(t)
        state = 'match_next_read' if t < 4 else 'first_literal_run'
    else:
        state = 'loop_top'
    while True:
        if state == 'loop_top':
            t = byte()
            if t >= 16:
                state = 'match'
                continue
            if t == 0:
                v = byte()
                while v == 0:
                    t += 255
                    v = byte()
                t += 15+v
            literals(t+3)
            state = 'first_literal_run'
            continue
        if state == 'first_literal_run':
            t = byte()
            if t >= 16:
                state = 'match'
                continue
            pos = len(dst)-(1+0x800)-(t >> 2)-(byte() << 2)
            match(pos, 3)
            state = 'match_done'
            continue
        if state == 'match_next_read':
            t = byte()
            state = 'match'
            continue
        if state == 'match':
            if t >= 64:
                pos = len(dst)-1-((t >> 2) & 7)-(byte() << 3)
                count = (t >> 5)+1
            elif t >= 32:
                t &= 31
                if t == 0:
                    v = byte()
                    while v == 0:
                        t += 255
                        v = byte()
                    t += 31+v
                count = t+2
                distance = byte() | (byte() << 8)
                pos = len(dst)-1-(distance >> 2)
            elif t >= 16:
                pos = len(dst)-((t & 8) << 11)
                t &= 7
                if t == 0:
                    v = byte()
                    while v == 0:
                        t += 255
                        v = byte()
                    t += 7+v
                count = t+2
                distance = byte() | (byte() << 8)
                pos -= distance >> 2
                if pos == len(dst):
                    if count != 3 or distance != 0 or len(dst) != size:
                        raise ValueError('LZO_END_MARKER')
                    return bytes(dst), ip
                pos -= 0x4000
            else:
                pos = len(dst)-1-(t >> 2)-(byte() << 2)
                count = 2
            match(pos, count)
            state = 'match_done'
        if state == 'match_done':
            t = src[ip-2] & 3
            if t == 0:
                state = 'loop_top'
                continue
            literals(t)
            state = 'match_next_read'
