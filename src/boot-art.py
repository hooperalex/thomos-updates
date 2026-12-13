"""Generate the original ThomOS boot screen. Only the standard library is needed."""
import struct,zlib,math,random
from pathlib import Path
W,H=256,192
def rgb(v):return bytes.fromhex(v)
def rect(x,y,w,h,c):
    for j in range(y,y+h):
        for i in range(x,x+w):pixels[j][i]=rgb(c)
pixels=[[rgb("040b1c") for x in range(W)] for y in range(H)]
rng=random.Random(97)
for _ in range(110):
    x,y=rng.randrange(14,242),rng.randrange(12,180)
    if math.hypot((x-128)*.85,y-94)>67:
        rect(x,y,1,1,rng.choice(["15324d","264862","172e53","126270"]))
def star(x,y,s,c):
    rect(x-s,y,2*s+1,1,c);rect(x,y-s-1,1,2*s+3,c)
    if s>=3:rect(x-1,y-1,3,3,c)
    rect(x,y,1,1,"efffff")
for x,y,s,c in [(48,65,2,"4befd4"),(185,42,2,"93bfff"),(200,91,1,"5c7cef"),(80,143,1,"4074b3"),(30,119,1,"3e6288"),(85,35,1,"66b5fb"),(169,73,3,"64e7f5"),(97,83,1,"3e9ccd"),(91,57,1,"7a95ff"),(217,141,2,"317ba9"),(159,153,1,"71cec1")]:
    star(x,y,s,c)
for y,w in enumerate([16,23,26,26,23,16]):
    rect(128-w,87+y,w*2,1,'0b2144')
for y,w in enumerate([13,20,16]):rect(128-w,88+y,w*2,1,'104375')
# Slime silhouette and nested bands in the lower jelly.
widths=[6,9,11,12,13,14,15,16,16,17,17,17,18,18,18,18,19,19,19,20,20,21,22,23,23,24,24,24,24,23,22,20,17,13]
def inside(x,y):return 0<=y<len(widths) and -widths[y]<=x<widths[y]
for y,w in enumerate(widths):
    for x in range(-w,w):
        edge=next((i for i in range(1,9) if not all(inside(x+u,y+v) for u,v in ((0,i),(0,-i),(i,0),(-i,0)))),9)
        c='22dec5' if y<24 else '12c6c0'
        if edge<=5 and x>0 or y>=28:c='0aacbe'
        if edge<=3 and x>0 or y>=30:c='1287b7'
        if edge<=2 and x<0 and y<25:c='75ffe2'
        if edge==1:c='9cffec' if y<15 else '3aedda' if y<29 else '2073af'
        if edge==2 and x>=0 and y<17:c='51f8dd'
        if edge>=5 and y<12:c='42eed1'
        if edge>=5 and y<6:c='6df5d4'
        rect(128+x,55+y,1,1,c)
for x,y,w,h,c in [(118,59,7,2,'c5fff0'),(116,60,4,3,'c5fff0'),(115,62,3,2,'c5fff0'),(114,65,2,2,'c5fff0'),(124,58,3,2,'9affde'),(144,79,2,2,'82ffe5'),(141,81,2,2,'51f8dc'),(110,79,2,2,'b9ffed')]:
    rect(x,y,w,h,c)
for x in (119,133):
    rect(x,70,4,6,"092543");rect(x+1,69,2,8,"092543");rect(x+1,70,1,2,"f5ffff")
for x in (124,130):rect(x,76,2,2,"092543")
rect(126,78,4,1,"092543")
for x in (114,138):rect(x,76,4,2,"ffa4cc")
# Hand-drawn type, 7 rows.
glyphs=[
["1111111","1111111","0011100","0011100","0011100","0011100","0011100"],
["110000","110000","111110","111111","110011","110011","110011"],
["000000","000000","011110","111111","110011","111111","011110"],
["000000000","000000000","111101110","111111111","110111011","110111011","110111011"],
["0111110","1111111","1100011","1100011","1100011","1111111","0111110"],
["0111111","1111111","1100000","0111110","0000011","1111111","1111110"]]
for shadow in (True,False):
    x=128-sum(len(g[0]) for g in glyphs)-5
    for idx,glyph in enumerate(glyphs):
        for y,ln in enumerate(glyph):
            for i,v in enumerate(ln):
                if v=='1':rect(x+i*2,103+y*2+2*shadow,2,2,('174175' if idx<4 else '095776') if shadow else ('e7f6ff' if idx<4 else '54f2d2'))
        x+=(len(glyph[0])+1)*2
rect(95,131,66,7,'31638d');rect(96,130,64,9,'31638d');rect(96,131,64,7,'07182f')
for i in range(12):rect(98+5*i,133,4,3,'58f7d4' if i<4 else '183751')
def chunk(t,data):
    return struct.pack('>I',len(data))+t+data+struct.pack('>I',zlib.crc32(t+data))
raw=b''.join((b'\x00'+b''.join(p*4 for p in row))*4 for row in pixels)
Path(__file__).with_name('boot.png').write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',4*W,4*H,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''))
