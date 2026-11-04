"""Dasher Commons: an original, grounded Roblox brick courtyard.

Only geometry changes here. Spawn, cameras and four menu NPC contracts are kept.
The shallow garden is backed by the continuous collision foundation: no water trap.
"""
import math
import xml.etree.ElementTree as ET


def build_lobby():
    from world import item, part, scalar, value, light, sign, circle_ring

    lobby = item('Model', 'Lobby')
    structure = item('Folder', 'Architecture', lobby)
    garden = item('Folder', 'Landscape', lobby)
    decor = item('Folder', 'Details', lobby)
    floor = 64
    ivory, stone, ink = (247, 240, 215), (169, 184, 183), (28, 51, 62)
    grass, leaf, wood = (104, 182, 97), (63, 143, 88), (133, 92, 64)
    gold, blue, water = (246, 197, 79), (82, 181, 211), (65, 192, 222)

    def prop(node, typ, name, val):
        existing = node.find(f"Properties/*[@name='{name}']")
        if existing is None:
            scalar(node, typ, name, val)
        else:
            existing.text = str(val).lower() if isinstance(val, bool) else str(val)

    def brick(parent, name, pos, size, rgb, studs=False, walls=False, **kw):
        node = part(parent, name, pos, size, rgb, material='plastic', **kw)
        if studs:
            prop(node, 'token', 'TopSurface', 3)
        if walls:
            for side in ('Front', 'Back', 'Left', 'Right'):
                prop(node, 'token', side+'Surface', 3)
        return node

    def tint(node, slot='accent'):
        value(node, 'StringValue', 'LobbyTint', slot)
        return node

    def cylinder(parent, name, x, y, z, radius, height, rgb, **kw):
        return part(parent, name, (x, y, z), (height, radius*2, radius*2), rgb,
                    shape=2, roll=90, **kw)

    def plaque(parent, name, text, pos, size, title=False, **kw):
        node = sign(parent, name, text, pos, size, title=title, **kw)
        for label in node.iter('Item'):
            if label.attrib.get('class') == 'TextLabel':
                prop(label, 'token', 'Font', 26 if title else 17)
        return node

    # The entire courtyard has one safe floor, including the decorative pond.
    brick(structure, 'CourtyardFoundation', (0, 55, 158), (168, 18, 154), ink,
          walls=True, collide=True)
    # Invisible edge walls overlap at all four corners and start below the floor.
    # Top y=162 is well above the tallest cliff (y=98) + an 88-stud/s Updraft
    # (19.74 studs at gravity 196.2), while the courtyard remains open overhead.
    # This decorative gateway is not a round exit: race travel uses teleporting.
    bounds = item('Folder', 'LobbyBoundary', lobby)
    for name, pos, size in [
            ('BoundaryWest', (-83, 106, 158), (2, 112, 154)),
            ('BoundaryEast', (83, 106, 158), (2, 112, 154)),
            ('BoundaryNorth', (0, 106, 82), (168, 112, 2)),
            ('BoundarySouth', (0, 106, 234), (168, 112, 2))]:
        boundary = part(bounds, name, pos, size, stone, transparency=1, collide=True)
        prop(boundary, 'bool', 'CanQuery', False)
        prop(boundary, 'bool', 'CastShadow', False)
    for ix in range(10):
        for iz in range(9):
            tone = grass if (ix+iz) % 2 else (110, 188, 103)
            brick(garden, 'GrassTile', (-72+ix*16, 64.025, 94+iz*16), (16, .05, 16), tone, studs=True)
    for name, x, z, sx, sz in [('ArrivalWalk', 0, 196, 34, 54),
                             ('MarketWalk', 0, 162, 125, 16),
                             ('BoardWalk', -42, 130, 16, 50),
                             ('LockerWalk', 43, 139, 16, 58),
                             ('PondNorthWalk', 0, 107, 100, 13)]:
        brick(structure, name, (x, 64.075, z), (sx, .15, sz), ivory, studs=True)
    for x in (-17.3, 17.3):
        brick(decor, 'PathEdging', (x, 64.15, 196), (.3, .3, 54), stone)

    # Broken-height stone silhouettes frame the view without enclosing the sky.
    for side in (-1, 1):
        for n, h in enumerate((25, 30, 22, 28, 25, 20, 15)):
            x, z = side*79, 94+n*20
            rock = (76+5*(n % 3), 105+5*(n % 3), 111+5*(n % 3))
            brick(structure, 'TerraceCliff', (x, floor+h/2, z), (12, h, 20), rock,
                  studs=True, walls=True, collide=True)
            brick(garden, 'CliffGrass', (x, floor+h+.18, z), (12, .36, 20), leaf, studs=True)
            if n % 2 == 0:
                brick(structure, 'CliffFoot', (side*69, floor+3, z), (9, 6, 16), stone,
                      studs=True, walls=True, collide=True)
        for x in (23, 47, 67):
            brick(structure, 'LowGardenWall', (side*x, floor+2.3, 232), (22, 4.6, 6), stone,
                  studs=True, walls=True, collide=True)
    for n, h in enumerate((25, 28, 34, 27, 25, 32, 29, 25)):
        x = -70+n*20
        brick(structure, 'NorthernCliff', (x, floor+h/2, 85), (20, h, 12), (78, 107, 113),
              studs=True, walls=True, collide=True)
        brick(garden, 'NorthGrass', (x, floor+h+.18, 85), (20, .36, 12), leaf, studs=True)
    brick(structure, 'EntryThreshold', (0, 65.5, 233), (25, 3, 4), stone, collide=True)
    for x in (-14, 14):
        brick(structure, 'EntryPillar', (x, 70, 229), (4, 12, 5), stone, studs=True, collide=True)
        lamp = part(decor, 'GateLantern', (x, 76.5, 229), (2, 1, 2), gold, material='neon')
        light(lamp, 'WarmLight', gold, .4, 15)
    brick(structure, 'GatewaySignBeam', (0, 72, 229), (28, 4.3, 4), wood)

    # An intentionally quiet water garden replaces the old procedural fountain.
    pond = item('Model', 'WaterGarden', lobby)
    brick(pond, 'PondBed', (0, 64.035, 133), (58, .07, 38), (59, 137, 151))
    part(pond, 'ShallowWater', (0, 64.16, 133), (56, .12, 36), water,
         material='glass', transparency=.16)
    for x in (-29, 29):
        brick(pond, 'StoneCoping', (x, 64.35, 133), (1, .7, 40), stone, collide=True)
    for z in (114, 152):
        brick(pond, 'StoneCoping', (0, 64.35, z), (58, .7, 1), stone, collide=True)
    brick(pond, 'GardenBridge', (0, 64.45, 133), (12, .9, 40), ivory, studs=True, collide=True)
    for z in range(116, 153, 6):
        brick(pond, 'BridgeJoint', (0, 64.907, z), (11.6, .014, .07), stone)
    for x, z, h in [(-18, 122, 1.5), (-18, 136, 3), (-18, 146, 1.5),
                    (19, 123, 1.5), (19, 139, 2.5)]:
        brick(pond, 'GardenSteppingStone', (x, floor+h/2, z), (9, h, 9), stone, studs=True, collide=True)
        brick(pond, 'StoneCap', (x, floor+h+.06, z), (9.2, .12, 9.2), ivory, studs=True)
    # Low reeds stand on the pond bed; every visual element has a visible support.
    for x, z in [(-23, 118), (23, 148), (-23, 148)]:
        for n in range(3):
            brick(pond, 'Reed', (x+(n-1)*.8, floor+1.2+n*.25, z), (.3, 2.4+n*.5, .3), leaf)

    def tree(x, z, h):
        brick(garden, 'TreeBed', (x, 64.1, z), (7, .2, 7), (97, 133, 81), studs=True)
        brick(garden, 'TreeTrunk', (x, floor+h*.38, z), (1.7, h*.76, 1.7), wood, collide=True)
        for dx, dz, scale in [(-1.4, .3, 1), (1.5, -.7, .85), (0, 1, .72)]:
            brick(garden, 'BlockCanopy', (x+dx, floor+h*.77+scale*1.5, z+dz),
                  (7.5*scale, 5*scale, 7*scale), leaf if dx else grass, studs=True)
    for x, z, h in [(-63, 117, 13), (-63, 192, 12), (-64, 215, 14),
                     (63, 118, 14), (63, 191, 12), (64, 216, 13),
                     (-24, 98, 12), (24, 98, 13)]:
        tree(x, z, h)
    for x, z in [(-27, 180), (27, 180), (-28, 213), (23, 212), (-63, 144), (63, 144)]:
        brick(garden, 'FlowerPlanter', (x, 64.7, z), (7, 1.4, 4), stone, studs=True, collide=True)
        brick(garden, 'PlanterHedge', (x, 65.6, z), (6.2, .6, 3.2), leaf, studs=True)
        for n in range(3):
            flower = (250, 218, 122) if n % 2 else (239, 145, 136)
            brick(garden, 'FlowerStem', (x+(n-1)*1.7, 66.1, z), (.13, .7, .13), leaf)
            brick(garden, 'Flower', (x+(n-1)*1.7, 66.5, z), (.8, .25, .8), flower)

    # Spawn stays at the exact old location and has room for all ten arrivals.
    cylinder(decor, 'ArrivalPlaza', 0, 64.10, 185, 15, .2, stone)
    cylinder(decor, 'PlazaInset', 0, 64.22, 185, 12, .04, wood)
    for n in range(8):
        a = math.tau*n/8
        brick(decor, 'StarRay', (math.sin(a)*3.7, 64.26, 185+math.cos(a)*3.7),
              (1.7, .04, 6.3), ivory, yaw=math.degrees(a))
    cylinder(decor, 'StarCore', 0, 64.29, 185, 2.3, .03, ivory)
    circle_ring(decor, 'PlazaInlay', (0, 64.25, 185), 13, .10, gold, segments=24)
    spawn = part(lobby, 'SpawnLocation', (0, 64.5, 185), (10, 1, 10), ivory,
                 cls='SpawnLocation', transparency=1)
    scalar(spawn, 'bool', 'Neutral', True)
    scalar(spawn, 'float', 'Duration', 0)
    scalar(spawn, 'bool', 'AllowTeamChangeOnTouch', False)
    for n in range(10):
        tint(cylinder(decor, 'ArrivalMarker', (n % 5-2)*4.3, 64.31, 187+(n//5)*4.3,
                      .48, .06, blue, transparency=1))

    def npc(name, page, x, z, yaw, shirt):
        """Simple classic block avatars; motion values preserve dialogue animation."""
        model = item('Model', page+'_NPC', lobby)
        angle = math.radians(yaw)
        def body(label, px, py, pz, size, rgb, motion=None, **kw):
            pos = (x+math.cos(angle)*px+math.sin(angle)*pz,
                   floor+py, z-math.sin(angle)*px+math.cos(angle)*pz)
            node = part(model, label, pos, size, rgb, yaw=yaw, **kw)
            if motion:
                value(node, 'StringValue', 'NPCMotion', motion)
            return node
        root = body('HumanoidRootPart', 0, 3.1, 0, (2, 2, 1), shirt, transparency=1)
        scalar(model, 'Ref', 'PrimaryPart', root.attrib['referent'])
        for key, val in [('MenuPage', page), ('NPCName', name), ('NPCStyle', page),
                         ('NPCRole', {'Shop':'Trail merchant', 'Inventory':'Your locker',
                                      'Quests':'Daily rewards', 'Leaderboard':'Race rankings'}[page])]:
            value(root, 'StringValue', key, val)
        for key, pos in [('NPCHeadPivot', (0, 1.72, 0)), ('NPCLeftArmPivot', (-1.15, .9, 0)),
                         ('NPCRightArmPivot', (1.15, .9, 0))]:
            value(root, 'Vector3Value', key, pos)
        prompt = item('ProximityPrompt', 'StationPrompt', root)
        for typ, key, val in [('string','ActionText','Talk'), ('string','ObjectText',name),
                              ('float','MaxActivationDistance',10), ('float','HoldDuration',0),
                              ('bool','RequiresLineOfSight',False), ('token','KeyboardKeyCode',101),
                              ('token','GamepadKeyCode',1002)]:
            scalar(prompt, typ, key, val)
        skin = (239, 201, 147)
        body('Torso', 0, 3.05, 0, (2, 2, 1), shirt, 'Body')
        body('JacketZip', 0, 3.05, .52, (.09, 1.7, .06), ivory, 'Body')
        body('Badge', -.53, 3.5, .54, (.42, .32, .07), gold, 'Body')
        for sx, side in [(-1, 'Left'), (1, 'Right')]:
            body(side+'Leg', sx*.52, 1.05, 0, (.96, 2, 1), ink)
            body(side+'Shoe', sx*.52, .2, .15, (1, .4, 1.3), ivory)
            body(side+'Arm', sx*1.5, 3.05, 0, (.9, 2, 1), shirt, side+'Arm')
            body(side+'Hand', sx*1.5, 2.1, .02, (.91, .55, 1.01), skin, side+'Arm')
        body('Neck', 0, 4.14, 0, (.6, .4, .6), skin, 'Head')
        body('Head', 0, 4.9, 0, (1.7, 1.7, 1.5), skin, 'Head')
        for sx in (-1, 1):
            body('Eye', sx*.34, 5.05, .764, (.16, .24, .035), ink, 'Head')
            body('SmileCorner', sx*.21, 4.64, .765, (.10, .13, .035), ink, 'Head')
        body('Smile', 0, 4.56, .765, (.38, .08, .035), ink, 'Head')
        body('Hair', 0, 5.76, -.05, (1.8, .27, 1.55), wood, 'Head')
        if page == 'Shop':
            body('Cap', 0, 5.95, 0, (1.95, .32, 1.65), shirt, 'Head')
            body('CapBrim', 0, 5.78, .8, (2.1, .13, .8), shirt, 'Head')
            body('Apron', 0, 2.77, .58, (1.4, 1.45, .12), wood, 'Body')
        elif page == 'Inventory':
            body('Headset', 0, 5.93, 0, (2.05, .15, .4), ink, 'Head')
            for sx in (-1, 1):
                body('Earpiece', sx*.97, 5.1, 0, (.26, .55, .6), blue, 'Head')
        elif page == 'Quests':
            body('Headband', 0, 5.58, .78, (1.74, .16, .08), gold, 'Head')
            body('Journal', -1.5, 2.2, .64, (.8, 1, .22), wood, 'LeftArm')
            body('JournalPaper', -1.5, 2.2, .77, (.66, .85, .04), ivory, 'LeftArm')
        else:
            body('JacketStripe', 0, 2.25, .55, (2, .15, .09), ivory, 'Body')
            body('Clipboard', 1.5, 2.35, .66, (.8, 1, .18), wood, 'RightArm')
            body('Paper', 1.5, 2.35, .77, (.65, .85, .04), ivory, 'RightArm')
        return model

    def stall(page, title, x, z, yaw, shirt, name):
        model = item('Model', page+'Pavilion', lobby)
        a = math.radians(yaw)
        def p(label, px, py, pz, size, rgb, **kw):
            return brick(model, label, (x+math.cos(a)*px+math.sin(a)*pz, floor+py,
                                       z-math.sin(a)*px+math.cos(a)*pz), size, rgb, yaw=yaw, **kw)
        p('StonePlatform', 0, .2, 0, (24, .4, 18), stone, studs=True)
        p('BackWall', 0, 3.2, -6, (20, 6.4, .8), wood, studs=True, collide=True)
        for xx in (-10, 10):
            p('AwningPost', xx, 6.1, -6, (1, 12.2, 1), wood, collide=True)
        p('Awning', 0, 12.2, 0, (24, .7, 18), shirt, studs=True)
        for xx in (-9, -3, 3, 9):
            p('AwningStripe', xx, 12.565, 0, (3, .03, 18), ivory)
        p('AwningFringe', 0, 11.55, 8.7, (24, 1.1, .55), shirt)
        p('SideCounter', -4.3, 1.9, 3.4, (9, 3.8, 3.6), wood, collide=True)
        p('Countertop', -4.3, 3.97, 3.4, (9.6, .34, 4), ivory)
        p('CounterPanel', -4.3, 2.05, 5.23, (8.4, 2.7, .12), shirt)
        p('Shelf', 0, 3.7, -4.5, (18, .3, 2.2), ivory)
        for n, xx in enumerate((-5.5, 0, 5.5)):
            tone = (blue, gold, (184, 145, 211))[n]
            p('DisplayBase', xx, 4.02, -4.4, (3, .35, 1.7), ink)
            if page == 'Shop':
                for j in range(3):
                    p('TrailSample', xx-.7+j*.6, 4.5+j*.35, -4.4, (.6, .6, .6), tone)
            else:
                p('StyleDisplay', xx, 4.8, -4.4, (1.5, 1.3, .8), tone)
                p('DisplayCollar', xx, 5.5, -4.4, (.5, .2, .5), ivory)
        p('Register', -1.6, 4.3, 3.4, (1.8, .35, 1.4), ink)
        p('RegisterStand', -1.6, 4.9, 3.1, (.25, 1, .25), ink)
        p('RegisterScreen', -1.6, 5.4, 3.13, (1.8, .95, .15), ink)
        p('ScreenGlass', -1.6, 5.4, 3.22, (1.5, .65, .025), blue)
        labelpos = (x+math.sin(a)*9.05, floor+12.6, z+math.cos(a)*9.05)
        plaque(model, 'StallTitle', title, labelpos, (18, 3.2, .18), title=True,
               yaw=yaw, bg=ink, fg=ivory)
        npc(name, page, x+math.cos(a)*3.4+math.sin(a)*3,
            z-math.sin(a)*3.4+math.cos(a)*3, yaw, shirt)
    stall('Shop', 'TRAIL SHOP', -55, 163, 90, (205, 109, 80), 'MILO')
    stall('Inventory', 'YOUR LOCKER', 55, 163, -90, (85, 160, 190), 'NOVA')

    chest = item('Model', 'RewardChest', lobby)
    # One local frame keeps the latch, sign, stand and guide facing the plaza.
    reward_x, reward_z, reward_yaw = 43, 205, -115
    reward_angle = math.radians(reward_yaw)
    def reward_position(x, y, z):
        return (reward_x+math.cos(reward_angle)*x+math.sin(reward_angle)*z,
                floor+y, reward_z-math.sin(reward_angle)*x+math.cos(reward_angle)*z)
    def reward_part(name, x, y, z, size, rgb, **kw):
        return brick(chest, name, reward_position(x, y, z), size, rgb, yaw=reward_yaw, **kw)
    reward_part('RewardPlinth', 0, .3, 0, (17, .6, 13), ivory, studs=True, collide=True)
    reward_part('ChestBody', 0, 3, 0, (10, 5, 6), wood, studs=True, collide=True)
    reward_part('ChestLid', 0, 5.8, 0, (10.4, 1.3, 6.4), gold, studs=True)
    for x in (-4, 4):
        reward_part('GoldBand', x, 3, 3.05, (.6, 5, .18), gold)
    reward_part('ChestLatch', 0, 3.5, 3.17, (1.1, 1.5, .35), gold)
    for x in (-6, 6):
        reward_part('RewardSignPost', x, 5, -1.3, (.45, 10, .45), wood)
    plaque(chest, 'RewardTitle', 'DAILY REWARDS', reward_position(0, 9.2, -1), (17, 2.5, .18),
           title=True, yaw=reward_yaw, bg=ink, fg=ivory)
    # Keep the guide beside the plinth instead of sinking feet into its top.
    fern_x, _, fern_z = reward_position(11.2, 0, 5)
    npc('FERN', 'Quests', fern_x, fern_z, reward_yaw, (99, 157, 91))

    # UI controller populates these exact labels using the real weekly snapshot.
    board = item('Model', 'WeeklyBoard', lobby)
    for x in (-59, -31):
        brick(board, 'BoardLeg', (x, 72.4, 110), (1.6, 16.8, 2), wood, collide=True)
    brick(board, 'BoardFrame', (-45, 78, 110), (32, 21, 2.1), gold, studs=True, collide=True)
    face = brick(board, 'BoardFace', (-45, 78, 111.1), (29.8, 18.8, .18), ink)
    gui = item('SurfaceGui', 'WeeklyDisplay', face)
    scalar(gui, 'token', 'Face', 2)
    scalar(gui, 'bool', 'AlwaysOnTop', False)
    scalar(gui, 'float', 'LightInfluence', 0)
    scalar(gui, 'float', 'MaxDistance', 300)
    canvas = ET.SubElement(gui.find('Properties'), 'Vector2', {'name':'CanvasSize'})
    ET.SubElement(canvas, 'X').text = '960'; ET.SubElement(canvas, 'Y').text = '600'
    def boardtext(name, text, y, h, size, rgb=ivory, title=False):
        label = item('TextLabel', name, gui)
        scalar(label, 'string', 'Text', text)
        scalar(label, 'float', 'BackgroundTransparency', 1)
        scalar(label, 'float', 'TextSize', size)
        scalar(label, 'token', 'Font', 26 if title else 17)
        scalar(label, 'token', 'TextXAlignment', 0)
        from world import color
        color(label, 'TextColor3', rgb)
        for key, vals in [('Position', (0, 44, 0, y)), ('Size', (1, -88, 0, h))]:
            node = ET.SubElement(label.find('Properties'), 'UDim2', {'name':key})
            for axis, val in zip(('XS', 'XO', 'YS', 'YO'), vals):
                ET.SubElement(node, axis).text = str(val)
        return label
    boardtext('Header', 'THIS WEEK', 18, 70, 50, title=True)
    boardtext('ScopeLabel', 'Weekly race points', 88, 42, 27, gold)
    for n in range(5):
        boardtext('Row'+str(n+1).zfill(2), 'Loading rankings...' if n == 0 else '', 155+n*69, 57, 32)
    boardtext('Footer', 'Talk to Ace to view the full board', 528, 42, 25, gold)
    npc('ACE', 'Leaderboard', -40, 124, 8, (190, 144, 65))

    plaque(decor, 'Wordmark', 'DASHER', (0, 72, 230.9), (23, 4, .18),
           title=True, yaw=180, bg=ink, fg=ivory)
    for x in (-29, 29):
        brick(decor, 'BenchSeat', (x, 65.7, 188), (8, .65, 3), wood, studs=True, collide=True)
        for dx in (-2.8, 2.8):
            brick(decor, 'BenchFoot', (x+dx, 64.8, 188), (.7, 1.6, 2.8), ink)
    for name, pos in [('CameraStart', (104, 126, 248)), ('CameraEnd', (24, 88, 212)),
                      ('CameraLookAt', (0, 69, 151))]:
        part(lobby, name, pos, (1, 1, 1), ivory, transparency=1)
    return lobby
