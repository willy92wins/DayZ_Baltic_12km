"""Bounded Windows debug-event observer for trusted local build tools.

CREATE_PROCESS pauses the new process, allowing image/argv observation before
short-lived converters exit. This is not a sandbox or a full DLL attestation.
Win32 definitions: see plans/baltic-world-binding-20261111.md.
"""
import ctypes as C
from ctypes import wintypes as W
import hashlib
import json
import msvcrt
import os
from pathlib import Path
import subprocess
import sys
import time

sys.path.insert(0, 'E:/DayZ-Baltic-Build/shape-repair-20261025/dry-road-build-dependencies-20261028')
import psutil

P = C.c_void_p
D = W.DWORD
H = W.HANDLE


class ExceptionRecord(C.Structure):
    _fields_ = [('code', D), ('flags', D), ('record', P), ('address', P),
                ('count', D), ('information', C.c_size_t * 15)]


class ExceptionInfo(C.Structure):
    _fields_ = [('record', ExceptionRecord), ('first_chance', D)]


class CreateProcessInfo(C.Structure):
    _fields_ = [('file', H), ('process', H), ('thread', H), ('base', P),
                ('debug_offset', D), ('debug_size', D), ('tls', P),
                ('start', P), ('image_name', P), ('unicode', W.WORD)]


class LoadDllInfo(C.Structure):
    _fields_ = [('file', H), ('base', P), ('debug_offset', D), ('debug_size', D),
                ('image_name', P), ('unicode', W.WORD)]


class DebugUnion(C.Union):
    _fields_ = [('exception', ExceptionInfo), ('create', CreateProcessInfo),
                ('dll', LoadDllInfo), ('exit_code', D)]


class DebugEvent(C.Structure):
    _fields_ = [('code', D), ('pid', D), ('tid', D), ('u', DebugUnion)]


if C.sizeof(P) != 8 or C.sizeof(DebugEvent) != 176:
    raise RuntimeError('Requires the 64-bit GIS interpreter / Win32 ABI')

K = C.WinDLL('kernel32', use_last_error=True)
for name, args, result in [
    ('WaitForDebugEvent', [C.POINTER(DebugEvent), D], W.BOOL),
    ('ContinueDebugEvent', [D, D, D], W.BOOL),
    ('DebugSetProcessKillOnExit', [W.BOOL], W.BOOL),
    ('CloseHandle', [H], W.BOOL),
    ('GetCurrentProcess', [], H),
    ('DuplicateHandle', [H, H, H, C.POINTER(H), D, W.BOOL, D], W.BOOL),
    ('TerminateProcess', [H, W.UINT], W.BOOL),
]:
    f = getattr(K, name)
    f.argtypes, f.restype = args, result


def check(value):
    if not value:
        raise C.WinError(C.get_last_error())


def file_hash(handle):
    if not handle:
        raise ValueError('MISSING_IMAGE_HANDLE')
    duplicate = H()
    current = K.GetCurrentProcess()
    check(K.DuplicateHandle(current, handle, current, C.byref(duplicate), 0, False, 2))
    try:
        fd = msvcrt.open_osfhandle(duplicate.value, os.O_RDONLY | os.O_BINARY)
    except BaseException:
        K.CloseHandle(duplicate)
        raise
    with os.fdopen(fd, 'rb') as stream:
        before = os.fstat(stream.fileno())
        if before.st_size > 67108864:
            raise ValueError('IMAGE_SIZE_LIMIT')
        stream.seek(0)
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
        after = os.fstat(stream.fileno())
        if (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) != (
                after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns):
            raise ValueError('IMAGE_CHANGED')
    return digest


def save(path, value):
    data = json.dumps(value, indent=2).encode()
    if len(data) > 33554432:
        raise ValueError('RECEIPT_LIMIT')
    path.write_bytes(data)


def run(command, cwd, output, seconds, validate, env_extra=None, raw_command=None,
        diskroot=None, rss_cap=2147483648):
    """Each call runs on its launching thread and owns only its debug chain.

    validate(row, previously_observed) raises before a rejected child resumes.
    Failure closes the chain by process handles, draining EXIT events for 5s.
    An outer supervisor can terminate this debugger; Windows then kills its
    attached debuggees (explicit DebugSetProcessKillOnExit(True)).
    """
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    started, tick = time.time(), time.monotonic()
    env = os.environ.copy()
    env.update(env_extra or {})
    env.pop('PWD', None)
    rows, active, counts = [], {}, {}
    reason, stop_at = None, None
    root_exit, peak, disk_peak = None, 0, 0
    next_monitor = 0
    next_disk = 0
    breakpoints = set()
    exception_events = []

    def fail(why):
        nonlocal reason, stop_at
        if reason is None:
            reason, stop_at = why, time.monotonic() + 5
        for entry in active.values():
            K.TerminateProcess(entry['handle'], 15)

    with (output/'stdout').open('wb') as stdout, (output/'stderr').open('wb') as stderr:
        child = subprocess.Popen(raw_command or command, cwd=cwd, env=env,
                                 stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr,
                                 creationflags=0x08000001)
        try:
            check(K.DebugSetProcessKillOnExit(True))
            save(output/'running.json', {'pid': child.pid, 'command': command,
                                        'budget': seconds, 'started': started})
            while root_exit is None or active:
                if reason and time.monotonic() >= stop_at:
                    break
                if not reason and time.monotonic()-tick > seconds:
                    fail('TIMEOUT')
                event = DebugEvent()
                if not K.WaitForDebugEvent(C.byref(event), 50):
                    err = C.get_last_error()
                    if err != 121:  # ERROR_SEM_TIMEOUT
                        fail('WAIT_ERROR:' + str(err))
                else:
                    status = 0x00010002  # DBG_CONTINUE
                    counts[str(event.code)] = counts.get(str(event.code), 0) + 1
                    try:
                        if event.code == 3:
                            info = event.u.create
                            entry = {'handle': info.process, 'row': None}
                            if event.pid in active:
                                if info.file:
                                    K.CloseHandle(info.file)
                                raise ValueError('DUPLICATE_LIVE_PID')
                            active[event.pid] = entry
                            try:
                                if len(rows) >= 16000:
                                    raise ValueError('PROCESS_COUNT_LIMIT')
                                proc = psutil.Process(event.pid)
                                parent = proc.ppid()
                                row = {'pid': event.pid, 'birth': proc.create_time(),
                                       'parent_pid': parent, 'exe': proc.exe(),
                                       'argv': proc.cmdline(), 'cwd': proc.cwd(),
                                       'image_sha256': file_hash(info.file),
                                       'observed_at': time.time(), 'exit_code': None}
                                if not row['exe'] or not row['argv']:
                                    raise ValueError('INCOMPLETE_PROCESS')
                                row['key'] = str(event.pid) + ':' + str(row['birth'])
                                row['parent_key'] = (active.get(parent, {}).get('row') or {}).get('key')
                                entry['row'] = row
                                prior = list(rows)
                                rows.append(row)
                                validate(row, prior)
                            finally:
                                if info.file:
                                    K.CloseHandle(info.file)
                            if reason:
                                K.TerminateProcess(info.process, 15)
                        elif event.code == 5:
                            entry = active.pop(event.pid)
                            if entry['row']:
                                entry['row'].update(exit_code=int(event.u.exit_code), exited_at=time.time())
                            if event.pid == child.pid:
                                root_exit = int(event.u.exit_code)
                        elif event.code == 6:
                            if event.u.dll.file:
                                K.CloseHandle(event.u.dll.file)
                        elif event.code == 1:
                            ex = event.u.exception
                            pair = ((active.get(event.pid, {}).get('row') or {}).get('key'), ex.record.code)
                            if ex.first_chance and ex.record.code in (0x80000003, 0x4000001f) and pair not in breakpoints:
                                breakpoints.add(pair)  # initial native/WOW64 loader breakpoint
                            else:
                                status = 0x80010001  # preserve application exception handling
                                if len(exception_events) < 256:
                                    exception_events.append({'pid': event.pid, 'code': int(ex.record.code),
                                                             'first_chance': bool(ex.first_chance)})
                                if not ex.first_chance:
                                    fail('UNHANDLED_EXCEPTION:' + hex(ex.record.code))
                        elif event.code == 9:
                            fail('RIP_EVENT')
                    except Exception as exc:
                        fail('OBSERVATION_ERROR:' + type(exc).__name__ + ':' + str(exc))
                    finally:
                        if not K.ContinueDebugEvent(event.pid, event.tid, status):
                            fail('CONTINUE_ERROR:' + str(C.get_last_error()))
                if reason:
                    fail(reason)
                    continue
                elapsed = time.monotonic()-tick
                if elapsed >= next_monitor:
                    next_monitor = elapsed + .5
                    try:
                        rss = 0
                        for pid, entry in active.items():
                            try:
                                p = psutil.Process(pid)
                                if entry['row'] and p.create_time() == entry['row']['birth']:
                                    rss += p.memory_info().rss
                            except psutil.NoSuchProcess:
                                pass
                        peak = max(peak, rss)
                        if rss > rss_cap:
                            fail('MEMORY_LIMIT')
                        if any((output/n).stat().st_size > 33554432 for n in ('stdout', 'stderr')):
                            fail('LOG_LIMIT')
                        if diskroot and elapsed >= next_disk:
                            next_disk = elapsed + 5
                            size, count = 0, 0
                            for path in Path(diskroot).rglob('*'):
                                count += 1
                                if count > 32768:
                                    raise ValueError('DISK_ENTRY_LIMIT')
                                st = path.lstat()
                                if getattr(st, 'st_file_attributes', 0) & 1024:
                                    raise ValueError('OUTPUT_REPARSE')
                                if path.is_file():
                                    size += st.st_size
                            disk_peak = max(disk_peak, size)
                            if size > 2147483648:
                                fail('DISK_LIMIT')
                    except Exception as exc:
                        fail('MONITOR_ERROR:' + str(exc))
        finally:
            if active or root_exit is None:
                fail(reason or 'INCOMPLETE_EVENTS')
                # Popen owns a separate root handle; do not kill by image name/PID.
                if child.poll() is None:
                    child.kill()
            try:
                child.wait(timeout=5)
            except subprocess.TimeoutExpired:
                reason = reason or 'WAIT_EXIT_TIMEOUT'
    result = {'root_pid': child.pid, 'rc': child.returncode, 'reason': reason,
              'started': started, 'finished': time.time(), 'seconds': time.monotonic()-tick,
              'events': counts, 'processes': rows, 'exception_events': exception_events,
              'all_exited': not active and root_exit is not None,
              'peak_rss_sampled': peak, 'disk_peak_sampled': disk_peak,
              'command': command, 'cwd': str(cwd), 'env_extra': env_extra or {},
              'raw_command': raw_command, 'method': 'DEBUG_PROCESS',
              'full_dll_attestation': False}
    save(output/'completion.json', result)
    return result
