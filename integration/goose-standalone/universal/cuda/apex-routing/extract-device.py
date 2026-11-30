from pathlib import Path
import re
import sys

source, output = map(Path, sys.argv[1:3])
code = source.read_text()
prefix, body = code.split("/* ---- prototypes ---- */\n", 1)
for boundary in ("\nstatic void gs_init_globals(void)", "\n/* ---- host ---- */"):
    body = body.split(boundary, 1)[0]
body = body.rstrip()
types = "\n".join(re.findall(
    r"^typedef (?:struct \{ [^}]* \} a\d+_f32"
    r"|float gg_unaligned_\d+ GG_ALIGN1"
    r"|struct \{ float data\[\d+\]; \} gg_type_\d+);$",
    prefix,
    re.M,
))
output.write_text(f"\n{types}\n\n{body}\n\n")
