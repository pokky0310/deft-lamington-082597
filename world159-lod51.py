"""Stage51 mobile foliage simplification using the reviewed Stage49 mesh reducer.
Keep the existing main coastal woodland, terrain, sea and structural house intact."""
from pathlib import Path
import sys, json, runpy
reduce_asset=runpy.run_path(str(Path(__file__).with_name('world159-lod49.py')))['reduce_asset']
if __name__=='__main__':
    assets=Path(sys.argv[1])
    report=[]
    for name,cell in [('garden_canopy142',.32),('garden_shrubs141',.18),('coastal_understory141',.22)]:
        report.append(reduce_asset(assets/(name+'.glb'),assets/(name+'_mobile51.glb'),cell))
    (assets.parent/'world159-lod51.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report))
