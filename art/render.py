"""Blender source for the riders. Render into a scratch directory, then run pack.py."""
from math import cos, sin, pi, sqrt, radians
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Vector

TAU = 2 * pi
V = Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
devices = bpy.context.preferences.addons['cycles'].preferences
try:
    devices.compute_device_type = 'OPTIX'
    devices.refresh_devices()
    if any(d.type == 'OPTIX' for d in devices.devices):
        for device in devices.devices:
            device.use = device.type == 'OPTIX'
        scene.cycles.device = 'GPU'
except TypeError:
    pass
scene.cycles.samples = 12
scene.cycles.max_bounces = 4
scene.cycles.diffuse_bounces = 2
scene.cycles.glossy_bounces = 2
scene.cycles.use_denoising = True
scene.cycles.denoiser = 'OPENIMAGEDENOISE'
scene.cycles.use_adaptive_sampling = False
scene.render.film_transparent = True
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'
scene.render.resolution_percentage = 100
scene.render.use_persistent_data = True
scene.view_settings.view_transform = 'Khronos PBR Neutral'
scene.view_settings.exposure = -.4


def rgb(color):
    return [((int(color[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4)] + [1]


def paint(name, color, rough=.42, metal=0, plush=False, glow=0):
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    nodes = material.node_tree.nodes
    links = material.node_tree.links
    shader = nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = rgb(color)
    shader.inputs['Roughness'].default_value = rough
    shader.inputs['Metallic'].default_value = metal
    if glow:
        shader.inputs['Emission Color'].default_value = rgb(color)
        shader.inputs['Emission Strength'].default_value = glow
    if plush:
        shader.inputs['Sheen Weight'].default_value = .19
        shader.inputs['Sheen Tint'].default_value = rgb('ffe3a0')
        tex = nodes.new('ShaderNodeTexCoord')
        noise = nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value = 115
        noise.inputs['Detail'].default_value = 2.5
        links.new(tex.outputs['Object'],noise.inputs['Vector'])
        bump = nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value = .27
        bump.inputs['Distance'].default_value = .009
        links.new(noise.outputs['Fac'],bump.inputs['Height'])
        links.new(bump.outputs['Normal'],shader.inputs['Normal'])
    return material


rubber = paint('Charcoal rubber','252839',.63)
leather = paint('Chestnut leather','6b3323',.47)
chrome = paint('Polished steel','dfeef5',.21,.78)
steel = paint('Satin steel','8694a2',.34,.6)
ivory = paint('Warm enamel','fff1d2')
white = paint('White','fffdf5',.29)
pupil = paint('Dark eyes','21121b',.18)
glint = paint('Eye highlights','fffdf9',.25,glow=.54)
green = paint('Emerald','20b34a',.33)
horn = paint('Horn','523e39',.48)
hoof = paint('Hooves','51312a',.5)
nose = paint('Chocolate','812012',.55)
smile = paint('Smile','421d1d',.6)
pink = paint('Muzzle','dba8b9',.57)
nostril = paint('Nostril','77404e',.64)
lip = paint('Lower lip','c690a5',.57)
fingers = paint('Hands','c592a3',.54)
claw = paint('Cloven hoof','755163',.56)
ear = paint('Ear','f99d68',.64)
amber = paint('Amber','ff8b15',.3,glow=.3)
gold = [paint('Honey','c88a32',.72,plush=True),paint('Mango','ffca03',.67,plush=True),
        paint('Buttercup','ffd117',.67,plush=True)]
enamel = [paint('Sky blue','1684ee',.25,.14),paint('Tomato','f43826',.25,.12),
          paint('Mint','04b693',.25,.12)]


def add_object(name, data, parent=None, pos=(0,0,0)):
    obj = bpy.data.objects.new(name,data)
    scene.collection.objects.link(obj)
    obj.parent = parent
    obj.location = pos
    return obj


def surface(name, vertices, faces, mat, parent=None, pos=(0,0,0)):
    geo = bpy.data.meshes.new(name)
    geo.from_pydata(vertices,[],faces)
    geo.materials.append(mat)
    for face in geo.polygons:
        face.use_smooth = True
    return add_object(name,geo,parent,pos)


def rings(name, rows, mat, parent, close=False):
    n = len(rows[0])
    faces = []
    for j in range(len(rows) if close else len(rows)-1):
        base, top = j*n, ((j+1)%len(rows))*n
        for i in range(n):
            nxt = (i+1)%n
            faces.append((base+i,base+nxt,top+nxt,top+i))
    if not close:
        faces.extend([tuple(reversed(range(n))),tuple(range((len(rows)-1)*n,len(rows)*n))])
    return surface(name,[v for row in rows for v in row],faces,mat,parent)


def ball(parent, mat, pos, size, rot=(0,0,0), n=32):
    if isinstance(size,(float,int)):
        size = (size,)*3
    key = mat.name + '-' + str(n)
    geo = bpy.data.meshes.get(key)
    if geo:
        obj = add_object(key,geo,parent)
    else:
        rows = []
        for j in range(n//2+1):
            a = (j/(n//2)-.5)*(pi-.0002)
            rows.append([(cos(a)*cos(i*TAU/n),cos(a)*sin(i*TAU/n),sin(a)) for i in range(n)])
        obj = rings(key,rows,mat,parent)
    obj.location = pos
    obj.scale = size
    obj.rotation_euler = rot
    return obj


def smooth(values, steps=5):
    points = [V(p) for p in values]
    padded = [points[0]] + points + [points[-1]]
    out = []
    for i in range(len(points)-1):
        a,b,c,d = padded[i:i+4]
        for j in range(steps):
            t = j/steps
            out.append(b + .5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a))))
    return out + [points[-1]]


def tube(parent, mat, path, radius=None, n=16, steps=1):
    sections = [(*p,radius) for p in path] if radius else path
    profile = smooth(sections,steps)
    points = [V(p[:3]) for p in profile]
    rows = []
    tangent = (points[1]-points[0]).normalized()
    u = tangent.orthogonal().normalized()
    for i, p in enumerate(points):
        tangent = (points[min(i+1,len(points)-1)]-points[max(0,i-1)]).normalized()
        v = tangent.cross(u).normalized()
        u = v.cross(tangent).normalized()
        r = max(.0001,profile[i][3])
        rows.append([p+r*(cos(TAU*k/n)*u+sin(TAU*k/n)*v) for k in range(n)])
    return rings('Tube',rows,mat,parent)


def rod(parent, mat, a, b, r, n=16):
    return tube(parent,mat,[a,b],r,n)


def hoop(parent, mat, center, radius, thickness, start=0, end=TAU, count=96):
    closed = end-start == TAU
    rows = []
    for i in range(count if closed else count+1):
        a = start + (end-start)*i/count
        normal = V((cos(a),0,sin(a)))
        rows.append([V(center)+(radius+thickness*cos(j*TAU/16))*normal+
                     V((0,thickness*sin(j*TAU/16),0)) for j in range(16)])
    return rings('Rim',rows,mat,parent,closed)


def pear(parent, mat, profile, n=64, belly=None):
    rows = []
    shades = []
    for z, x, length, width in smooth(profile,14 if belly else 6):
        rows.append([(x+length*cos(i*TAU/n),width*sin(i*TAU/n),z) for i in range(n)])
        if belly:
            center, radius, angle, color = belly
            for i in range(n):
                theta = (i*TAU/n + .255 + pi) % TAU - pi
                d = (theta/angle)**2 + ((z-center)/radius)**2
                shades.append(max(0,min(1,(1.04-d)*5.5)))
    obj = rings('Plush',rows,mat,parent)
    if belly:
        material = mat.copy()
        nodes = material.node_tree.nodes
        links = material.node_tree.links
        obj.data.materials[0] = material
        blend = nodes.new('ShaderNodeMixRGB')
        blend.inputs[1].default_value = nodes['Principled BSDF'].inputs['Base Color'].default_value
        blend.inputs[2].default_value = rgb(color)
        values = obj.data.attributes.new('bib','FLOAT','POINT')
        values.data.foreach_set('value',shades)
        attr = nodes.new('ShaderNodeAttribute')
        attr.attribute_name = 'bib'
        links.new(attr.outputs['Fac'],blend.inputs[0])
        links.new(blend.outputs[0],nodes['Principled BSDF'].inputs['Base Color'])
    return obj


def fuzz(obj, count):
    """Short tapered fibers combed down the cheeks and along the coat."""
    geo = obj.data
    geo.calc_loop_triangles()
    triangles = np.array([tri.vertices[:] for tri in geo.loop_triangles])
    vertices = np.array([v.co[:] for v in geo.vertices])
    normals = np.array([v.normal[:] for v in geo.vertices])
    areas = np.array([tri.area for tri in geo.loop_triangles])
    rng = np.random.default_rng(251)
    faces = triangles[rng.choice(len(triangles),size=count,p=areas/areas.sum())]
    weights = rng.dirichlet([1,1,1],count)[:,:,None]
    roots = (vertices[faces]*weights).sum(axis=1)
    normal = (normals[faces]*weights).sum(axis=1)
    tangent = np.cross(normal,rng.normal(size=(count,3)))
    tangent /= np.maximum(np.linalg.norm(tangent,axis=1,keepdims=True),.001)
    half = tangent * .0029
    base = roots - normal*.003
    ends = roots + normal*rng.uniform(.009,.021,(count,1)) + tangent*.012 - [0,0,.011]
    points = np.stack((base-half,base+half,ends),axis=1).reshape(-1,3)
    fiber = surface('Fuzz',points.tolist(),np.arange(count*3).reshape(-1,3).tolist(),gold[0],obj)
    fiber.visible_shadow = False


def group(parent, pos=(0,0,0)):
    return add_object('Pivot',None,parent,pos)


def look_at(obj, point):
    obj.rotation_euler = (V(point)-obj.location).to_track_quat('-Z','Y').to_euler()


def setup_lights():
    world = bpy.data.worlds.new('Sky')
    world.use_nodes = True
    world.node_tree.nodes['Background'].inputs['Color'].default_value = (.76,.86,1,1)
    world.node_tree.nodes['Background'].inputs['Strength'].default_value = .54
    scene.world = world
    for pos, power, size, color in [
            ((-3,-4,7.8),670,4.2,'ffedcf'),((4,-2,5),185,3.5,'fff5ed'),
            ((-1,4,6.2),780,3,'fff1cb'),((3,-1,-1.5),68,4,'ffd4b0')]:
        light = bpy.data.lights.new('Softbox','AREA')
        light.energy = power
        light.shape = 'DISK'
        light.size = size
        light.color = rgb(color)[:3]
        obj = add_object('Softbox',light,pos=pos)
        look_at(obj,(0,0,2))
    data = bpy.data.cameras.new('Camera')
    data.type = 'ORTHO'
    scene.camera = add_object('Camera',data)


def camera(target, angle, pitch, height, width, pixels):
    az, el = radians(angle), radians(pitch)
    scene.camera.location = V(target)+15*V((sin(az)*cos(el),-cos(az)*cos(el),sin(el)))
    look_at(scene.camera,target)
    scene.camera.data.ortho_scale = height * max(1,width/pixels)
    scene.render.resolution_x = width
    scene.render.resolution_y = pixels


def head_model(parent, rider):
    fur = gold[rider]
    head = group(parent,(-.085,0,2.88))
    if rider == 0:
        head.location = (-.061,0,3.02)
        head.scale = (.857,.831,.842)
        skull = pear(head,fur,[(-.635,.07,.01,.01),(-.587,.086,.295,.348),
                      (-.420,.061,.484,.485),(-.225,.025,.553,.561),
                      (.073,0,.599,.636),(.29,-.045,.574,.637),(.49,-.071,.461,.517),
                      (.618,-.073,.298,.352),(.68,-.064,.01,.01)])
        fuzz(skull,65000)
        for s in (-1,1):
            tube(head,horn,[(-.14,s*.426,.365,.139),(-.152,s*.59,.481,.119),
                            (-.128,s*.734,.663,.083),(-.101,s*.809,.818,.043),
                            (-.092,s*.797,.89,.002)],n=32,steps=6)
            petal = group(head,(-.05,s*.532,.103))
            petal.rotation_euler.x = s*.41
            tube(petal,fur,[(0,0,0,.118),(-.014,s*.139,0,.155),
                             (-.032,s*.301,.012,.111),(-.046,s*.481,.065,.002)],n=28,steps=6)
            ball(petal,ear,(.085,s*.229,.01),(.047,.182,.089),(s*.108,0,0))

            eye = group(head,(.532,s*.246,.122))
            eye.rotation_euler.z = s*.384
            ball(eye,white,(.004,0,0),(.045,.134,.044))
            ball(eye,pupil,(.041,-.013,.006),(.023,.06,.038))
            ball(eye,glint,(.064,-.031,.007),.007,n=12)
            ball(eye,fur,(.002,0,.082),(.05,.162,.061),(-s*.025,0,0))
            tube(eye,smile,[(.002,-.146,.001,.002),(.046,-.067,.029,.009),
                            (.052,.054,.031,.009),(.008,.148,.004,.001)],steps=5)
            tube(eye,horn,[(-.029,-.179,.178,.007),(-.006,-.088,.198,.024),
                           (-.017,.047,.207,.021),(-.062,.171,.172,.005)],steps=6)
        pear(head,pink,[(-.567,.502,.01,.01),(-.532,.51,.145,.211),
                        (-.414,.547,.19,.318),(-.284,.559,.207,.348),
                        (-.141,.559,.197,.288),(-.042,.542,.137,.174),
                        (-.025,.521,.011,.011)])
        ball(head,lip,(.645,0,-.369),(.132,.314,.123),n=48)
        for s in (-1,1):
            wing = group(head,(.717,.112*s,-.146))
            wing.rotation_euler = (s*.272,-.461,s*.298)
            ball(wing,pink,(0,0,0),(.075,.102,.072))
            ball(wing,nostril,(.068,0,-.004),(.014,.052,.028))
            tube(head,pink,[(.695,s*.263,-.255,.025),(.737,s*.164,-.245,.047),
                            (.756,s*.086,-.251,.048),(.748,0,-.263,.045)],steps=5)
        tube(head,smile,[(.627,-.322,-.294,.004),(.744,-.216,-.292,.011),
                         (.784,0,-.301,.015),(.744,.216,-.292,.011),(.627,.322,-.294,.004)],steps=7)
    elif rider == 1:
        head.location.z = 2.862
        pear(head,fur,[(-.657,.363,.012,.01),(-.59,.333,.32,.277),
                       (-.437,.269,.552,.421),(-.266,.237,.628,.48),
                       (.065,.007,.515,.463),(.297,-.054,.418,.427),
                       (.419,-.105,.292,.277),(.47,-.106,.002,.002)])
        for s in (-1,1):
            a = group(head,(-.118,s*.265,.26))
            a.rotation_euler.x = -s*(.526 if s<0 else .283)
            tube(a,fur,[(0,0,-.077,.14),(-.016,0,.164,.145),(-.043,0,.421,.181),
                        (-.051,0,.594,.173),(-.055,0,.684,.14),(-.057,0,.745,.079),
                        (-.057,0,.765,.001)],n=32,steps=6)
            ball(head,white,(.437,.198*s,.083),(.071,.093,.111))
            ball(head,pupil,(.492,.197*s,.083),(.045,.06,.074))
            ball(head,glint,(.532,.197*s-.013,.106),.018,n=16)
        ball(head,nose,(.85,0,-.241),(.125,.197,.184),n=48)
    else:
        for s in (-1,1):
            eye = group(head,(.43,s*.272,.014))
            eye.rotation_euler.z = s*.508
            ball(eye,green,(0,0,0),(.058,.125,.13))
            ball(eye,pupil,(.042,0,0),(.034,.069,.071))
            ball(eye,glint,(.072,-.019,.018),.011,n=16)
        tube(head,smile,[(.494,-.175,-.132,.003),(.518,-.103,-.142,.011),
                         (.531,0,-.149,.012),(.518,.103,-.142,.011),(.494,.175,-.132,.003)],steps=6)
    return head


def bicycle(parent, index):
    color = enamel[index]
    spinners = []
    for s in (-1,1):
        center = (.98*s,0,.59)
        spin = group(parent,center)
        spinners.append(spin)
        hoop(parent,rubber,center,.52,.071)
        for side in (-1,1):
            hoop(parent,ivory,(center[0],side*.047,.59),.481,.019)
        hoop(parent,chrome,center,.452,.023)
        rod(parent,chrome,(center[0],-.107,.59),(center[0],.107,.59),.067,24)
        for j in range(16):
            a = TAU*j/16
            rod(spin,steel,(0,(-1)**j*.054,0),(.452*cos(a),0,.452*sin(a)),.0065,8)
        for k in (-1,1):
            ball(spin,amber,(k*.356,0,0),(.056,.013,.024),n=16)
        a1,a2 = (.78,2.47) if s==1 else (.47,3.35)
        hoop(parent,color,center,.617,.034,a1,a2,48)
        for side in (-1,1):
            y = side*.096
            axle = (center[0],y,.59)
            if s == 1:
                tube(parent,color,[axle,(.88,y,.78),(.786,y,1.11),(.74,0,1.24)],.036,steps=4)
            else:
                rod(parent,color,axle,(-.425,0,1.24),.029)
                rod(parent,color,axle,(-.096,y,.692),.031)
            ball(parent,chrome,axle,(.052,.034,.052),n=16)
    rod(parent,color,(-.096,0,.692),(-.422,0,1.307),.057)
    rod(parent,chrome,(-.422,0,1.295),(-.491,0,1.427),.041)
    ball(parent,leather,(-.459,0,1.42),(.292,.22,.081))
    rod(parent,color,(.739,0,1.205),(.66,0,1.536),.065)
    rod(parent,color,(-.096,0,.692),(.727,0,1.25),.065)
    tube(parent,color,[(-.325,0,1.102),(.035,0,1.112),(.432,0,1.292),(.69,0,1.46)],.045,steps=5)
    rod(parent,chrome,(.662,0,1.49),(.603,0,1.774),.039)
    rod(parent,chrome,(.603,0,1.774),(.77,0,1.841),.036)
    tube(parent,chrome,[(.628,-.506,1.885),(.727,-.34,1.899),(.773,-.192,1.858),
                        (.775,0,1.84),(.773,.192,1.858),(.727,.34,1.899),(.628,.506,1.885)],.029,steps=4)
    for side in (-1,1):
        rod(parent,leather,(.715,side*.347,1.9),(.57,side*.595,1.871),.053)
        ball(parent,leather,(.57,side*.595,1.871),.053,n=16)
    ball(parent,chrome,(.752,.255,1.928),(.071,.067,.055))
    rod(parent,steel,(.68,0,1.438),(.85,0,1.488),.03)
    ball(parent,color,(.849,0,1.5),(.14,.116,.116))
    rod(parent,chrome,(.913,0,1.5),(.956,0,1.5),.107,32)
    ball(parent,ivory,(.958,0,1.50),(.03,.094,.094))
    for sign in (-1,1):
        rod(parent,rubber,(-.98,-.115,.59+sign*.075),(-.096,-.115,.692+sign*.149),.014)
    rod(parent,color,(-.096,-.147,.692),(-.096,-.107,.692),.177,48)
    rod(parent,ivory,(-.096,-.155,.692),(-.096,-.148,.692),.121,48)
    hoop(parent,chrome,(-.096,-.151,.692),.17,.013,count=52)
    return spinners


def torso_model(root, index):
    fur = gold[index]
    body = group(root)
    if index == 2:
        pear(body,fur,[(1.303,-.286,.009,.01),(1.36,-.19,.388,.41),
                       (1.502,-.14,.629,.579),(1.731,-.15,.785,.718),
                       (1.996,-.166,.832,.765),(2.246,-.17,.748,.715),
                       (2.569,-.127,.589,.592),(2.82,-.085,.524,.53),
                       (3.046,-.085,.477,.49),(3.203,-.085,.356,.376),
                       (3.299,-.085,.206,.211),(3.336,-.085,.003,.003)],
             n=100,belly=(1.857,.60,1.12,'ffebc8'))
    elif index == 1:
        pear(body,fur,[(1.393,-.372,.012,.008),(1.449,-.28,.401,.353),
                       (1.63,-.226,.627,.564),(1.89,-.225,.704,.615),
                       (2.112,-.219,.638,.581),(2.406,-.215,.495,.466),
                       (2.69,-.187,.411,.403),(2.84,-.173,.339,.34),(2.92,-.16,.018,.01)],
             n=100,belly=(1.918,.547,1.047,'ffe498'))
        tube(body,fur,[(-.704,0,1.737,.177),(-.934,0,1.689,.139),
                       (-1.186,0,1.824,.091),(-1.295,0,1.979,.009)],n=28,steps=6)
    else:
        coat = pear(body,fur,[(1.415,-.394,.008,.008),(1.466,-.393,.271,.299),
                              (1.648,-.357,.459,.422),(1.921,-.327,.52,.452),
                              (2.25,-.26,.477,.419),(2.548,-.219,.419,.4),
                              (2.707,-.197,.344,.327),(2.848,-.158,.225,.241),
                              (2.903,-.185,.018,.018)])
        fuzz(coat,47000)
        tube(body,fur,[(-.714,0,1.83),(-.932,0,1.845),(-1.07,0,1.699),(-1.092,0,1.54)],.039,steps=4)
        ball(body,hoof,(-1.098,0,1.513),(.069,.06,.103))
    return body


def limbs(root,index,phase,bounce):
    fur = gold[index]
    hands = [fingers,fur,hoof][index]
    for side in (-1,1):
        shoulder = (-.206,side*[.305,.342,.46][index],[2.435,2.34,2.31][index]+bounce)
        girth = [.158,.164,.173][index]
        wrist = (.551,side*.466,1.966)
        elbow = [.454,.576,.679][index]
        tube(root,fur,[(*shoulder,girth),(-.073,side*elbow,2.283+bounce,girth*.95),
                       (.185,side*(elbow+.027),2.068+bounce,girth*.91),
                       (.428,side*(elbow+.503)*.5,1.992,girth*.83),(*wrist,girth*.716)],n=28,steps=6)
        ball(root,fur,shoulder,girth)
        ball(root,hands,(.605,side*.468,1.941),(.151,.135,.128),(0,.24,0))
        for k in (-1,0,1):
            ball(root,hands,(.682+.033*k,side*(.475-.063*k),1.909),
                 (.091,.057,.097),(side*.17,-.218,side*.413),n=20)
        turn = phase + (pi if side>0 else 0)
        pedal = V((-.096+.286*cos(turn),side*.33,.692-.286*sin(turn)))
        rod(root,chrome,(-.096,side*.182,.692),(pedal.x,side*.182,pedal.z),.035)
        rod(root,steel,(pedal.x,side*.177,pedal.z),(pedal.x,side*.47,pedal.z),.023)
        ball(root,rubber,pedal,(.155,.137,.038),n=20)
        ball(root,amber,pedal+V((0,side*.122,0)),(.079,.014,.016),n=12)
        hip = V((-.405,side*[.297,.39,.461][index],1.679+bounce))
        ankle = pedal+V((-.052,side*.056,.168))
        axis = ankle-hip
        length = axis.length
        orthogonal = V((-axis.z,0,axis.x)).normalized()
        knee = hip+.525*axis + orthogonal*sqrt(max(.016,.61**2-(length*.5)**2))
        knee.y = side*[.416,.533,.592][index]
        thigh = [.196,.239,.204][index]
        tube(root,fur,[(*hip.lerp(knee,-.24),.11),(*hip,thigh*.92),
                       (*hip.lerp(knee,.45),thigh),(*knee,thigh*.858),
                       (*knee.lerp(ankle,.52),thigh*.704),(*ankle,.104)],n=28,steps=6)
        foot = fingers if not index else fur
        ball(root,foot,ankle+V((.058,0,-.016)),(.199,.151,.128),(0,.09*sin(turn),0))
        if not index:
            for k in (-1,1):
                ball(root,claw,ankle+V((.179,.069*k,-.047)),(.103,.068,.089),(0,.198,0))
        elif index == 2:
            for k in (-1,0,1):
                ball(root,hoof,ankle+V((.22-.027*abs(k),.072*k,-.056)),(.059,.043,.04))


def clear_parts(parent):
    parts = list(parent.children_recursive)
    meshes = {p.data for p in parts if p.type == 'MESH'}
    bpy.data.batch_remove(parts)
    bpy.data.batch_remove([mesh for mesh in meshes if not mesh.users])


def shoot(path):
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def render_rider(index, folder, frames, preview):
    root = group(None)
    body = torso_model(root,index)
    head = head_model(body,index)
    wheels = bicycle(root,index)
    moving = group(root)
    for f in range(0,frames,8 if preview else 1):
        phase = TAU*f/frames
        bounce = .022*sin(2*phase)
        body.location.z = bounce
        tilt = [-.103,.058,0][index]
        yaw = [-34,-30,-34][index]
        head.rotation_euler = (.017*cos(phase),tilt+.022*sin(phase*2),radians(yaw)+.049*cos(phase))
        for wheel in wheels:
            wheel.rotation_euler.y = phase * 1.5
        clear_parts(moving)
        limbs(moving,index,phase,bounce)
        camera((0,0,1.96),34,9,4.24,576,832)
        shoot(folder / f'{index}-{f:02d}.png')
    for part in root.children_recursive:
        part.hide_render = part.type == 'MESH' and part not in head.children_recursive
    head.rotation_euler = (0,0,radians(-73))
    if index == 2:
        ball(head,gold[2],(0,0,-.057),(.524,.524,.524),n=64)
    camera((-.085,0,[3.109,3,2.815][index]),17,3,[1.75,1.825,1.12][index],288,288)
    shoot(folder / f'face-{index}.png')
    clear_parts(root)


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--')+1:]
    folder = Path(args[0]).resolve()
    folder.mkdir(parents=True,exist_ok=True)
    setup_lights()
    for index in range(3):
        render_rider(index,folder,8 if '--preview' in args else 32,'--preview' in args)
