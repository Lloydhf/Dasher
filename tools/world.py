"""Crystal Run: one authored forward race, serialized to the Dasher map contract."""
import itertools,math
from copy import deepcopy
import geometry
from geometry import *
from maps import courses
from themes import palette
from physics import assert_jump,jump_limits,height_at,WALK_SPEED,DASH_SPEED,DASH_DURATION,GRAVITY

COURSE_METADATA={}

def put(node,typ,name,val):
    old=node.find("Properties/*[@name='%s']"%name)
    if old is not None:old.text=str(val).lower() if isinstance(val,bool) else str(val)
    else:scalar(node,typ,name,val)

def end_pose(p):
    travel=p.get('travel',(0,0,0)) if p.get('motion')=='Shuttle' else (0,0,0)
    return dict(p,x=p['x']+travel[0],top=p['top']+travel[1],z=p['z']+travel[2])

def approach(a,b,inset=.6):
    a=end_pose(a)
    def closest(ac,ah,bc,bh):
        al,ar=ac-ah+inset,ac+ah-inset;bl,br=bc-bh+inset,bc+bh-inset
        if ar<bl:return ar,bl
        if br<al:return al,br
        middle=(max(al,bl)+min(ar,br))/2
        return middle,middle
    ax,bx=closest(a['x'],a['width']/2,b['x'],b['width']/2)
    az,bz=closest(a['z'],a['depth']/2,b['z'],b['depth']/2)
    return (ax,a['top'],az),(bx,b['top'],bz)

def transition(a,b):
    takeoff,landing=approach(a,b)
    distance=math.hypot(landing[0]-takeoff[0],landing[2]-takeoff[2])
    rise=landing[1]-takeoff[1];mode=b.get('mode','jump')
    limits=assert_jump(rise,distance,mode,(a['name'],b['name']))
    return dict(from_name=a['name'],to_name=b['name'],mode=mode,rise=rise,distance=distance,
                takeoff=takeoff,landing=landing,from_moving_dock=a.get('motion')=='Shuttle',**limits)

def slab(course,p,t):
    model=item('Model',p['name'],course)
    x,y,z,w,d=p['x'],p['top'],p['z'],p['width'],p['depth']
    base=t['surface']
    if p.get('branch')=='side':base=t['side']
    if p.get('motion')=='Blink':base=t['pulse']
    if p.get('motion')=='Shuttle':base=t['moving']
    if p['kind']=='landing':base=t['landing']
    walk=part(model,'Walkable',(x,y-.75,z),(w,1.5,d),base,collide=True,material='concrete')
    # The finish can consume a completed run, never supply a missing milestone.
    if p['kind']!='finish':
        value(walk,'IntValue','CompletedStage',p['completed_stage'])
    part(model,'StoneCore',(x,y-2.1,z),(w*.82,1.5,d*.85),t['base'],material='concrete')
    for side in (-1,1):
        part(model,'SideTrim',(x+side*(w/2-.2),y+.025,z),(.16,.05,d-.7),t['accent'])
    if p['kind'] in ('launch','landing','finish'):
        for side in (-1,1):
            part(model,'LandingInset',(x+side*(w/2-1.2),y+.035,z),(1,.07,d-2),t['accent'])
    if p.get('skill'):
        # Ground arrows point along the race, without a hovering instruction wall.
        for side in (-1,1):
            beam(model,'SkillChevron',(x+side*1.8,y+.08,z+1.4),(x,y+.08,z-.4),.22,t['accent'])
    motion=p.get('motion')
    if motion:
        value(model,'StringValue','Motion',motion)
        value(model,'NumberValue','Period',p['period']);value(model,'NumberValue','Phase',p.get('phase',0))
        if motion=='Shuttle':
            value(model,'Vector3Value','Travel',p['travel']);value(model,'NumberValue','Dwell',p['dwell'])
        else:
            value(model,'NumberValue','OnDuration',p['on_duration']);value(model,'NumberValue','WarningDuration',p['warning_duration'])
            part(model,'StateIndicator',(x,y+.06,z),(w-2,.12,.5),t['accent'],material='neon')
    return model

def crystal(parent,name,pos,rgb,scale=1,yaw=0):
    x,y,z=pos
    part(parent,name+'Rock',(x,y-.7,z),(5*scale,2*scale,5*scale),(54,69,80),material='concrete')
    for i,(dx,dz,h,lean) in enumerate(((-1.2,.3,7,-12),(1,.5,5,14),(0,-.7,10,0))):
        node=part(parent,name+'Shard'+str(i),(x+dx*scale,y+h*scale/2,z+dz*scale),
                  (1.8*scale,h*scale,2.1*scale),rgb,material='glass',yaw=yaw+i*37,roll=lean,cls='WedgePart')
        if i==2:light(node,'CrystalGlow',rgb,.7,19*scale)

def arch(parent,name,z,width,bottom,height,t):
    for side in (-1,1):
        part(parent,name+'Pillar',(side*width/2,bottom+height*.45,z),(5,height*.9,7),t['base'],material='concrete',roll=side*7)
        part(parent,name+'Shoulder',(side*width*.27,bottom+height*.84,z),(width*.55,6,7),t['base'],material='concrete',roll=side*-17)
    part(parent,name+'Keystone',(0,bottom+height,z),(8,7,8),t['surface'],material='concrete')

def build_course(data):
    data=deepcopy(data);t=palette(data['theme']);root=item('Model',data['id'])
    course=item('Folder','Course',root);props=item('Folder','Scenery',root)
    gates=item('Folder','Gates',root);hazards=item('Folder','Hazards',root)
    route=data['route'];surfaces=route+data['alternates'];by_name={p['name']:p for p in surfaces}
    for index,p in enumerate(surfaces):p['index']=index;slab(course,p,t)
    gate_records=[]
    for sec in data['sections']:
        p=by_name[sec['landing']]
        gate=part(gates,'Gate%02d'%sec['section'],(p['x'],p['top']+3.5,p['z']),
                  (p['width'],7,p['depth']),t['accent'],transparency=1)
        value(gate,'IntValue','Stage',sec['section'])
        value(gate,'StringValue','SectionName',sec['title'])
        gate_records.append(dict(section=sec['section'],position=(p['x'],p['top']+3.5,p['z']),landing=p['name']))
    start=route[0]
    value(root,'StringValue','MapKind','Forward')
    route_length=abs(route[-1]['z']-start['z'])
    value(root,'NumberValue','RouteLength',route_length)
    part(root,'Start',(0,start['top']+3.5,start['z']+2),(4,1,4),t['accent'],transparency=1)
    for i,(x,z) in enumerate(((x,z) for z in (-4,4) for x in (-10,-5,0,5,10)),1):
        part(root,'Start%02d'%i,(x,start['top']+3.5,start['z']+2+z),(1,1,1),t['accent'],transparency=1)
    # The stripe starts at the entrance plane. Only the original deck supports players.
    final=route[-1]
    fx,fy,width=final['x'],final['top'],final['width']
    fz=final['z']+final['depth']/2
    finish_size=(width,7,.05)
    paint_size=(width,.04,4)
    part(root,'Finish',(fx,fy+3.5,fz),finish_size,t['accent'],transparency=1)
    part(root,'FinishPad',(fx,fy+.08,fz-2),paint_size,t['accent'])
    columns=max(1,round(width/2))
    tile_width=width/columns
    for col in range(columns):
        x=fx-width/2+(col+.5)*tile_width
        for row in range(2):
            color=t['surface'] if (col+row)%2 else t['base']
            part(props,'FinishCheck',(x,fy+.11,fz-1-row*2),(tile_width-.04,.02,1.96),color)
    for side in (-1,1):
        part(props,'FinishPillar',(fx+side*(width/2-.4),fy+5,fz-.4),(.8,10,.8),t['surface'])
    part(props,'FinishHeader',(fx,fy+10,fz-.4),(width,.8,.8),t['accent'])
    sign(props,'FinishSign','FINISH',(fx,fy+10,fz+.11),(15,2.2,.2),bg=t['base'],fg=t['surface'],title=True)
    # One broad launch portal introduces the destination before the route forks.
    arch(props,'MossGate',-315,44,22,26,t)
    sign(props,'RaceTitle','CRYSTAL RUN',(0,53,-315),(24,3,.3),bg=t['base'],fg=t['accent'],title=True)
    # Uneven natural silhouettes sit outside all walkable routes; they cannot be used as skips.
    for i,z in enumerate(range(-335,math.floor(final['z']-final['depth']/2),-44)):
        for side in (-1,1):
            x=side*(51+(i%3)*6);h=23+(i*11+side)%27
            part(props,'OuterRock',(x,10+h/2,z),(18+(i%2)*8,h,32),t['rock'],material='concrete',yaw=side*(9+(i%4)*7),roll=side*5)
            if i%2==0:crystal(props,'OuterCrystal',(x-side*8,18,z+8),t['accent'],.7+(i%3)*.18,i*31)
    # Real cave roof and walls, clear of both route and Double Jump envelope.
    cave=item('Model','CrystalCave',props)
    colliders=[]
    for name,pos,size in [('CaveWestWall',(-38,40,-476),(8,54,110)),
                          ('CaveEastWall',(49,40,-476),(8,54,110)),
                          ('CaveRoof',(5.5,69,-476),(95,6,110))]:
        part(cave,name,pos,size,t['rock'],collide=True,material='concrete')
        colliders.append(dict(name=name,position=pos,size=size))
    for z in (-424,-527):arch(cave,'CaveArch',z,74,24,40,t)
    for i,z in enumerate((-441,-471,-502)):
        crystal(cave,'CaveGlowL',(-25,34,z),t['accent'],.7,i*40)
        crystal(cave,'CaveGlowR',(41,34,z-5),t['pulse'],.75,-i*30)
    sign(props,'CaveChoice','FAST LIFT  /  SIDE STEPS',(0,51,-428),(25,2.2,.2),bg=t['base'],fg=t['surface'])
    # Fork language is shown once; the bridge itself gives a full amber warning.
    sign(props,'PulseChoice','PULSE BRIDGE  /  SOLID SIDE PATH',(2,48,-540),(31,2.2,.2),bg=t['base'],fg=t['surface'])
    for p in route:
        if p.get('motion')=='Blink':
            for side in (-1,1):crystal(props,'PulseCrystal',(p['x']+side*11,22,p['z']),t['pulse'],.48)
    # Distinct low river canyon beneath the moving-crystal section.
    part(props,'CrystalStream',(-1,11,-697),(38,.5,97),t['moving'],material='neon',transparency=.25)
    for x in (-24,24):beam(props,'StreamBank',(x,14,-657),(x,14,-738),3,t['rock'],'concrete')
    moving=by_name['CrystalShuttle'];travel=moving['travel']
    for f in (0,1):
        x=moving['x']+travel[0]*f;z=moving['z']
        # Sparse corner brackets indicate motion limits, never a fake solid floor.
        y=moving['top']+travel[1]*f-3
        for side in (-1,1):
            for forward in (-1,1):
                beam(props,'DockBracket',(x+side*(moving['width']/2+1),y,z+forward*(moving['depth']/2+1)),
                     (x+side*(moving['width']/2-1),y,z+forward*(moving['depth']/2+1)),.12,t['moving'])
    sign(props,'MovingHint','RIDE OR LEAP',(0,49,-656),(19,2,.2),bg=t['base'],fg=t['surface'])
    arch(props,'SunArch',-757,62,20,31,t)
    for z in (-776,-814,-855):
        for side in (-1,1):
            part(props,'SunColumn',(side*31,34,z),(4,23,5),t['surface'],material='concrete')
            part(props,'SunCap',(side*31,46,z),(7,2,8),t['landing'])
    # Visible edge rails create an avoidable precision lane at the final descent.
    p=by_name['Sun03'];obstacles=[]
    for side in (-1,1):
        pos=(p['x']+side*(p['width']/2+.8),p['top']+.25,p['z']);size=(.55,.5,p['depth']-1)
        part(hazards,'SunEdgeHazard',pos,size,t['danger'],material='neon',touch=True)
        obstacles.append(dict(name='SunEdgeHazard',position=pos,size=size))
    bounds_center=(5,42,-600);bounds_size=(132,110,680)
    part(root,'Bounds',bounds_center,bounds_size,t['accent'],transparency=1)
    part(hazards,'KillFloor',(5,6,-600),(132,2,680),t['danger'],transparency=1,touch=True)
    # Mist below the route makes gaps readable without suggesting a walkable floor.
    part(props,'DepthMist',(5,4,-600),(132,.2,680),t['moving'],transparency=.72,material='glass')
    edges=[transition(a,b) for a,b in zip(route,route[1:])]
    for branch in data['branches']:
        chain=[by_name[n] for n in branch['chain']]
        branch['transitions']=[transition(a,b) for a,b in zip(chain,chain[1:])]
    data.update(primary=route,transitions=edges,gates=gate_records,colliders=colliders,obstacles=obstacles,
        start=(0,start['top']+3.5,start['z']+2),finish=(fx,fy+3.5,fz),finish_surface=fy,
        finish_walk_target=(fx,fy,fz-2),finish_size=finish_size,finish_pad_size=paint_size,finish_yaw=0,
        bounds=dict(center=bounds_center,size=bounds_size),course_length_studs=route_length,
        route_length_studs=route_length,course_height_studs=4,
        movers=[p for p in surfaces if p.get('motion')=='Shuttle'],
        timed_platforms=[p for p in surfaces if p.get('motion')=='Blink'])
    COURSE_METADATA[data['id']]=data
    return root

def build_lobby():
    from lobby05 import build_lobby as make_lobby
    return make_lobby()

def build_world():
    geometry._ids=itertools.count(1);COURSE_METADATA.clear()
    lobby=build_lobby();folder=item('Folder','Maps')
    for data in courses():folder.append(build_course(data))
    return lobby,folder
