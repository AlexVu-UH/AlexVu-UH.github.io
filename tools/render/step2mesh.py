"""KiCad STEP part -> triangles grouped by color. Writes parts/NAME.npz"""
import sys, os, numpy as np, json
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ColorType
from OCP.collections import Sequence_TDF_Label as TDF_LabelSequence
from OCP.Quantity import Quantity_Color
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE, TopAbs_SOLID, TopAbs_REVERSED
from OCP.TopoDS import TopoDS
from OCP.BRep import BRep_Tool
from OCP.TopLoc import TopLoc_Location
F={'C0805':'Capacitor_SMD.3dshapes/C_0805_2012Metric','C1206':'Capacitor_SMD.3dshapes/C_1206_3216Metric','C1210':'Capacitor_SMD.3dshapes/C_1210_3225Metric','R0805':'Resistor_SMD.3dshapes/R_0805_2012Metric','DSMA':'Diode_SMD.3dshapes/D_SMA','L':'Inductor_SMD.3dshapes/L_Bourns_SRR1260','SOIC':'Package_SO.3dshapes/SOIC-8_3.9x4.9mm_P1.27mm','TERM':'TerminalBlock_Phoenix.3dshapes/TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal'}
os.makedirs('parts',exist_ok=True)
for n,f in F.items():
    doc=TDocStd_Document(TCollection_ExtendedString('x')); r=STEPCAFControl_Reader(); r.SetColorMode(True); r.ReadFile('k3d/'+f+'.step'); r.Transfer(doc)
    st=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()); ct=XCAFDoc_DocumentTool.ColorTool_s(doc.Main()); ls=TDF_LabelSequence(); st.GetFreeShapes(ls)
    groups={}
    def color(s,default):
        c=Quantity_Color()
        for t in (XCAFDoc_ColorType.XCAFDoc_ColorSurf,XCAFDoc_ColorType.XCAFDoc_ColorGen):
            if ct.GetColor(s,t,c): return (round(c.Red(),3),round(c.Green(),3),round(c.Blue(),3))
        return default
    for i in range(1,ls.Length()+1):
        sh=st.GetShape_s(ls.Value(i)); BRepMesh_IncrementalMesh(sh,0.012,False,0.18,True)
        e=TopExp_Explorer(sh,TopAbs_SOLID); k=0
        while e.More():
            so=e.Current(); c0=color(so,(.5,.5,.5)); fe=TopExp_Explorer(so,TopAbs_FACE)
            while fe.More():
                fa=TopoDS.Face_s(fe.Current()) if hasattr(TopoDS,'Face_s') else TopoDS.Face(fe.Current()); c=color(fa,c0); L=TopLoc_Location(); T=BRep_Tool.Triangulation_s(fa,L)
                if T is not None:
                    tr=L.Transformation(); V=np.array([[(q:=T.Node(j).Transformed(tr)).X(),q.Y(),q.Z()] for j in range(1,T.NbNodes()+1)]); I=np.array([T.Triangle(j).Get() for j in range(1,T.NbTriangles()+1)])-1
                    if fa.Orientation()==TopAbs_REVERSED: I=I[:,::-1]
                    g=groups.setdefault((c,k),[[],[],0]); g[0].append(V); g[1].append(I+g[2]); g[2]+=len(V)
                fe.Next()
            k+=1; e.Next()
    out={}; meta=[]
    for j,((c,k),(V,I,_)) in enumerate(groups.items()):
        V=np.vstack(V); I=np.vstack(I); out[f'v{j}']=V; out[f'i{j}']=I; meta.append(dict(color=c,solid=k,min=V.min(0).round(2).tolist(),max=V.max(0).round(2).tolist(),tris=len(I)))
    np.savez('parts/'+n+'.npz',**out); json.dump(meta,open('parts/'+n+'.json','w'))
    print(n); [print('  ',m) for m in meta]
