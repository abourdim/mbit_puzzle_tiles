import pcbnew,json,subprocess,io,cairosvg,base64,math,sys
from PIL import Image,ImageChops
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union
K=22; OUT={}
import os; HERE=os.path.dirname(os.path.abspath(__file__)); root=HERE+'/../'
H={'board_1_base':13.6,'board_2_lights':16,'board_3_servo':24,'board_4_servo90':38,'board_5_oled':36.8,'board_6_joystick':24.2,'board_7_buttons':41.5,'board_8_robot_tht':62}
Image.MAX_IMAGE_PIXELS=None
for n,h in H.items():
    f=f'{root}{n}/{n}.kicad_pcb'; b=pcbnew.LoadBoard(f); ps=pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(ps)
    T=lambda p:(pcbnew.ToMM(p.x)-40,pcbnew.ToMM(p.y)-40)
    o=ps.Outline(0); ring=[T(o.CPoint(i)) for i in range(o.PointCount())]
    holes=[[T(ps.Hole(0,k).CPoint(i)) for i in range(ps.Hole(0,k).PointCount())] for k in range(ps.HoleCount(0))]
    P=Polygon(ring,holes).buffer(0)
    dr=[]
    for p in b.GetPads():
        d=p.GetDrillSize(); w,hh=pcbnew.ToMM(d.x),pcbnew.ToMM(d.y)
        if not w: continue
        x,y=T(p.GetPosition()); a=math.radians(p.GetOrientationDegrees()); L=(w-hh)/2
        dr.append((LineString([(x-L*math.cos(a),y+L*math.sin(a)),(x+L*math.cos(a),y-L*math.sin(a))]) if L>0 else Point(x,y)).buffer(hh/2,quad_segs=6))
    P=P.difference(unary_union(dr)).simplify(0.01)
    if P.geom_type!='Polygon': P=max(P.geoms,key=lambda g:g.area)
    x0,y0,x1,y1=[round(v,3) for v in P.bounds]
    def layer(l):
        subprocess.run(['kicad-cli','pcb','export','svg',f,'-o','/tmp/l.svg','-l',l,'--black-and-white','--page-size-mode','0','--exclude-drawing-sheet'],check=True,stdout=subprocess.DEVNULL)
        im=Image.open(io.BytesIO(cairosvg.svg2png(url='/tmp/l.svg',output_width=297*K,background_color='white'))).convert('L')
        return ImageChops.invert(im).crop((round((40+x0)*K),round((40+y0)*K),round((40+x1)*K),round((40+y1)*K)))
    tex={}
    for s in 'FB':
        cu,mask,silk=layer(s+'.Cu'),layer(s+'.Mask'),layer(s+'.SilkS')
        im=Image.new('RGB',cu.size,(20,112,74)); im.paste((38,140,96),mask=cu)
        im.paste((222,184,92),mask=ImageChops.multiply(mask,cu)); im.paste((250,250,245),mask=ImageChops.subtract(silk,mask))
        q=im.quantize(24); bio=io.BytesIO(); q.save(bio,'PNG',optimize=True); b2=io.BytesIO(); im.save(b2,'WEBP',quality=60,method=6)
        v,mt=min(((bio.getvalue(),'png'),(b2.getvalue(),'webp')),key=lambda t:len(t[0]))
        tex[s]=f'data:image/{mt};base64,'+base64.b64encode(v).decode(); print(n,s,im.size,len(v))
    r=lambda c:[[round(x,2),round(y,2)] for x,y in list(c)[:-1]]
    OUT[n]={'h':h,'b':[x0,y0,x1,y1],'o':r(P.exterior.coords),'i':[r(i.coords) for i in P.interiors],'F':tex['F'],'B':tex['B']}
json.dump(OUT,open(HERE+'/src/boards.json','w'),separators=(',',':'))
