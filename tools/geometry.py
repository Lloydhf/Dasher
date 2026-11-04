"""Small Roblox XML geometry primitives shared by the lobby and forward course."""
from __future__ import annotations

import itertools
import math
import xml.etree.ElementTree as ET


_ids = itertools.count(1)

COLORS = {
    'ink': (22, 32, 49), 'navy': (32, 49, 68), 'white': (233, 240, 244),
    'cyan': (69, 229, 239), 'gold': (255, 201, 91), 'red': (255, 91, 108),
    'muted': (126, 159, 178), 'pink': (232, 107, 242),
}
MATERIALS = {'smooth': 272, 'neon': 288, 'metal': 1088, 'concrete': 816,
             'glass': 1568, 'plastic': 256}


def item(cls, name, parent=None):
    node = ET.Element('Item', {'class': cls, 'referent': f'RBX_DASHER_WORLD_{next(_ids):06d}'})
    props = ET.SubElement(node, 'Properties')
    scalar(node, 'string', 'Name', name)
    if parent is not None:
        parent.append(node)
    return node


def scalar(node, typ, name, value):
    props = node.find('Properties')
    child = ET.SubElement(props, typ, {'name': name})
    child.text = str(value).lower() if isinstance(value, bool) else str(value)
    return child


def vector(node, name, xyz):
    elem = ET.SubElement(node.find('Properties'), 'Vector3', {'name': name})
    for key, val in zip(('X', 'Y', 'Z'), xyz):
        ET.SubElement(elem, key).text = f'{val:.6g}'


def color(node, name, rgb):
    elem = ET.SubElement(node.find('Properties'), 'Color3', {'name': name})
    for key, val in zip(('R', 'G', 'B'), rgb):
        ET.SubElement(elem, key).text = f'{val / 255:.8g}'


def frame(node, pos, yaw=0, roll=0):
    elem = ET.SubElement(node.find('Properties'), 'CoordinateFrame', {'name': 'CFrame'})
    # R_y(yaw) R_z(roll); the route itself stays axis aligned for clean collision.
    a, b = math.radians(yaw), math.radians(roll)
    ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
    vals = (*pos, ca*cb, -ca*sb, sa, sb, cb, 0, -sa*cb, sa*sb, ca)
    for key, val in zip(('X','Y','Z','R00','R01','R02','R10','R11','R12','R20','R21','R22'), vals):
        ET.SubElement(elem, key).text = f'{val:.9g}'


def part(parent, name, pos, size, rgb, *, collide=False, material='smooth',
         transparency=0, yaw=0, roll=0, shape=1, reflectance=0, cls='Part', touch=False):
    node = item(cls, name, parent)
    frame(node, pos, yaw, roll)
    vector(node, 'size', size)
    r, g, b = rgb
    scalar(node, 'Color3uint8', 'Color3uint8', (255 << 24) | (r << 16) | (g << 8) | b)
    scalar(node, 'bool', 'Anchored', True)
    scalar(node, 'bool', 'CanCollide', collide)
    scalar(node, 'bool', 'CanTouch', touch)
    scalar(node, 'bool', 'CanQuery', collide)
    scalar(node, 'bool', 'CastShadow', material != 'neon' and transparency < .8)
    scalar(node, 'float', 'Transparency', transparency)
    scalar(node, 'float', 'Reflectance', reflectance)
    scalar(node, 'token', 'Material', MATERIALS[material])
    scalar(node, 'token', 'TopSurface', 0)
    scalar(node, 'token', 'BottomSurface', 0)
    if cls == 'Part':
        scalar(node, 'token', 'shape', shape)
    return node


def sign(parent, name, text, pos, size, *, bg=None, fg=None, face=2, yaw=0, text_size=42, title=False):
    p = part(parent, name, pos, size, bg or COLORS['ink'], yaw=yaw)
    gui = item('SurfaceGui', name+'Display', p)
    scalar(gui, 'token', 'Face', face)
    scalar(gui, 'bool', 'AlwaysOnTop', False)
    scalar(gui, 'float', 'LightInfluence', 0)
    scalar(gui, 'float', 'MaxDistance', 210)
    canvas = ET.SubElement(gui.find('Properties'), 'Vector2', {'name': 'CanvasSize'})
    ET.SubElement(canvas, 'X').text = '1000'
    ET.SubElement(canvas, 'Y').text = str(max(100, int(1000*size[1]/max(size[0],1))))
    label = item('TextLabel', name+'Text', gui)
    scalar(label, 'string', 'Text', text)
    scalar(label, 'float', 'BackgroundTransparency', 1)
    color(label, 'TextColor3', fg or COLORS['white'])
    scalar(label, 'float', 'TextSize', text_size)
    scalar(label, 'bool', 'TextScaled', True)
    scalar(label, 'bool', 'TextWrapped', True)
    scalar(label, 'token', 'Font', 26 if title else 35)  # FredokaOne / Nunito
    scalar(label, 'token', 'TextXAlignment', 2)
    scalar(label, 'token', 'TextYAlignment', 1)
    udim = ET.SubElement(label.find('Properties'), 'UDim2', {'name': 'Size'})
    for key,val in [('XS',.91),('XO',0),('YS',.78),('YO',0)]:
        ET.SubElement(udim,key).text=str(val)
    udim = ET.SubElement(label.find('Properties'), 'UDim2', {'name': 'Position'})
    for key,val in [('XS',.045),('XO',0),('YS',.11),('YO',0)]:
        ET.SubElement(udim,key).text=str(val)
    return p


def light(parent, name, rgb, brightness=1.5, radius=22):
    p = item('PointLight', name, parent)
    color(p, 'Color', rgb)
    scalar(p, 'float', 'Brightness', brightness)
    scalar(p, 'float', 'Range', radius)
    scalar(p, 'bool', 'Shadows', False)


def beam(parent, name, a, b, width, rgb, material='metal'):
    # General CFrame basis; cylinder axis is local X, so rods use block geometry.
    delta = [b[i]-a[i] for i in range(3)]
    length = math.sqrt(sum(d*d for d in delta))
    zaxis = [d/length for d in delta]
    up = [0,1,0] if abs(zaxis[1]) < .95 else [1,0,0]
    xaxis = [up[1]*zaxis[2]-up[2]*zaxis[1], up[2]*zaxis[0]-up[0]*zaxis[2], up[0]*zaxis[1]-up[1]*zaxis[0]]
    norm = math.sqrt(sum(d*d for d in xaxis))
    xaxis = [d/norm for d in xaxis]
    yaxis = [zaxis[1]*xaxis[2]-zaxis[2]*xaxis[1], zaxis[2]*xaxis[0]-zaxis[0]*xaxis[2], zaxis[0]*xaxis[1]-zaxis[1]*xaxis[0]]
    node=part(parent,name,tuple((a[i]+b[i])/2 for i in range(3)),(width,width,length),rgb,material=material)
    cf=node.find("Properties/CoordinateFrame[@name='CFrame']")
    for row in range(3):
        for col,axis in enumerate((xaxis,yaxis,zaxis)):
            cf.find(f'R{row}{col}').text=f'{axis[row]:.9g}'
    return node


def value(parent,cls,name,val):
    node=item(cls,name,parent)
    if cls=='Vector3Value':vector(node,'Value',val)
    else:scalar(node,'string' if cls=='StringValue' else ('int' if cls=='IntValue' else 'double'),'Value',val)
    return node


def rotate(x,z,quarter):
    for _ in range(quarter%4):x,z=-z,x
    return x,z


def local_point(p,x,z):
    a=math.radians(p.get('yaw',0));c,s=math.cos(a),math.sin(a)
    dx,dz=x-p['x'],z-p['z']
    return c*dx-s*dz,s*dx+c*dz


def corners(p):
    a=math.radians(p.get('yaw',0));c,s=math.cos(a),math.sin(a)
    return [(p['x']+c*x+s*z,p['z']-s*x+c*z) for x,z in [(-p['width']/2,-p['depth']/2),(p['width']/2,-p['depth']/2),(p['width']/2,p['depth']/2),(-p['width']/2,p['depth']/2)]]


def point_segment_distance(p,a,b):
    dx,dz=b[0]-a[0],b[1]-a[1]
    t=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dz)/(dx*dx+dz*dz)))
    return math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dz)


def inside(p,x,z,padding=0):
    lx,lz=local_point(p,x,z)
    return abs(lx)<p['width']/2+padding and abs(lz)<p['depth']/2+padding


def rectangle_gap(a,b):
    ac,bc=corners(a),corners(b)
    separated=False
    for p in (a,b):
        yaw=math.radians(p.get('yaw',0))
        for axis in ((math.cos(yaw),-math.sin(yaw)),(math.sin(yaw),math.cos(yaw))):
            av=[x*axis[0]+z*axis[1] for x,z in ac];bv=[x*axis[0]+z*axis[1] for x,z in bc]
            if max(av)<min(bv) or max(bv)<min(av):separated=True
    if not separated:return 0
    return min(point_segment_distance(v,edge[i],edge[(i+1)%4]) for points,edge in ((ac,bc),(bc,ac)) for v in points for i in range(4))


def motion_positions(p):
    if p.get('motion')!='Shuttle':return [p]
    tx,ty,tz=p['travel']
    return [dict(p,x=p['x']+tx*f,z=p['z']+tz*f,top=p['top']+ty*f) for f in (0,.25,.5,.75,1)]


def circle_ring(parent,name,center,radius,width,color,*,segments=24,material='smooth',start=0,end=math.tau):
    x,y,z=center
    for n in range(segments):
        a=start+(end-start)*n/segments;b=start+(end-start)*(n+1)/segments
        beam(parent,name,(x+math.cos(a)*radius,y,z+math.sin(a)*radius),(x+math.cos(b)*radius,y,z+math.sin(b)*radius),width,color,material)


