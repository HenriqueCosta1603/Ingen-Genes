"""passo.py <species id> ...   only the lines of these species in DinoGait.java (gait_table57.py measures every animal again)"""
import re, subprocess, sys
from kit67 import *
p = PIPE.parents[1] / "common/src/main/java/com/ingen/ingengenes/entity/anim/DinoGait.java"; old = p.read_text(encoding="utf-8")
subprocess.run([sys.executable, str(PIPE / "s26/gait_table57.py")], check=True, capture_output=True); new = p.read_text(encoding="utf-8")
for sp in sys.argv[1:]:
    row = re.search(rf'        put\("{sp}".*\n', new)[0]; print(row.strip())
    old = re.sub(rf'        put\("{sp}".*\n', lambda q: row, old) if f'put("{sp}"' in old else old.replace("    }\n\n    private DinoGait", row + "    }\n\n    private DinoGait")
p.write_text(old, encoding="utf-8")
