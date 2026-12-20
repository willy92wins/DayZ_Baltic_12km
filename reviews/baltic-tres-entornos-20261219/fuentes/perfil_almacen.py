from importlib.util import find_spec
from pathlib import Path
import platform
print(platform.python_version(),{n:bool(find_spec(n))for n in ('zstandard','py7zr','lzma','xxhash','psutil')})
if find_spec('psutil'):
 import psutil
 print('Memoria disponible MiB',round(psutil.virtual_memory().available/2**20))
