"""CRYSTAL RUN | precise | five forward biomes | Dash + Double Jump.

The centre cave ledge and final long gap reward deliberate skill use; permanent
side routes bypass the cave ledge and timed bridge. Every failure restarts the
whole run. Mandatory section landings are progress checks, never checkpoints.
"""
from copy import deepcopy

def course():
    route=[]
    def pad(name,x,z,top,width=8,depth=8,stage=0,mode='jump',**extra):
        p=dict(name=name,x=x,z=z,top=top,width=width,depth=depth,yaw=0,
               completed_stage=stage,mode=mode,section=min(5,stage+1),kind='step')
        p.update(extra);route.append(p);return p
    pad('LaunchDeck',0,-300,30,34,28,kind='launch')
    # Small individual stones, alternating sides and heights; no floor bridges.
    pad('Moss01',-3,-323,31,9,9)
    pad('Moss02',4,-338,32)
    pad('Moss03',-5,-352,30)
    pad('Moss04',5,-366,32,7,8)
    pad('Moss05',-5,-381,31)
    pad('Moss06',3,-395,32)
    pad('Landing01',0,-413,32,16,16,stage=1,kind='landing')
    # Fast double-jump ledge and a longer normal-jump side staircase.
    pad('CaveApproach',0,-432,32,9,9,stage=1)
    pad('CrystalLedge',0,-449,42,8,8,stage=1,mode='double',skill='DoubleJump')
    pad('CaveBalcony',-9,-464,42,8,8,stage=1)
    pad('CaveCut',3,-478,40,7,8,stage=1)
    pad('CaveStep',-7,-493,39,8,8,stage=1)
    pad('CaveExit',0,-509,37,9,9,stage=1)
    pad('Landing02',0,-529,36,16,16,stage=2,kind='landing')
    # Long on-window, amber warning, ghost remains when the floor disappears.
    pad('PulseApproach',4,-548,35,9,9,stage=2)
    pad('PulseEntry',-2,-564,34,9,9,stage=2)
    for i,(x,z) in enumerate(((0,-580),(-3,-596),(2,-612)),1):
        pad('Pulse%02d'%i,x,z,34,8,9,stage=2,motion='Blink',period=6.5,
            on_duration=4.8,warning_duration=1.2,phase=0)
    pad('PulseExit',-3,-628,34,8,9,stage=2)
    pad('Landing03',0,-647,34,16,16,stage=3,kind='landing')
    # Moving crystal rises and travels sideways between its docks.
    pad('ShuttleEntry',-7,-666,34,9,9,stage=3)
    pad('CrystalShuttle',-9,-682,32,9,10,stage=3,motion='Shuttle',
        travel=(8,3,0),period=6,dwell=1.4)
    pad('ShuttleExit',5,-698,37,9,9,stage=3)
    pad('Current01',-5,-712,36,8,8,stage=3)
    pad('Current02',5,-727,35,8,8,stage=3)
    pad('Landing04',0,-746,36,16,16,stage=4,kind='landing')
    # A long skill gap followed by a descent and narrow final receiver.
    pad('Sun01',-5,-765,34,9,9,stage=4)
    pad('DashReceiver',4,-786,35,8,8,stage=4,mode='dash',skill='Dash')
    pad('Sun02',-5,-801,34,8,8,stage=4)
    pad('Sun03',3,-816,32,8,9,stage=4)
    # End directly after the precision descent; no redundant final zigzag tail.
    pad('Landing05',0,-835,34,16,16,stage=5,kind='landing')
    pad('FinishDeck',0,-858,34,26,24,stage=5,kind='finish')
    alternates=[]
    def alt(name,x,z,top,width,depth,stage):
        alternates.append(dict(name=name,x=x,z=z,top=top,width=width,depth=depth,yaw=0,
            completed_stage=stage,mode='jump',section=stage+1,kind='step',branch='side'))
    for args in [('CaveSide01',11,-438,35,9,9,1),('CaveSide02',21,-451,38,9,9,1),
                 ('CaveSide03',21,-466,41,9,9,1),('CaveSide04',16,-481,40,9,9,1),
                 ('CaveSide05',12,-496,38,9,9,1),('PulseSide01',18,-544,36,9,9,2),
                 ('PulseSide02',24,-560,37,9,9,2),('PulseSide03',28,-576,35,9,9,2),
                 ('PulseSide04',23,-592,34,9,9,2),('PulseSide05',27,-608,35,9,9,2),
                 ('PulseSide06',18,-624,34,9,9,2),('PulseSide07',8,-635,34,9,9,2)]:alt(*args)
    return deepcopy(dict(id='CrystalRun',title='CRYSTAL RUN',theme='crystal',
        difficulty_label='PRECISE',main_mechanic='Forward skill race',
        description='Dash through sunlit ruins, double-jump into the crystal cave, and read the pulse bridge.',
        route=route,alternates=alternates,
        sections=[dict(section=i,title=title,type=kind,landing='Landing%02d'%i)
            for i,title,kind in [(1,'MOSSWAY','offset jumps'),(2,'CRYSTAL LIFT','cave ledge and bypass'),
              (3,'PULSE BRIDGE','timed floor and bypass'),(4,'SPLIT CURRENT','moving crystal'),
              (5,'SUNBREAK','dash gap and precision')]],
        branches=[dict(label='Cave staircase',chain=['CaveApproach','CaveSide01','CaveSide02','CaveSide03','CaveSide04','CaveSide05','CaveExit']),
                  dict(label='Permanent pulse bypass',chain=['Landing02','PulseSide01','PulseSide02','PulseSide03','PulseSide04','PulseSide05','PulseSide06','PulseSide07','Landing03'])]))
