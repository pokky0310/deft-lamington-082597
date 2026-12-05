"""Stage52: conservative mobile understory geometry reduction, using Stage49 reducer."""
from pathlib import Path
import sys, json, runpy
reduce_asset=runpy.run_path(str(Path(__file__).with_name('world159-lod49.py')))['reduce_asset']
if __name__=='__main__':
    assets=Path(sys.argv[1])
    report=[]
    for name,cell in [('forest_ferns140',.04),('forest_floor138',.20)]:
        report.append(reduce_asset(assets/(name+'.glb'),assets/(name+'_mobile52.glb'),cell))
    (assets.parent/'world159-lod52.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report))
