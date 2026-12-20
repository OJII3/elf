import pyvista as pv
p=pv.Plotter(off_screen=True,window_size=(1000,800));p.set_background('white');p.add_mesh(pv.read('/tmp/ankle-bent.stl'),color='tan');p.camera_position=[(250,-350,50),(-1,-35,-100),(0,0,1)];p.enable_parallel_projection();p.camera.parallel_scale=85;p.screenshot('assets/ankle-packaging-bent.png')
