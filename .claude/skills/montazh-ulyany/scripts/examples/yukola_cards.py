# Карточки «Юкола»: статичная картинка на названии предмета, над головой и чуть за ней (голова поверх карточки по маске).
# Координаты в 4K-исходнике (2160×3840). Скругление, мягкая тень. Фото-фон для пивного букета (корзина).
from PIL import Image,ImageDraw,ImageFilter
import os
os.makedirs('cards',exist_ok=True)
LAYOUT=os.environ.get('LAYOUT','A')
# v4 (18.12): A — пониже, частично за головой; B — под головой (на фоне платья), субтитры наверху
H,TOP=(1080,300) if LAYOUT=='A' else (1000,2200)
CX=1080   # 18.12 v2: меньше и выше — картинки почти не касаются головы   # высота карточки 620 px в 1080-координатах, верх 75, низ 695 (волосы с 570 — за головой)
def crop45(im):
    w,h=im.size; t=4/5
    if w/h<t: nh=round(w/t); y=(h-nh)//2; return im.crop((0,y,w,y+nh))
    return im
def card(src,fn,crop=False,blur_box=None):
    im=Image.open(src).convert('RGB')
    if blur_box:  # имя автора пина — чужой человек, размыть
        x0,y0,x1,y1=blur_box; reg=im.crop(blur_box).filter(ImageFilter.GaussianBlur(14)); im.paste(reg,(x0,y0))
    if crop: im=crop45(im)
    w=round(im.width*H/im.height); im=im.resize((w,H),Image.LANCZOS).convert('RGBA')
    r=48; mk=Image.new('L',(w,H),0); ImageDraw.Draw(mk).rounded_rectangle((0,0,w-1,H-1),radius=r,fill=255); im.putalpha(mk)
    pad=70; c=Image.new('RGBA',(w+2*pad,H+2*pad),(0,0,0,0))
    sh=Image.new('L',c.size,0); ImageDraw.Draw(sh).rounded_rectangle((pad,pad+12,pad+w,pad+H+12),radius=r,fill=90); sh=sh.filter(ImageFilter.GaussianBlur(26))
    c.paste(Image.new('RGBA',c.size,(0,0,0,255)),(0,0),sh); c.alpha_composite(im,(pad,pad))
    c.save(f'cards/{fn}.png'); return (f'cards/{fn}.png',CX-c.width//2,TOP-pad)
B='ins/buket/букет/'
CARDS={
 'raki':card('ins/raki/раки/IMG_4886.JPG','raki'),
 'yuk':card('ins/yukola/юкола/IMG_4883.JPG','yuk',crop=True),
 'buk':card(B+'IMG_4879.JPG','buk'),
 'pin':card(B+'IMG_4878.jpg','pin',blur_box=(30,1812,440,1882)),
 'grob':card(B+'IMG_4880.JPG','grob'),
 'ikra':card('ins/own/ikra_set.jpg','ikra')  # v2: кадр сета из первого видео вместо банки,
}
# корзина с пивом — статичный фон на весь кадр (по центру, с обрезкой по бокам)
im=Image.open(B+'IMG_4881.JPG').convert('RGB'); s=max(2160/im.width,3840/im.height)
im=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS); x=(im.width-2160)//2; y=(im.height-3840)//2
im.crop((x,y,x+2160,y+3840)).save('cards/korzina.png')
