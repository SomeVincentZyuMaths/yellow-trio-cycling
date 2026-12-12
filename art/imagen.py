"""Layer the GPT Image rider plate and bake the three sets of articulated legs.

Input: riders.png (2172 x 724) and hutong.png from the image generation step.
The coordinates are local to the source artwork in art/source.
"""
from pathlib import Path
from math import pi, sin, cos, sqrt
import sys

import cv2
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

source = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / 'source'
dest = Path(__file__).resolve().parents[1] / 'assets' / 'imagen'
dest.mkdir(parents=True,exist_ok=True)
plate = Image.open(source / 'riders.png').convert('RGBA')
cv2.setNumThreads(1)


def save(image, name, quality=91):
    image.save(dest / (name + '.webp'),quality=quality,method=4)


def crop_layer(image, polygon, feather=1.1):
    mask = Image.new('L',image.size)
    ImageDraw.Draw(mask).polygon(polygon,fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(feather))
    layer = image.copy()
    layer.putalpha(ImageChops.multiply(image.getchannel('A'),mask))
    return layer


def hutong():
    # Join the two tree trunks at the sides, leaving a continuous curb.
    frame = Image.open(source / 'hutong.png').convert('RGB')
    w,h = frame.size
    span = round(w * .86)
    blend = round(w * .043)
    panorama = frame.crop((0,0,span,h))
    mask = Image.linear_gradient('L').rotate(-90).resize((blend,h))
    panorama.paste(frame.crop((span,0,span+blend,h)),(0,0),mask)
    save(panorama,'hutong',92)


def make_bike():
    image = plate.crop((0,0,724,724))
    cycle = crop_layer(image,[(0,481),(190,480),(194,410),(234,410),(243,428),
                (276,449),(294,457),(296,463),(309,510),(300,562),(313,576),
                (301,596),(307,623),(400,641),(409,607),(398,565),(405,520),
                (464,466),(463,406),(628,407),(724,477),(724,724),(0,724)],.55)
    # Fill the parts of the bicycle frame that were hidden behind the original leg.
    canvas = Image.new('RGBA',(1448,1448))
    d = ImageDraw.Draw(canvas)
    def line(a,b,color,w):
        d.line([tuple(round(2*x) for x in p) for p in (a,b)],fill=color,width=round(w*2))
    for a,b in [((489,446),(320,567)),((501,468),(347,618)),((288,469),(337,622))]:
        line(a,b,'#a5610c',15)
        line(a,b,'#e8970b',13)
        line(a,b,'#f7b916',9)
        line((a[0]-1,a[1]-3),(b[0]-1,b[1]-3),'#ffdd62',2)
    line((277,616),(343,623),'#d89211',13)
    line((277,614),(343,621),'#ffbc0b',9)
    for color,r,thick in [('#8a6c50',35,8),('#e1d7ba',34,4)]:
        d.ellipse((2*(341-r),2*(625-r),2*(341+r),2*(625+r)),outline=color,width=thick*2)
    for i in range(5):
        angle = i * 2*pi/5
        line((341,625),(341+31*cos(angle),625+31*sin(angle)),'#b09c84',6)
    line((192,605),(341,590),'#655039',3)
    cycle.alpha_composite(canvas.resize(cycle.size,Image.Resampling.LANCZOS))
    alpha = np.array(cycle.getchannel('A'))
    yy,xx = np.indices(alpha.shape)
    for hub in (193,562):
        radius = np.hypot(xx-hub,yy-605)
        alpha[(radius<90) & (radius>15) & (alpha<180)] = 0
    cycle.putalpha(Image.fromarray(alpha))
    save(cycle,'bike')
    wheel = crop_layer(image,[(563+110*cos(i*pi/80),605+112*sin(i*pi/80)) for i in range(160)])
    # The fork faces up and left. Mirror the clean lower sector over it.
    rim = wheel.crop((452,493,674,717))
    clean = rim.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    rim.paste(clean.crop((0,0,222,111)),(0,0))
    save(rim.crop((16,17,206,207)),'wheel')


# Hip, knee, ankle and sole in the reference frame, followed by the two cut lines.
riders = [
    ('niulai',0,(278,404),(364,441),(339,555),(355,614),
     [(228,390),(239,369),(296,358),(341,366),(375,382),(399,408),(406,435),
      (402,464),(388,497),(375,528),(370,557),(386,580),(395,603),(392,612),
      (365,612),(333,604),(311,575),(304,550),(307,515),(323,462),(276,446),(244,427)],
     [(219,404),(248,424),(295,444),(350,443),(388,421),(406,375),(459,390)],
     (248,7,502,235)),
    ('feidudu',700,(258,414),(344,444),(320,544),(356,606),
     [(209,391),(246,375),(302,375),(347,389),(376,414),(385,446),(377,477),
      (359,518),(353,538),(381,550),(401,570),(401,596),(389,605),(364,605),
      (329,595),(303,582),(287,560),(294,522),(308,466),(262,455),(226,431)],
     [(190,428),(243,427),(294,450),(335,477),(379,489),(440,490),(466,439),(465,386)],
     (263,7,505,269)),
    ('naiwa',1410,(243,437),(328,470),(305,535),(346,590),
     [(190,409),(250,412),(302,424),(341,435),(364,450),(367,473),(359,500),
      (347,532),(364,538),(384,552),(390,572),(383,585),(356,589),(316,582),
      (282,567),(269,553),(274,522),(287,482),(227,455),(200,435)],
     [(164,422),(234,447),(301,473),(372,493),(424,495),(476,462),(478,399)],
     (238,32,461,230))
]


def leg_sheet(image, joints):
    # Inverse two-bone skinning keeps the foot planted on a circular pedal path.
    hip, knee, ankle, foot = [np.array(p,dtype=np.float32) for p in joints]
    atlas = Image.new('RGBA',(320*8,384*4))
    y,x = np.mgrid[320:704,160:480].astype(np.float32)
    grid = np.stack([x,y],axis=-1)
    pixels = np.array(image)

    def along(p):
        return p/np.linalg.norm(p)

    def transform(a,b,c,d):
        # Map current coordinates back into the painted segment.
        u,v = along(b-a), along(d-c)
        co = u.dot(v)
        si = u[0]*v[1]-u[1]*v[0]
        inverse = np.array([[co,-si],[si,co]],dtype=np.float32)
        return (grid-a)@inverse.T + c

    for f in range(32):
        t = f * 2*pi/32
        pedal = np.array([350+45*cos(t),618+45*sin(t)],dtype=np.float32)
        heel = ankle + pedal - foot
        axis = along(heel-hip)
        length = np.linalg.norm(heel-hip)
        thigh = 109 if hip[0]>260 else 105
        shin = 129 if hip[0]>260 else 117
        projection = (length**2 + thigh**2 - shin**2)/(2*length)
        bend = sqrt(max(250,thigh**2-projection**2))
        joint = hip + axis * projection + np.array([axis[1],-axis[0]]) * bend
        thigh_axis = along(joint-hip)
        calf_axis = along(heel-joint)
        upper = transform(hip,joint,hip,knee)
        lower = transform(heel,joint,ankle,knee)
        # Relax the texture through each joint while leaving the toes rigid.
        upper += (knee-hip - along(knee-hip)*np.linalg.norm(joint-hip))*np.clip(
            ((grid-hip)@thigh_axis)/np.linalg.norm(joint-hip),0,1)[...,None]
        lower += (knee-ankle - along(knee-ankle)*np.linalg.norm(joint-heel))*np.clip(
            ((grid-heel)@(-calf_axis))/np.linalg.norm(joint-heel),0,1)[...,None]
        blend = np.clip(.5+((grid-joint)@along(thigh_axis+calf_axis))/89,0,1)[...,None]
        mapping = upper + (lower-upper)*blend
        toe = np.clip((y-heel[1]+26)/36,0,1)[...,None]
        mapping = mapping*(1-toe) + (grid+foot-pedal)*toe
        frame = cv2.remap(pixels,mapping.astype(np.float32),None,cv2.INTER_LINEAR)
        atlas.paste(Image.fromarray(frame),(f%8*320,f//8*384))
    return atlas


hutong()
make_bike()
for name, offset, hip, knee, ankle, foot, leg, edge, face in riders:
    frame = plate.crop((offset,0,offset+724,724))
    torso = crop_layer(frame,[(50,0),(50,edge[0][1]),*edge,(479,425),(521,425),(680,373),(680,0)])
    # Line up the three original chrome stems with the same yellow bike.
    if name == 'naiwa':
        torso = torso.transform(torso.size,Image.Transform.AFFINE,(1,.021,0,0,1,0),Image.Resampling.BICUBIC)
    save(torso.crop((0,0,724,514)),name)
    save(leg_sheet(crop_layer(frame,leg,2.1),[hip,knee,ankle,foot]),name+'-legs',87)
    head = frame.crop(face)
    head.thumbnail((144,144),Image.Resampling.LANCZOS)
    save(head,name+'-face')
