"""Per-source-primitive topology-preserving surface decimation.
No cross-object welds, no transparency changes, no collision changes.
Deterministic sampled bidirectional surface distance gate (not a Hausdorff bound).
"""
import numpy as np
import vtk
from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray, vtk_to_numpy

def poly(p,tri,c):
    mesh=vtk.vtkPolyData()
    points=vtk.vtkPoints(); points.SetData(numpy_to_vtk(np.ascontiguousarray(p),deep=True));mesh.SetPoints(points)
    cells=vtk.vtkCellArray();cells.SetData(numpy_to_vtkIdTypeArray(np.arange(0,tri.size+1,3,dtype=np.int64),deep=True),numpy_to_vtkIdTypeArray(np.ascontiguousarray(tri.flatten(),dtype=np.int64),deep=True));mesh.SetPolys(cells)
    colors=numpy_to_vtk(np.ascontiguousarray(c),deep=True);colors.SetName('RGBA');mesh.GetPointData().SetScalars(colors)
    return mesh

def samples(p,tri):
    # Sample vertices, edge midpoints and triangle centroids. Deterministic distribution
    # plus extrema; avoid claiming that finite sampling proves a continuous max error.
    ids=np.linspace(0,len(p)-1,min(192,len(p)),dtype=int)
    t=tri[np.linspace(0,len(tri)-1,min(192,len(tri)),dtype=int)]
    v=p[t]
    return np.concatenate([p[ids],p[np.argmin(p,axis=0)],p[np.argmax(p,axis=0)],v.mean(1),(v[:,0]+v[:,1])*.5,(v[:,1]+v[:,2])*.5,(v[:,2]+v[:,0])*.5])

def distance(points,mesh,limit):
    locator=vtk.vtkStaticCellLocator();locator.SetDataSet(mesh);locator.BuildLocator()
    close=[0.,0.,0.];cid=vtk.reference(0);sid=vtk.reference(0);d=vtk.reference(0.);max_d=0.
    for xyz in points:
        locator.FindClosestPoint(xyz,close,cid,sid,d)
        max_d=max(max_d,float(d))
        if max_d>limit*limit:return float(np.sqrt(max_d))
    return float(np.sqrt(max_d))

def simplify(p, ix, c, normal, alpha, cell):
    tri=ix.reshape(-1,3)
    if alpha or len(tri)<512: return p,ix,c,0.,0
    src=poly(p,tri,c)
    # Near and far have individually tested surface deviation thresholds.
    dec=vtk.vtkDecimatePro();dec.SetInputData(src);dec.SetTargetReduction(.76 if cell<.02 else .92)
    dec.PreserveTopologyOn();dec.SplittingOff();dec.BoundaryVertexDeletionOff();dec.SetFeatureAngle(30)
    dec.SetErrorIsAbsolute(1);dec.SetAbsoluteError(cell*.5);dec.AccumulateErrorOn()
    dec.Update();dst=dec.GetOutput()
    if dst.GetNumberOfPolys()==0 or dst.GetNumberOfPolys()>.95*len(tri) or dst.GetPointData().GetScalars() is None:
        return p,ix,c,0.,0
    q=vtk_to_numpy(dst.GetPoints().GetData()).copy(); t=vtk_to_numpy(dst.GetPolys().GetConnectivityArray()).reshape(-1,3).astype('u4');col=vtk_to_numpy(dst.GetPointData().GetScalars()).copy()
    if not np.isfinite(q).all() or col.shape!=(len(q),4) or t.max()>=len(q):return p,ix,c,0.,0
    # Keep original vertex/color pairs, verify using exact lookup (DecimatePro
    # normally removes vertices rather than moving them).
    keys=np.ascontiguousarray(np.column_stack((p.view('u4'),c.astype('u4')))); keys2=np.ascontiguousarray(np.column_stack((q.view('u4'),col.astype('u4'))))
    dtype=np.dtype((np.void,keys.shape[1]*4))
    if not np.isin(keys2.view(dtype).ravel(),keys.view(dtype).ravel()).all():return p,ix,c,0.,0
    # Refuse large changes, including local disappearance of sampled surface points.
    err=max(distance(samples(p,tri),dst,cell),distance(samples(q,t),src,cell))
    if err>cell:return p,ix,c,0.,0
    return q,t.flatten(),col,err,0
