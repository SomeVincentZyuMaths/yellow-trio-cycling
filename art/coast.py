"""Scenery for the coastal route. Run in Blender with a scratch output folder after --."""
from pathlib import Path
from math import cos, sin, pi
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render import (setup_lights, camera, paint, ball, group, rod, tube, rings,
                    surface, shoot, clear_parts, scene, TAU, ivory, white, chrome, V)

folder = Path(sys.argv[sys.argv.index('--')+1]).resolve()
folder.mkdir(parents=True,exist_ok=True)
setup_lights()
scene.cycles.samples = 16
rng = Random(110)
rand = rng.uniform
choose = rng.choice
red = paint('Vermilion','f94133')
roof = paint('Brick','ff7140')
wood = paint('Wood','995a37')
slate = paint('Slate','215075')
aqua = paint('Glass','53ceeb',.28)
ocher = paint('Ochre','ffbe39')
rock = [paint('Rock',c,.8) for c in ['9ca8a7','a5b6af','c7c0a8','dacfad','899d9a']]
leaves = [paint('Foliage',c,.8) for c in ['53b758','87cf45','9bdb40','329860','4ebf78','9bd638']]
petals = [white,white,ocher,paint('Coral','ff7566')]
cloud = paint('Cloud','f8fbff',.93,glow=.32)


def stack(parent,mat,pos,profile):
    rows = [[(r*cos(i*TAU/48),r*sin(i*TAU/48),z) for i in range(48)] for z,r in profile]
    shape = rings('Round',rows,mat,parent)
    shape.location = pos
    return shape


def block(parent,mat,pos,dims,rounding=.025):
    verts = [(x*dims[0]/2,y*dims[1]/2,z*dims[2]/2)
             for z in (-1,1) for y in (-1,1) for x in (-1,1)]
    obj = surface('House',verts,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],mat,parent,pos)
    bevel = obj.modifiers.new('Rounded corners','BEVEL')
    bevel.width = rounding
    bevel.segments = 3
    bevel.harden_normals = True
    obj.modifiers.new('Normals','WEIGHTED_NORMAL')
    return obj


def lighthouse(parent):
    tower = group(parent,(.29,0,.48))
    tower.rotation_euler.z = -.23
    stack(tower,ivory,(0,0,0),[(0,.35),(.05,.36),(.15,.328),(1.525,.214),(1.56,.272)])
    for z in (.415,1.058):
        r = .328-(z-.15)*.083
        stack(tower,red,(0,0,z),[(0,r+.006),(.306,r-.019)])
    for z in (.354,1.024,1.48):
        block(tower,slate,(0,-.328+(z-.15)*.083,z),(.085,.035,.152),.016)
    stack(tower,slate,(0,0,1.55),[(0,.286),(.06,.338),(.105,.335),(.125,.282)])
    stack(tower,aqua,(0,0,1.67),[(0,.209),(.3,.209)])
    for j in range(12):
        a = j*TAU/12
        x,y = cos(a),sin(a)
        if j%2==0:
            rod(tower,slate,(.21*x,.21*y,1.65),(.21*x,.21*y,1.973),.014)
        rod(tower,slate,(.313*x,.313*y,1.63),(.313*x,.313*y,1.785),.01)
    stack(tower,slate,(0,0,1.768),[(0,.316),(.024,.316),(.024,.302),(.001,.302)])
    stack(tower,red,(0,0,1.951),[(0,.259),(.042,.298),(.075,.29),(.251,.032)])
    ball(tower,slate,(0,0,2.203),.049)
    rod(tower,slate,(0,0,2.202),(0,0,2.35),.014)


def house(parent,pos,size):
    home = group(parent,pos)
    home.rotation_euler.z = rand(-.61,.64)
    home.scale = (size,)*3
    block(home,choose([ivory,white,ivory]),(0,0,.29),(.73,.64,.58))
    for side in (-1,1):
        block(home,roof,(side*.202,0,.681),(.518,.759,.094)).rotation_euler.y = side*.611
        block(home,slate,(side*.183,-.326,.327),(.122,.035,.165))
    block(home,ivory,(0,0,.577),(.376,.636,.376)).rotation_euler.y = .7854
    block(home,slate,(.368,0,.213),(.05,.152,.385))
    block(home,ivory,(.213,.123,.772),(.123,.143,.275))


def tree(parent,x,y,z,h):
    rod(parent,wood,(x,y,z),(x,y,z+h*.8),h*.046)
    ball(parent,choose(leaves),(x,y,z+h*.604),(h*.211,h*.213,h*.421),(0,rand(-.16,.16),0))


def island(village):
    root = group(None)
    width = 3.55 if village else 2.09
    height = .83 if village else .51
    ball(root,leaves[0],(0,0,-.137),(width,.95,height+.156),n=64)
    if village:
        ball(root,leaves[4],(-.85,.66,-.027),(1.65,.735,1.08),n=48)
        for x,y,z,s in [(-1.35,.37,.938,.61),(-.6,.454,.936,.69),(-.905,-.12,.77,.701),
                        (.036,-.237,.794,.77),(.788,-.255,.776,.55),(1.294,-.064,.675,.66),
                        (-1.809,-.279,.574,.79),(1.942,-.149,.562,.525),(2.401,.022,.47,.487)]:
            house(root,(x,y,z),s)
    else:
        lighthouse(root)
        house(root,(-.461,-.07,.423),.574)
    for j in range(17 if village else 6):
        x = rand(-.86,.86)*width
        if not village and -.826<x<.76:
            continue
        z = height*(1-(x/width)**2)**.5-.05
        tree(root,x,rand(-.25,.25),z,rand(.41,.83))
    for j in range(59 if village else 27):
        f = rand(-.966,.966)
        x = f*width
        z = height*(1-f*f)**.5*rand(.4,.81)
        r = rand(.112,.314)
        ball(root,choose(leaves),(x,-.584,z),(r,r*.88,r*.819),n=20)
    for j in range(35):
        f = (j/34)*2-1
        r = rand(.115,.292)
        ball(root,choose(rock),(width*f,-.843,rand(-.072,.046)),(r*1.39,r,.128+r*(1-f*f)*.577),
             (0,rand(-.615,.621),0),n=12)
    h = 2.37 if village else 3.054
    camera((0,0,h*.5-.1),3,3,h,1152 if village else 856,336 if village else 512)
    shoot(folder/('village.png' if village else 'beacon.png'))
    clear_parts(root)


def boat():
    root = group(None)
    tube(root,white,[(-.91,0,.252,.006),(-.682,0,.129,.131),(-.2,0,.076,.125),
                     (.54,0,.1,.138),(.783,0,.185,.089),(.871,0,.232,.001)],n=24,steps=7)
    tube(root,slate,[(-.839,-.061,.185),(-.526,-.126,.115),(.493,-.126,.096),(.753,-.061,.182)],.021,steps=4)
    rod(root,wood,(.059,0,.163),(.059,0,1.88),.021)
    for s in (-1,1):
        top = 1.736 if s<0 else 1.494
        verts = []
        faces = []
        for j in range(13):
            for i in range(13):
                f,t = i/12, j/12
                verts.append((.059+s*(.052+.755*f*(1-t*.993)),-.195*sin(f*pi)*(1-t),
                              .315+t*(top-.315)+.074*f*(1-t)))
                k = 13*j+i
                if i and j:
                    faces.append((k-14,k-13,k,k-1))
        sail = surface('Sail',verts,faces,ivory,root)
        sail.data.materials.append(red)
        if s<0:
            for face in sail.data.polygons:
                if face.index//12 in [2,3,8]:
                    face.material_index = 1
        sail.modifiers.new('Cloth','SOLIDIFY').thickness=.015
    surface('Flag',[(.061,0,1.879),(-.331,0,1.796),(.061,0,1.73)],[(0,1,2)],red,root)
    camera((0,0,.951),-7,3,2.04,384,384)
    shoot(folder/'sail.png')
    clear_parts(root)


def cloud_bank(index):
    root = group(None)
    for x,z,r in [(0,.071,1),(-.825,-.127,.712),(.95,-.232,.639),
                  (-1.417,-.361,.414),(1.404,-.385,.399)]:
        scale = r*rand(.788,1.12)
        ball(root,cloud,(x,rand(-.14,.18),z),(scale*1.131,scale,scale*.923),n=48)
    ball(root,cloud,(0,-.084,-.497),(1.857,.689,.406),n=64)
    for j in range(13):
        x = rand(-1.65,1.65)
        size = rand(.182,.47)
        ball(root,cloud,(x,-.535,rand(-.547,-.393)),(size,size,size*.88))
    camera((0,0,.103),0,-5,2.352,800,448)
    shoot(folder/f'cloud-{index}.png')
    clear_parts(root)


def bush(index):
    root = group(None)
    for i in range(38):
        f = rand(-1,1)
        y = rand(-.405,.562)
        z = (1-f*f)*(.424+.403*y)
        r = rand(.195,.423)
        ball(root,choose(leaves),(1.77*f,y,z),(r,r,r*rand(.75,1.155)),n=24)
    for i in range(58):
        f = rand(-1,1)
        r = rand(.086,.169)
        z = (1-f*f)*.38+rand(.014,.286)
        ball(root,choose(leaves),(1.826*f,-.599,z),(r*.589,r*.376,r*1.28),
             (rand(-.669,.679),rand(-1.181,1.133),0),n=16)
    for j in range(11):
        f = rand(-1,1)
        x = f*1.747
        z = (1-f*f)*.386+rand(.07,.382)
        flower = group(root,(x,-.726,z))
        flower.rotation_euler = (rand(-.42,.44),rand(-.691,.73),rand(-.651,.675))
        size = rand(.073,.127)
        mat = choose(petals)
        for k in range(5):
            a = k*TAU/5
            ball(flower,mat,(size*cos(a)*.622,0,size*sin(a)*.622),
                 (size*.566,size*.282,size*.421),(0,-a,0),n=16)
        ball(flower,ocher,(0,-.032,0),size*.397,n=16)
    camera((0,0,.425),0,7,1.469,928,300)
    shoot(folder/f'bush-{index}.png')
    clear_parts(root)


island(False)
island(True)
boat()
for i in range(2):
    cloud_bank(i)
    bush(i)
