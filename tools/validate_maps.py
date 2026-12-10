"""Reachability, ordered section geometry and source/map contracts for Crystal Run.
Analytic checks are not a human playtest; exact Studio traversal is a separate gate.
"""
from pathlib import Path
import hashlib,json,math
from maps import courses
from physics import *
from world import build_world,COURSE_METADATA,approach,end_pose

ROOT=Path(__file__).resolve().parents[1]

def validate():
    checks=[]
    def check(ok,label):
        checks.append(dict(name=label,passed=bool(ok)))
        assert ok,label
    lobby,folder=build_world()
    data=COURSE_METADATA['CrystalRun'];route=data['primary'];surfaces=route+data['alternates']
    by_name={p['name']:p for p in surfaces}
    check(len(courses())==1 and len(folder.findall('Item'))==1,'Only Crystal Run is active')
    check(len(data['sections'])==5,'Five distinct sections')
    check(len({s['type'] for s in data['sections']})==5,'Each section has a distinct mechanic')
    check(data['course_length_studs']>=550 and data['course_length_studs']<=650,'Short forward course length')
    check(all(b['z']<a['z'] for a,b in zip(route,route[1:])),'Main route continuously advances forward')
    check(max(p['top'] for p in surfaces)-min(p['top'] for p in surfaces)<20,'Height variation without tower stacking')
    stepping=[p for p in surfaces if p['kind']=='step']
    check(all(7<=p['width']<=9 and 8<=p['depth']<=10 for p in stepping),'Individual stepping blocks are7-9wide and8-10deep')
    check(len(route)>=33,'Precision route has at least33 distinct nodes')
    check(len(data['movers'])==1 and len(data['timed_platforms'])==3,'Moving crystal and readable pulse bridge')
    edges=data['transitions']+[e for b in data['branches'] for e in b['transitions']]
    check(any(e['mode']=='double' for e in edges) and any(e['mode']=='dash' for e in edges),'Both skills have an authored use')
    for edge in edges:
        check(edge['distance']<=edge['safe_horizontal']+.001 and edge['rise']<=edge['safe_apex']+.001,
              '85% base-stat reach: '+edge['from_name']+' -> '+edge['to_name'])
        a=end_pose(by_name[edge['from_name']]);b=by_name[edge['to_name']]
        takeoff,landing=edge['takeoff'],edge['landing']
        # Conservative upright avatar, clear of real roof/walls throughout arc.
        clear=True
        for n in range(1,math.ceil(edge['flight']*120)+1):
            t=min(edge['flight'],n/120)
            horizontal=WALK_SPEED*t
            if edge['mode'] in ('dash','combo'):
                horizontal+=max(0,DASH_SPEED-WALK_SPEED)*min(t,DASH_DURATION)
            f=min(1,horizontal/max(edge['distance'],.001))
            pos=[takeoff[i]+(landing[i]-takeoff[i])*f for i in range(3)]
            pos[1]=a['top']+height_at(t,edge['mode'])
            for block in data['colliders']:
                c=block['position'];s=block['size']
                if abs(pos[0]-c[0])<s[0]/2+1 and abs(pos[2]-c[2])<s[2]/2+1 and pos[1]<c[1]+s[1]/2 and pos[1]+5.5>c[1]-s[1]/2:
                    clear=False
            for hazard in data['obstacles']:
                c=hazard['position'];s=hazard['size']
                if abs(pos[0]-c[0])<s[0]/2+.9 and abs(pos[2]-c[2])<s[2]/2+.9 and pos[1]<c[1]+s[1]/2 and pos[1]+5.5>c[1]-s[1]/2:
                    clear=False
        check(clear,'Avatar arc clears roof/walls/rails: '+edge['to_name'])
    for branch in data['branches']:
        check(all(e['mode']=='jump' for e in branch['transitions']),branch['label']+' is a permanent normal-jump option')
        check(all(not by_name[n].get('motion') for n in branch['chain']),branch['label']+' does not require timing')
    # A player may read the cue safely on PulseEntry. Crossing includes full
    # jump airtime, walking across each small block and an80ms landing pause.
    pulse_edges=[e for e in data['transitions'] if e['from_name'] in ('PulseEntry','Pulse01','Pulse02','Pulse03')]
    pulse_seconds=sum(max(e['distance']/WALK_SPEED,e['flight'])+.08 for e in pulse_edges)
    for previous,following in zip(pulse_edges,pulse_edges[1:]):
        a,b=previous['landing'],following['takeoff']
        pulse_seconds+=math.hypot(b[0]-a[0],b[2]-a[2])/WALK_SPEED
    check(pulse_seconds<min(p['on_duration'] for p in data['timed_platforms'])-.5,
          'Pulse crossing allows landing pauses and at leasthalfsecond spare')
    for i,p in enumerate(route):
        if p['kind']!='landing':continue
        stage=p['completed_stage']
        check(stage in range(1,6),'Ordered landing '+p['name'])
        check(p['width']>=16 and p['depth']>=16,'Noncolliding ten-player rest area '+p['name'])
        if i+1<len(route):
            a=end_pose(route[i-1]);b=route[i+1];ta,lb=approach(a,b)
            skip_distance=math.hypot(ta[0]-lb[0],ta[2]-lb[2]);rise=b['top']-a['top']
            # Optimistic max-upgrade DoubleJump at first apex + one Dash.
            peak=JUMP_SPEED**2/(2*GRAVITY)+55**2/(2*GRAVITY)
            disc=2*GRAVITY*(peak-rise)
            total=JUMP_SPEED/GRAVITY+55/GRAVITY+(math.sqrt(disc)/GRAVITY if disc>=0 else 0)
            maximum=WALK_SPEED*total+(DASH_SPEED-WALK_SPEED)*DASH_DURATION
            check(skip_distance>maximum,'Mandatory landing cannot be jumped over with max combo '+p['name'])
    # Every floor beneath the cave has enough headroom even with max upgrades.
    roof_bottom=66
    check(all(p['top']+JUMP_SPEED**2/(2*GRAVITY)+55**2/(2*GRAVITY)+5.5<roof_bottom
              for p in surfaces if -527<=p['z']<=-424),'Cave permits full upgraded DoubleJump and avatar headroom')
    names=[node.findtext('Properties/string[@name="Name"]') for node in folder.iter('Item')]
    check(all(n in names for n in ['Start','Finish','FinishPad','Bounds','Gates','Hazards']),'Game-loop map contract')
    check(all('Start%02d'%i in names for i in range(1,11)),'Ten grid slots')
    check(all('Gate%02d'%i in names for i in range(1,6)),'Five mandatory landing gates')
    final=route[-1];finish=data['finish_walk_target'];pad_size=data['finish_pad_size']
    check(abs(finish[0]-final['x'])+pad_size[0]/2<=final['width']/2
          and abs(finish[2]-final['z'])+pad_size[2]/2<=final['depth']/2,
          'Exact finish pad is fully supported by the finish deck')
    check(data['finish'][2]==finish[2]+pad_size[2]/2==final['z']+final['depth']/2,
          'Finish plane and painted stripe start exactly at the arrival edge')
    check(data['finish_size'][0]==pad_size[0]==final['width'] and data['finish_surface']==final['top'],
          'Every lane crosses the stripe at the deck surface')
    check(all(p['completed_stage']==0 for p in route[:5]),'Warmup cannot grant future progress')
    check(sum(e['mode']=='double' for e in data['transitions'])==1,'Only one required DoubleJump edge; four-second cooldown cannot block the route')
    metrics=dict(checks=len(checks),passed=sum(c['passed'] for c in checks),failed=0,
                 scope='Analytic source and geometry validation; not Studio or real-player evidence',
                 base_stats=dict(walk=WALK_SPEED,jump=JUMP_SPEED,double_jump=DOUBLE_JUMP_SPEED,dash=DASH_SPEED,duration=DASH_DURATION,gravity=GRAVITY),
                 course_length=data['course_length_studs'],primary_edges=len(data['transitions']),
                 branch_edges=sum(len(b['transitions']) for b in data['branches']),
                 pulse_crossing_seconds=round(pulse_seconds,3),details=checks)
    (ROOT/'docs/map-validation.json').write_text(json.dumps(metrics,indent=2)+'\n',encoding='utf-8')
    (ROOT/'docs/map-metrics.json').write_text(json.dumps(COURSE_METADATA,indent=2)+'\n',encoding='utf-8')
    return metrics

if __name__=='__main__':print(json.dumps({k:v for k,v in validate().items() if k!='details'}))
