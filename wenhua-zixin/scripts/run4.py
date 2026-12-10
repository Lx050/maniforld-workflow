import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from build4 import build, finish; from cut4 import ITEMS
tl=build(ITEMS,"文化自信_v4"); finish(tl,"文化自信_v4")
