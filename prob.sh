python3 mkw.py; timeout 580 v/bin/python tal_w.py ${1:-.5} 14 mittag-ruhig,nacht-ruhig 2>&1 | grep "FERTIG\|Error\|rror:\|extra\|line"
python3 - <<'P'
from PIL import Image
for n,c in(('mittag-ruhig',(120,170,225,255)),('nacht-ruhig',(15,26,60,255))):
  im=Image.open(f'weit/{n}.png');b=Image.new('RGBA',im.size,c);b.alpha_composite(im);b.convert('RGB').save(f'/tmp/w-{n[0]}.png')
a=Image.open('/tmp/w-m.png');b=Image.open('/tmp/w-n.png');h=a.size[1];S=Image.new('RGB',(a.size[0],2*(h-170)));S.paste(a.crop((0,170,a.size[0],h)),(0,0));S.paste(b.crop((0,170,a.size[0],h)),(0,h-170));S.save('/tmp/w2.png');print(S.size)
P
