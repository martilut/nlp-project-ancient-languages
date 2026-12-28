"""Generate the board-ready subset from the private replay outputs."""
from pathlib import Path
import sys,json
def export(inp,out):
 from design import save
 d=json.loads((inp/'aggregate.json').read_text())
 for panel in [d['scores'],d['scores']['without_overlap']]:
  for s in panel['systems'].values():
   s.pop('chapter_counts')
  for c in panel['contrasts'].values():
   for obj,key in [(c,'cue_leave_one'),(c['chrF'],'leave_one')]:
    a=[t for t in obj.pop(key) if t is not None]
    obj[key+'_range']=[min(a),max(a)] if a else None
 save(out/'aggregate.json',d)
 save(out/'extra.json',json.loads((inp/'extra.json').read_text()))
if __name__=='__main__':export(*map(Path,sys.argv[1:]))
