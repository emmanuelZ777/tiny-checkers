"""Regenerate main.py from engine_src.py.

main.py is engine_src.py without the __main__ guard, zlib-compressed and
base85-encoded so the whole engine fits the 4096-byte entry limit.
"""
import base64
import zlib

src = open("engine_src.py", encoding="utf-8").read()
src = src.split('if __name__ == "__main__":')[0] + "main()\n"
z = base64.b85encode(zlib.compress(src.encode(), 9)).decode()
out = "import base64,zlib\nexec(zlib.decompress(base64.b85decode(b'" + z + "')))\n"
open("main.py", "w", encoding="ascii", newline="\n").write(out)
print("main.py", len(out))
