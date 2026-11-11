# Extracted function only from pinned historical PAA reader; bounds added.
def lzo1x_decompress(src, out_len):
    """Minimal LZO1X decompressor (as used by PAA mipmaps), a direct translation of the reference lzo1x_d.ch."""
    dst = bytearray()
    ip = 0
    t = 0
    if src[0] > 17:
        t = src[0] - 17
        ip = 1
        dst += src[ip:ip + t]
        ip += t
        state = 'match_next_read' if t < 4 else 'first_literal_run'
    else:
        state = 'loop_top'
    while True:
        if len(dst) > out_len: raise ValueError("LZO output overflow")
        if state == 'loop_top':
            t = src[ip]
            ip += 1
            if t >= 16:
                state = 'match'
                continue
            if t == 0:
                while src[ip] == 0:
                    t += 255
                    ip += 1
                t += 15 + src[ip]
                ip += 1
            t += 3
            dst += src[ip:ip + t]
            ip += t
            state = 'first_literal_run'
            continue
        if state == 'first_literal_run':
            t = src[ip]
            ip += 1
            if t >= 16:
                state = 'match'
                continue
            m_pos = len(dst) - (1 + 0x0800) - (t >> 2) - (src[ip] << 2)
            ip += 1
            if not 0 <= m_pos < len(dst) or len(dst) + 3 > out_len: raise ValueError("LZO match bounds")
            for _ in range(3):
                dst.append(dst[m_pos])
                m_pos += 1
            state = 'match_done'
            continue
        if state == 'match_next_read':
            t = src[ip]
            ip += 1
            state = 'match'
            continue
        if state == 'match':
            if t >= 64:
                m_pos = len(dst) - 1 - ((t >> 2) & 7) - (src[ip] << 3)
                ip += 1
                n = (t >> 5) - 1 + 2
            elif t >= 32:
                t &= 31
                if t == 0:
                    while src[ip] == 0:
                        t += 255
                        ip += 1
                    t += 31 + src[ip]
                    ip += 1
                n = t + 2
                d = src[ip] | (src[ip + 1] << 8)
                ip += 2
                m_pos = len(dst) - 1 - (d >> 2)
                t = d
            elif t >= 16:
                m_pos = len(dst) - ((t & 8) << 11)
                t &= 7
                if t == 0:
                    while src[ip] == 0:
                        t += 255
                        ip += 1
                    t += 7 + src[ip]
                    ip += 1
                n = t + 2
                d = src[ip] | (src[ip + 1] << 8)
                ip += 2
                m_pos -= d >> 2
                if m_pos == len(dst):
                    if len(dst) != out_len or ip != len(src): raise ValueError("LZO length")
                    return bytes(dst), ip       # end of stream
                m_pos -= 0x4000
                t = d
            else:
                m_pos = len(dst) - 1 - (t >> 2) - (src[ip] << 2)
                ip += 1
                n = 2
            if not 0 <= m_pos < len(dst) or len(dst) + n > out_len: raise ValueError("LZO match bounds")
            for _ in range(n):
                dst.append(dst[m_pos])
                m_pos += 1
            state = 'match_done'
        if state == 'match_done':
            t = src[ip - 2] & 3
            if t == 0:
                state = 'loop_top'
                continue
            dst += src[ip:ip + t]
            ip += t
            state = 'match_next_read'
