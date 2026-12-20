import pyvista as pv
p=pv.Plotter(shape=(2,3),off_screen=True,window_size=(1500,1200))
for i in range(3):
 p.subplot(0,i); p.set_background('white'); m=pv.read(f'/tmp/ankle-pack-{i}.stl');p.add_mesh(m,color='tan');p.add_text(['Low external','High internal','High rear'][i],font_size=14,color='black');p.camera_position=[(350,-450,160),(0,0,-20),(0,0,1)];p.enable_parallel_projection();p.camera.parallel_scale=175
for i in range(3):
 p.subplot(1,i);p.set_background('white');m=pv.read(f'/tmp/ankle-pack-{i}.stl');p.add_mesh(m,color='tan');p.camera_position=[(220,-330,-80),(4,0,-127),(0,0,1)];p.enable_parallel_projection();p.camera.parallel_scale=40
p.screenshot('assets/ankle-packaging.png')
