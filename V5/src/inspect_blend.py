"""Read-only checks on the saved .blend and the matching geometry archive."""
import bpy as B
import json
import numpy as np
from math import radians
from mathutils import Vector, Quaternion
from pathlib import Path

src=Path(__file__).resolve().parent
archive=json.loads((src/'assets.json').read_text(encoding='utf8'))
s=B.context.scene
print('Engine:',s.render.engine,s.view_settings.view_transform,s.view_settings.look)
assert s.render.engine=='CYCLES' and s.view_settings.view_transform=='AgX'
assert (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(2048,1152,100)
assert s.render.image_settings.color_depth=='16'
assert all(i.packed_file for i in B.data.images if i.source=='FILE')
print('Packed images:',[i.name for i in B.data.images if i.packed_file])
drop=next(o for o in s.objects if o.name.startswith('水滴'))
assert len(drop.children)==0 and abs(drop.dimensions.x/drop.dimensions.y-2.8)<.001
assert len([o for o in s.objects if o.name.startswith('伴航')])==8
assert len([o for o in s.objects if o.name.startswith('引航艇')])==3
vertices=np.empty(len(drop.data.vertices)*3,dtype=np.float32)
drop.data.vertices.foreach_get('co',vertices)
vertices=vertices.reshape((-1,3))
for number,(eye,aim,mm,r,loc,rot) in enumerate(archive['cams'],1):
    s.frame_set(number)
    c=s.camera
    assert (c.location-Vector(eye)).length<.001 and abs(c.data.lens-mm)<.001
    view=(Vector(aim)-c.location).to_track_quat('-Z','Y')@Quaternion((0,0,1),radians(r))
    assert abs(c.matrix_world.to_quaternion().dot(view))>.99999
    # Three.js stores XYZW; mathutils expects WXYZ.
    assert (drop.location-Vector(loc)).length<.001
    assert abs(drop.rotation_quaternion.dot(Quaternion((rot[3],*rot[:3]))))>.99999
    # Sample projected meridians to estimate the silhouette's area, not its bounding box.
    pose=np.linalg.inv(np.array(c.matrix_world))@np.array(drop.matrix_world)
    local=vertices@pose[:3,:3].T+pose[:3,3]
    assert np.all(local[:,2]<0)
    pts=.5-local[:,:2]/local[:,2:]*[mm/36,mm/20.25]
    lo=pts.min(axis=0);hi=pts.max(axis=0)
    assert (lo>0).all() and (hi<1).all()
    bins=((pts[:,0]-lo[0])/(hi[0]-lo[0])*399).astype(int)
    top=np.zeros(400);bottom=np.ones(400)
    np.maximum.at(top,bins,pts[:,1]);np.minimum.at(bottom,bins,pts[:,1])
    area=np.maximum(0,top-bottom).mean()*(hi[0]-lo[0])
    assert .15<=area<=.25
    print(c.name,mm,'mm | width, height (%):',np.round(100*(hi-lo),1),'silhouette ~ %.1f%%'%(100*area))
