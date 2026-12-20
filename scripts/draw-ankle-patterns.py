"""Draw the same circle-intersection construction as the concept CAD."""
import math
from PIL import Image, ImageDraw
im=Image.new('RGB',(1050,650),'white'); d=ImageDraw.Draw(im)
for i,r in enumerate((12,11,15)):
 for j,q in enumerate((0,20,40)):
  a=(-12,0); b=(128*math.sin(math.radians(q)),-128*math.cos(math.radians(q)))
  v=(a[0]-b[0],a[1]-b[1]); dist=math.hypot(*v); u=tuple(t/dist for t in v)
  link=math.hypot(128,r-12); x=(r*r-link*link+dist*dist)/(2*dist); h=math.sqrt(r*r-x*x)
  c=(b[0]+u[0]*x-u[1]*h,b[1]+u[1]*x+u[0]*h)
  assert abs(math.dist(a,c)-link)<1e-8
  angle=math.atan2(c[1]-b[1],-(c[0]-b[0]))
  def p(t): return (i*350+110+t[0]*1.15,j*210+35-t[1]*1.15)
  d.text((i*350+10,j*210+8),f'{("A parallel","B short rocker","C long rocker")[i]} knee {q} / foot {math.degrees(angle):.2f}',fill='black')
  d.line([p((0,0)),p(b)],fill='gray',width=8)
  d.line([p((0,0)),p(a),p(c),p(b)],fill='orange',width=4)
  # Side envelope: same original 41 mm fore/aft span, sole 24 below pivot.
  def foot(y,z): return (b[0]+y*math.cos(angle)+z*math.sin(angle),b[1]-y*math.sin(angle)+z*math.cos(angle))
  d.line([p(foot(-27,-24)),p(foot(15,-24))],fill='steelblue',width=6)
  for t in ((0,0),a,b,c):
   px,py=p(t); d.ellipse((px-3,py-3,px+3,py+3),fill='red')
im.save('assets/ankle-linkage-patterns.png')
