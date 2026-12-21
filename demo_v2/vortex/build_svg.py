"""Rebuild the diagram for the RV32 default configuration in the Vortex fixture."""
from pathlib import Path
from html import escape

W, H = 1440, 822
ink, line, sub = '#132c41', '#243f55', '#40576b'
ctrl, port = '#785185', '#116b63'
white = '#ffffff'
blue = ('#e1f0fc', '#386d99')
green = ('#e1f4e9', '#39806b')
peach = ('#ffead7', '#af6331')
purple = ('#efeaf8', '#796198')
gray = ('#e8eef4', '#526c80')
gold = ('#fff2d1', '#ad6a17')
out = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Arial, Liberation Sans, sans-serif">
<title>Vortex GPU, RV32 default configuration</title>
<desc>One cluster contains a single socket with split L1 caches and one SIMT core. Four warps of four threads share a single issue path. Both outer caches are bypassed.</desc>
<rect width="100%" height="100%" fill="#ffffff"/>''']
emit = out.append

def group(name):
    emit(f'<g id="{name}">')

def end():
    emit('</g>')

def rect(x, y, w, h, style, r=5, sw=1.55):
    fill, stroke = style
    emit(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

def label(x, y, txt, size=17, bold=True, color=ink, align='middle'):
    emit(f'<text x="{x}" y="{y+size*.34:g}" font-size="{size}" font-weight="{700 if bold else 400}" fill="{color}" text-anchor="{align}">{escape(txt)}</text>')

def note(x, y, txt, size=14.5):
    label(x, y, txt, size, False, sub)

def circle(x, y, r, color):
    emit(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>')

def path(d, color=line, sw=2, dash='', fill='none'):
    dashed = f' stroke-dasharray="{dash}"' if dash else ''
    emit(f'<path d="{d}" fill="{fill}" stroke="{color}" stroke-width="{sw}" stroke-linejoin="round"{dashed}/>')

def arrowhead(x, y, direction, color, length=9):
    a, b = {'R':(1,0), 'L':(-1,0), 'D':(0,1), 'U':(0,-1)}[direction]
    u, v = x-a*length, y-b*length
    t = length*.54
    emit(f'<path d="M{x} {y} L{u-b*t:g} {v+a*t:g} L{u+b*t:g} {v-a*t:g} Z" fill="{color}"/>')

def arrow(x, y, X, Y, both=False, control=False):
    assert x == X or y == Y
    d = 'R' if X>x else 'L' if X<x else 'U' if Y<y else 'D'
    c = ctrl if control else line
    path(f'M{x} {y} L{X} {Y}', c, 1.9 if control else 2.45, '6 4' if control else '')
    arrowhead(X, Y, d, c)
    if both:
        arrowhead(x, y, {'L':'R','R':'L','U':'D','D':'U'}[d], c)

def banks(x, y, w, h, count=4, edge=port, fill='#fafffc'):
    bw = (w-4*(count-1))/count
    for i in range(count):
        a = x+i*(bw+4)
        rect(a,y,bw,h,(fill,edge),1.3,1.1)
        for row in (1,2):
            path(f'M{a} {y+row*h/3:g} h{bw}',edge,.9)

def terminal(x, y, name):
    circle(x,y,12,port)
    label(x,y,name,15,True,white)

def panel(x, w, title, style, tag):
    rect(x,24,w,732,style,10,1.5)
    path(f'M{x} 79 h{w}',style[1],1.3)
    label(x+19,52,title,23,True,ink,'start')
    label(x+w-19,53,tag,15,True,sub,'end')

def zoom(x, y, Y, X, color, fill, gutter):
    # Tint only the white gutter, preserving all panel and socket outlines.
    top = y + (gutter-x)*(32-y)/(X-x)
    bottom = Y + (gutter-x)*(748-Y)/(X-x)
    path(f'M{gutter} {top:g} L{X-1} 32 V748 L{gutter} {bottom:g} Z','none',0,fill=fill)
    for a,b in [(y,32),(Y,748)]:
        path(f'M{x} {a} L{X} {b}',color,1.65,'6 4')
        circle(x,a,3,color)

group('device')
panel(24,260,'Vortex GPU',('#f3f7fb','#96aabe'),'RV32')
rect(45,102,218,68,purple)
label(154,123,'Host Interface',18)
note(154,149,'DCR access and launch')
arrow(154,170,154,224,control=True)
rect(45,224,218,76,peach)
label(154,248,'Kernel Manager',18)
note(154,275,'Thread block dispatch')
arrow(154,300,154,358)
note(214,328,'Launch')
# The device configuration path also reaches the core directly.
path('M65 170 V187 Q65 193 59 193 H42 Q34 193 34 201 V322 Q34 330 42 330 H59 Q65 330 65 336 V358',ctrl,1.9,'6 4')
arrowhead(65,358,'D',ctrl)
rect(45,358,218,100,gold,6,2)
label(154,382,'Compute Cluster',19)
rect(63,404,182,36,(white,'#c39145'),4,1.25)
label(154,422,'1 socket',16)
arrow(154,458,154,529,True)
rect(45,529,218,77,gray)
label(154,554,'Memory Fabric',18)
note(154,581,'L3 cache bypassed')
for x in (94,214):
    arrow(x,606,x,676,True)
note(154,641,'512 b each',14)
rect(45,676,218,58,purple)
label(154,705,'External Memory',18)
end()

group('cluster')
panel(330,318,'Compute Cluster',('#fffaf0','#c6a06c'),'×1')
zoom(263,363,453,330,gold[1],'#fcf2dc',285)
rect(346,98,286,459,(white,'#b8a384'),7,1.4)
label(364,122,'Socket',19,True,ink,'start')
label(616,122,'×1',15,True,sub,'end')
rect(361,147,256,169,blue,5,2)
label(489,171,'SIMT Core',20)
# One row per resident warp and one cell per hardware thread.
for j in range(4):
    y = 196+j*23
    label(390,y+8,'W'+str(j),13.5,True,'#305577')
    for k in range(4):
        rect(409+19*k,y,15,16,('#5287b5' if j==0 else '#f9fcff','#386d99'),2,1.1)
label(544,215,'4 warps',16)
label(544,238,'×',16,True,sub)
label(544,261,'4 threads',16)
for x,name,letter in [(422,'L1 I-Cache','I'),(556,'L1 D-Cache','D')]:
    terminal(x,316,letter)
    arrow(x,328,x,364,True)
    rect(x-61,364,122,100,green)
    label(x,385,name,17)
    note(x,409,'16 KiB, 4-way',14)
    banks(x-44,428,88,22)
    arrow(x,464,x,497,True)
rect(361,497,256,43,gray)
label(489,518,'Socket Interconnect',16.5)
arrow(489,540,489,602,True)
rect(361,602,256,70,gray)
label(489,625,'Cluster Memory Path',17)
note(489,650,'L2 cache bypassed')
arrow(489,672,489,709,True)
rect(393,709,192,34,('#f5f7fa','#7d91a3'),4,1.3)
label(489,726,'GPU memory fabric',16,True,sub)
end()

group('core')
panel(694,722,'SIMT Core',('#f3f8fd','#749cbe'),'1 core   /   4 warps   /   4 threads per warp')
zoom(617,152,311,694,blue[1],'#e8f2fa',649)
group('front-end')
rect(754,102,186,81,peach)
label(847,126,'Warp Scheduler',18)
note(847,154,'PC and thread mask')
arrow(940,142,986,142)
rect(986,102,155,81,blue)
label(1063.5,142,'Fetch',19)
arrow(1141,142,1187,142)
rect(1187,102,181,81,blue)
label(1277.5,142,'Decode',19)
rect(754,216,186,49,peach)
label(847,240,'8 barrier slots',16)
arrow(847,216,847,183,control=True)
arrow(1064,183,1064,216,True)
rect(960,216,196,49,green)
label(1058,230,'L0 I-Cache',16)
note(1058,251,'32 lines',14)
arrow(1156,240,1190,240,True)
terminal(1202,240,'I')
arrow(1278,183,1278,292)
end()

group('issue')
for i in (2,1):
    rect(1187+5*i,302-5*i,181,83,('#d2eadc','#5f927c'),5,1.25)
rect(1187,302,181,83,green)
label(1277.5,322,'Warp Queues',17)
note(1277.5,345,'4 entries per warp',14)
for i in range(4):
    rect(1216+i*32,360,28,13,('#f9fffb',port),1.5,1)
arrow(1187,343,1141,343)
rect(986,302,155,83,peach)
label(1063.5,330,'Scoreboard',17)
note(1063.5,357,'Hazard checks',14.5)
arrow(986,343,940,343)
rect(754,302,186,83,green)
label(847,322,'Operand Collector',17)
note(847,345,'4 GPR banks',14)
banks(792,358,110,16)
arrow(847,385,847,420)
rect(754,420,614,41,gray)
label(1061,440,'Single-Issue Dispatch',17.5)
end()

group('execute')
for x,name,detail in [(754,'ALU','Branch and vote'),(910,'SFU','Warp control, CSR'),(1066,'FPU','FP32 arithmetic'),(1222,'LSU','Load and store')]:
    cx = x+73
    arrow(cx,461,cx,494)
    rect(x,494,146,87,blue)
    label(cx,513,name,18)
    note(cx,536,detail,14)
    for j in range(4):
        rect(cx-54+28*j,551,24,16,('#f9fcff','#386d99'),2,1.2)
        path(f'M{cx-49+28*j} 559 h14','#5287b5',2.3)
rect(754,615,493,44,gray)
label(1000,637,'Commit and Writeback',18)
for x in (827,983,1139,1235):
    arrow(x,581,x,615)
# Register writeback and scoreboard release share the return path.
path('M754 637 H740 Q732 637 732 629 V290 Q732 283 739 283 H1056 Q1064 283 1064 291 V302',line,2.1)
arrowhead(1064,302,'D',line)
arrow(732,343,754,343)
circle(732,343,3.4,line)
# Branch redirect returns to scheduling, crossing writeback without a junction.
path('M754 535 H721','#f3f8fd',7)
path('M754 535 H721 Q713 535 713 527 V150 Q713 142 721 142 H754',ctrl,2,'6 4')
arrowhead(754,142,'R',ctrl)
end()

group('memory')
arrow(1326,581,1326,615,True)
rect(1263,615,125,44,gray)
label(1325.5,637,'Memory Switch',14)
path('M1326 659 V670 Q1326 674 1322 674 H899 Q893 674 893 680 V694',line,2.15)
arrowhead(1326,659,'U',line)
arrowhead(893,694,'D',line)
path('M1213 674 V694',line,2.15)
circle(1213,674,3.3,line)
arrowhead(1213,694,'D',line)
rect(803,694,180,43,green)
label(893,715,'Coalescer',17)
arrow(766,715,803,715,True)
terminal(754,715,'D')
rect(1011,694,377,43,green)
banks(1025,705,74,21)
label(1173,715,'Shared Memory',15.5)
note(1308,715,'16 KiB, 4 banks',14)
end()
end()

group('legend')
arrow(34,790,72,790)
label(84,790,'Pipeline',15,False,sub,'start')
arrow(205,790,245,790,True)
label(257,790,'Memory request / response',15,False,sub,'start')
arrow(493,790,535,790,control=True)
label(547,790,'Control',15,False,sub,'start')
terminal(678,790,'I')
terminal(708,790,'D')
label(731,790,'Socket cache ports',15,False,sub,'start')
for i in range(4):
    rect(936+17*i,784,13,12,blue,1.5,1.15)
label(1018,790,'Four SIMD lanes',15,False,sub,'start')
label(1416,790,'Default configuration',15,True,sub,'end')
end()
emit('</svg>')
Path(__file__).with_name('architecture.svg').write_text('\n'.join(out)+'\n', encoding='utf-8')
