"""Render meshes exported from two-axis-ankle-packaging.scad in /tmp."""
import pyvista as pv
p=pv.Plotter(shape=(2,5),off_screen=True,window_size=(2000,1100))
shell=pv.read('/tmp/two-axis-shell.stl')
for i in range(5):
 for row in range(2):
  p.subplot(row,i);p.set_background('white');p.add_mesh(shell,color='tan',opacity=.22)
  p.add_mesh(pv.read(f'/tmp/two-axis-servo-{i}.stl'),color='royalblue')
  p.add_mesh(pv.read(f'/tmp/two-axis-gimbal-{i}.stl'),color='orange')
  if row==0:
   p.add_text(['Direct low','Direct raised','Inside shin','Outside upper shin','Knee Pitch + one Roll'][i],font_size=11,color='black');p.camera_position=[(350,-450,150),(4,0,-20),(0,0,1)];span=175
  else:
   p.camera_position=[(250,-360,-50),(4,0,-105),(0,0,1)];span=65
  p.enable_parallel_projection();p.camera.parallel_scale=span
p.screenshot('assets/two-axis-ankle-packaging.png')
p=pv.Plotter(off_screen=True,window_size=(900,800));p.set_background('white');p.add_mesh(shell,color='tan',opacity=.2);p.add_mesh(pv.read('/tmp/two-axis-foot-bent.stl'),color='steelblue');p.camera_position=[(200,-350,-50),(4,0,-125),(0,0,1)];p.enable_parallel_projection();p.camera.parallel_scale=45;p.screenshot('assets/two-axis-ankle-pose.png')
