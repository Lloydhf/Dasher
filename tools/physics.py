"""Conservative base-stat envelopes; Double Jump resets vertical speed once.
The 85% envelope includes take-off/landing insets, not only platform edges.
"""
from pathlib import Path
import math,re
ROOT=Path(__file__).resolve().parents[1]
CONFIG=(ROOT/'src/shared/Config.luau').read_text(encoding='utf-8')
def constant(name):
    m=re.search(r'Config\.'+name+r'\s*=\s*([\d.]+)',CONFIG)
    assert m,name
    return float(m.group(1))
WALK_SPEED=constant('WalkSpeed')
JUMP_SPEED=constant('JumpPower')
DOUBLE_JUMP_SPEED=constant('DoubleJumpSpeed')
DASH_SPEED=constant('DashSpeed')
DASH_DURATION=constant('DashDuration')
GRAVITY=float(re.search(r"prop\(ws,'float','Gravity',([\d.]+)\)",(ROOT/'tools/build.py').read_text(encoding='utf-8')).group(1))
SAFETY=.85
DOUBLE_DELAY=.22

def jump_limits(rise=0,mode='jump',margin=SAFETY):
    double=mode in ('double','combo');dash=mode in ('dash','combo')
    delay=DOUBLE_DELAY if double else 0
    height=JUMP_SPEED*delay-GRAVITY*delay*delay/2
    speed=DOUBLE_JUMP_SPEED if double else JUMP_SPEED
    apex=height+speed*speed/(2*GRAVITY)
    disc=speed*speed-2*GRAVITY*(rise-height)
    flight=delay+(speed+math.sqrt(disc))/GRAVITY if disc>=0 else 0
    horizontal=WALK_SPEED*flight+(max(0,DASH_SPEED-WALK_SPEED)*min(DASH_DURATION,flight) if dash else 0)
    return dict(apex=apex,safe_apex=apex*margin,flight=flight,horizontal=horizontal,
                safe_horizontal=horizontal*margin,double_jump_at=delay,dash_duration=DASH_DURATION if dash else 0)

def assert_jump(rise,distance,mode='jump',label='jump'):
    limits=jump_limits(rise,mode)
    assert rise<=limits['safe_apex']+.001,(label,'vertical rise exceeds85% envelope',rise,limits)
    assert distance<=limits['safe_horizontal']+.001,(label,'gap exceeds85% envelope',distance,limits)
    return limits

def height_at(t,mode='jump'):
    if mode in ('double','combo') and t>=DOUBLE_DELAY:
        first=JUMP_SPEED*DOUBLE_DELAY-GRAVITY*DOUBLE_DELAY**2/2;dt=t-DOUBLE_DELAY
        return first+DOUBLE_JUMP_SPEED*dt-GRAVITY*dt*dt/2
    return JUMP_SPEED*t-GRAVITY*t*t/2
