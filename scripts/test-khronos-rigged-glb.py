#!/usr/bin/env python3
"""Regression: multi-bone skin and animated GLB must pass Khronos; corrupt GLB must fail."""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
AUTHOR = '''import bpy
from mathutils import Vector
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
mesh=bpy.data.meshes.new("QA_mesh")
vertices=[(x,0,z) for z in (0,.25,.5,.75,1,1.25,1.5) for x in (-.1,.1)]
faces=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(6)]
mesh.from_pydata(vertices,[],faces);mesh.update()
obj=bpy.data.objects.new("QA_skin",mesh);bpy.context.collection.objects.link(obj)
arm=bpy.data.armatures.new("QA_arm_data");rig=bpy.data.objects.new("QA_rig",arm)
bpy.context.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig
bpy.ops.object.mode_set(mode="EDIT")
for i in range(3):
 bone=arm.edit_bones.new("segment_"+str(i));bone.head=(0,0,i*.5);bone.tail=(0,0,(i+1)*.5)
 if i:bone.parent=arm.edit_bones["segment_"+str(i-1)];bone.use_connect=True
bpy.ops.object.mode_set(mode="OBJECT")
for i in range(3):obj.vertex_groups.new(name="segment_"+str(i))
for i,v in enumerate(vertices):
 z=v[2];weights=[max(0,1-abs(z-(j*.5+.25))/.6) for j in range(3)];total=sum(weights)
 for j,w in enumerate(weights):
  if w:obj.vertex_groups[j].add([i],w/total,"REPLACE")
mod=obj.modifiers.new("QA_armature","ARMATURE");mod.object=rig
for frame,angle in ((1,0),(12,.5),(24,-.5),(36,0)):
 for i,b in enumerate(rig.pose.bones):
  b.rotation_mode="XYZ";b.rotation_euler[1]=angle*(i+1)/3
  b.keyframe_insert(data_path="rotation_euler",frame=frame)
scene=bpy.context.scene
def sampled(frame):
 scene.frame_set(frame);bpy.context.view_layer.update()
 evaluated=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());m=evaluated.to_mesh()
 points=[Vector(v.co) for v in m.vertices];evaluated.to_mesh_clear();return points
before=sampled(1);after=sampled(12)
delta=max((a-b).length for a,b in zip(before,after))
assert delta>.02,delta
bpy.ops.export_scene.gltf(filepath=TARGET,export_format="GLB",export_animations=True)
print("QA_SKIN_DEFORMATION="+str(delta))
'''


def run():
    blender = shutil.which('blender')
    node = shutil.which('node')
    if not blender or not node:
        raise RuntimeError('Blender and Node.js are required')
    with tempfile.TemporaryDirectory(prefix='khronos-rigged-') as folder:
        folder = Path(folder)
        good = folder / 'animated.glb'
        bad = folder / 'broken.glb'
        author = folder / 'author.py'
        author.write_text('TARGET=' + repr(str(good)) + '\n' + AUTHOR, encoding='utf-8')
        exported = subprocess.run([blender, '-b', '--factory-startup', '--python-exit-code', '1', '--python', str(author)], capture_output=True, text=True, timeout=90)
        if exported.returncode or 'QA_SKIN_DEFORMATION=' not in exported.stdout:
            raise RuntimeError('Rig export or deformation failed: ' + exported.stdout[-1000:] + exported.stderr[-1000:])
        valid = subprocess.run([node, str(ROOT / 'validate-glb-khronos.cjs'), str(good)], capture_output=True, text=True, timeout=45)
        if valid.returncode:
            raise RuntimeError('Rigged GLB failed Khronos: ' + valid.stdout + valid.stderr)
        report = json.loads(valid.stdout)
        if report['errors']:
            raise RuntimeError('Rigged GLB has Khronos errors')
        # Negative control: truncated GLB must fail conformance.
        bad.write_bytes(good.read_bytes()[:20])
        invalid = subprocess.run([node, str(ROOT / 'validate-glb-khronos.cjs'), str(bad)], capture_output=True, text=True, timeout=45)
        if invalid.returncode == 0:
            raise RuntimeError('Khronos accepted a truncated GLB')
        print(json.dumps({'result': 'PASS', 'bones': 3, 'keyframe_times': [1, 12, 24, 36], 'skin_deformation': True, 'khronos_errors': report['errors'], 'khronos_warnings': report['warnings'], 'warning_messages': [m for m in report['messages'] if m.get('severity') == 1], 'rejects_corrupt_glb': True}))


if __name__ == '__main__':
    try:
        run()
    except (RuntimeError, subprocess.TimeoutExpired, OSError) as error:
        print('FAIL: ' + str(error), file=sys.stderr)
        sys.exit(1)
