import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from build4 import build; from cut4 import ITEMS
tl=build(ITEMS,"x")
print("total %.1f"%tl.total, "segs",len(tl.segs))
for c,g in tl.music: print(c,"%.1f"%g)
print("hit %.1f"%tl.hit_at)
