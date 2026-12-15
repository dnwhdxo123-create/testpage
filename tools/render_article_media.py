"""Create original instructional UI figures and a silent 12-second video.

Authoring-only tool: Pillow + imageio-ffmpeg. The rendered assets are versioned;
normal site deployment does not install or execute these media dependencies.
All numbers are fictional teaching examples, not student or business results.
"""
from pathlib import Path
import math
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'media-deps'))
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

OUT = ROOT / 'assets/articles'
OUT.mkdir(parents=True, exist_ok=True)
W, H, FPS, SECONDS = 1280, 720, 24, 12
GREEN, INK, MUTED, LINE = '#03a94f', '#19251f', '#6e7d73', '#dce7df'
FONT_DIR = Path('C:/Windows/Fonts')


def font(size, bold=False, mono=False):
    name = 'consola.ttf' if mono else 'segoeuib.ttf' if bold else 'segoeui.ttf'
    return ImageFont.truetype(str(FONT_DIR / name), size)


def text(draw, xy, value, size=20, fill=INK, bold=False, mono=False):
    draw.text(xy, value, font=font(size, bold, mono), fill=fill)


def box(draw, rect, fill='white', radius=14, outline=LINE, width=1):
    draw.rounded_rectangle(rect, radius, fill=fill, outline=outline, width=width)


def frame(t):
    stage = min(4, int(t / 2.4))
    phase = (t % 2.4) / 2.4
    image = Image.new('RGB', (W,H), '#f7faf8')
    d = ImageDraw.Draw(image)
    box(d,(0,0,W,76),'white',0,outline='white')
    d.line((0,76,W,76), fill=LINE, width=1)
    box(d,(48,20,86,58),GREEN,9,outline=GREEN)
    text(d,(55,22),'S.',24,'white',True)
    text(d,(99,22),'STACKON.',24,bold=True)
    text(d,(876,29),'DATA ANALYSIS / LEARNING NOTES',14,MUTED)
    text(d,(56,110),'One question. Five steps.',36,bold=True)
    text(d,(58,164),'Python  /  SQL  /  Pandas  /  Machine Learning  /  Project',18,MUTED)
    labels=['Python','SQL','Visualize','Evaluate','Project']
    subtitles=['Work with values','Select useful records','Read the difference','Check unseen data','Explain your process']
    for i,(label,sub) in enumerate(zip(labels,subtitles)):
        y=230+i*73
        active=i==stage
        box(d,(54,y,278,y+63),GREEN if active else 'white',10,GREEN if active else LINE)
        text(d,(70,y+8),f'0{i+1}   {label}',19,'white' if active else INK,True)
        text(d,(70,y+35),sub,12,'#e7fff1' if active else MUTED)
    box(d,(306,229,1225,615),'white',16)
    d.line((307,275,1223,275), fill=LINE,width=1)
    for i in range(3):d.ellipse((326+i*17,246,333+i*17,253),fill=GREEN if i==0 else '#ccd9d0')
    titles=['analysis.py','SQL workspace','Yearly usage / illustrative data','Model evaluation / learning example','my-first-data-project']
    text(d,(392,241),titles[stage],15,MUTED)
    if stage==0:
        box(d,(330,300,1198,585),'#192b22',11,'#192b22')
        lines=[('users = [180, 210, 140, 175]','#e6f5ed'),('total = sum(users)','#88dca4'),('print(total)','#e6f5ed')]
        for i,(line,color) in enumerate(lines):
            text(d,(354,326+i*49),f'{i+1}',20,'#5c7c69',mono=True)
            text(d,(396,326+i*49),line,25,color,mono=True)
        d.line((354,490,1171,490),fill='#375843',width=1)
        text(d,(355,513),'OUTPUT',12,'#8cb59b',True)
        text(d,(487,505),'705',35,'#94edb2',True)
        text(d,(610,519),'Input -> process -> result',16,'#b8d5c2')
    elif stage==1:
        x0=332
        box(d,(x0,300,738,585),'#f7faf8',10)
        headers=['year','station','users']
        for j,h in enumerate(headers):text(d,(x0+20+j*125,318),h,15,MUTED,True)
        rows=[['2025','A','180'],['2026','A','210'],['2025','B','140'],['2026','B','175']]
        for i,row in enumerate(rows):
            y=363+i*48
            if i%2==0:d.rectangle((x0+1,y-7,737,y+38),fill='#edf6f0')
            for j,value in enumerate(row):text(d,(x0+20+j*125,y),value,18,INK)
        box(d,(762,300,1197,585),'#192b22',10,'#192b22')
        for i,line in enumerate(['SELECT year, SUM(users)','FROM station_usage','GROUP BY year;']):
            text(d,(784,332+i*43),line,20,'#b8efd0',mono=True)
        text(d,(786,493),'Choose fields. Group records.',16,'#bbd7c6')
        text(d,(786,533),'Keep the question in view.',16,'#bbd7c6')
    elif stage==2:
        for i,(label,value) in enumerate([('2025','320'),('2026','385')]):
            x=334+i*433
            box(d,(x,300,x+410,377),'#f7faf8',10)
            text(d,(x+19,313),label,14,MUTED)
            text(d,(x+19,334),value,27,INK,True)
            text(d,(x+160,344),'SUM OF USERS',12,MUTED)
        left,top,base=385,413,556
        for y in [420,465,510,555]:d.line((left,y,1156,y),fill='#e3ebe6',width=1)
        for i,(value,label) in enumerate([(320,'2025'),(385,'2026')]):
            height=value/385*130
            x=520+i*320
            grow=min(1,phase*4+.35)
            box(d,(x,base-height*grow,x+132,base),GREEN if i else '#a6dcb9',7,outline=None)
            text(d,(x+40,base+6),label,17,MUTED)
        text(d,(1001,405),'Same units.',13,MUTED)
        text(d,(1001,427),'Same period.',13,MUTED)
    elif stage==3:
        for rect,title,sub,color in [((337,331,575,525),'Training data','Learn a pattern','#edf8f0'),((650,331,888,525),'Model','Make a prediction','#d7efdf'),((961,331,1197,525),'Unseen data','Evaluate the result','#f4f7f5')]:
            box(d,rect,color,13)
            x,y,_,_=rect
            text(d,(x+18,y+29),title,24,INK,True)
            text(d,(x+18,y+80),sub,15,MUTED)
            for k in range(5):d.ellipse((x+20+k*35,y+137,x+30+k*35,y+147),fill=GREEN if k<=stage else '#b9ccbf')
        for x in [591,904]:
            d.line((x,423,x+42,423),fill='#3f9660',width=3)
            d.polygon([(x+42,423),(x+31,416),(x+31,430)],fill='#3f9660')
        text(d,(339,558),'A result needs a method, a check, and a limit.',20,MUTED)
    else:
        box(d,(333,299,731,584),'#f7faf8',10)
        text(d,(355,319),'PROJECT FILES',13,MUTED,True)
        for i,line in enumerate(['README.md','analysis.ipynb','charts.svg','findings.md']):
            y=359+i*48
            box(d,(353,y,373,y+23),'#d9eee0',4,outline=None)
            text(d,(390,y-1),line,21,INK,mono=True)
        text(d,(772,315),'What did you ask?',22,bold=True)
        for i,line in enumerate(['Record the data source','Explain how you cleaned it','Show the chart and findings','Write down the limitations']):
            y=368+i*46
            text(d,(773,y),'✓',22,GREEN,True)
            text(d,(812,y),line,18,INK)
    for i in range(5):
        x=307+i*184
        box(d,(x,643,x+168,648),'#dce8df',2,outline=None)
        if i<stage:box(d,(x,643,x+168,648),GREEN,2,outline=None)
        if i==stage:box(d,(x,643,x+max(2,168*phase),648),GREEN,2,outline=None)
    text(d,(55,679),'ILLUSTRATIVE DATA  /  ORIGINAL INSTRUCTIONAL MOTION GRAPHIC',11,MUTED)
    text(d,(1110,675),f'0{stage+1} / 05',15,MUTED,True)
    return image


if __name__=='__main__':
    for t,name in [(1.1,'python-workbench.png'),(3.8,'sql-workbench.png'),(6.4,'data-workbench-cover.png'),(8.5,'model-evaluation.png'),(10.9,'project-notebook.png')]:
        frame(t).save(OUT/name,optimize=True)
    executable=imageio_ffmpeg.get_ffmpeg_exe()
    output=OUT/'data-learning-flow.webm'
    command=[executable,'-y','-loglevel','error','-f','rawvideo','-vcodec','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libvpx-vp9','-deadline','realtime','-cpu-used','8','-b:v','0','-crf','34','-pix_fmt','yuv420p',str(output)]
    process=subprocess.Popen(command,stdin=subprocess.PIPE,stderr=subprocess.PIPE)
    for number in range(FPS*SECONDS):process.stdin.write(frame(number/FPS).tobytes())
    process.stdin.close()
    error=process.stderr.read().decode('utf-8','replace')
    if process.wait()!=0:raise RuntimeError(error)
    subprocess.run([executable,'-y','-loglevel','error','-i',str(output),'-an','-c:v','libx264','-preset','fast','-crf','24','-pix_fmt','yuv420p','-movflags','+faststart',str(OUT/'data-learning-flow.mp4')],check=True)
    print({p.name:p.stat().st_size for p in OUT.glob('*') if p.suffix in ('.png','.webm','.mp4')})
