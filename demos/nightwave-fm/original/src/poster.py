from brand import *
from balcony import drawcat, plants, sill
from horizon import ocean
from whale import whale
def poster():
    t=10.15
    bottom,cx=paints(t,191,63)
    ocean(bottom,t,191,cx,63)
    top,_=paints(18.45,546,-32)
    meteor(top,423,-2,113,1,.6,.68)
    f=np.minimum(1,np.maximum(0,(Y-58)/103))**1.47
    im=arrim(np.asarray(bottom)*f[...,None]+np.asarray(top)*(1-f[...,None]))
    light(im,219,136,124,92,'ff9447',.41)
    whale(im,18.9,259,54,.589,3,.88,True,True)
    blit(im,sill(0),-65,217)
    d=ImageDraw.Draw(im)
    dot(d,346,236,'171428',111,11)
    r=random.Random(693)
    for i in range(77):
        box(d,r.randint(250,419),r.randint(235,240),r.randint(3,22),1,r.choice(['bf4c40','8c4654','ff974b']))
    drawcat(im,10.02,117,232,.65,1.5)
    plants(d,3,236,t,.85)
    pos=radio(im,10.23,342,172,.92,18,7,0,0,1,88.8,1,.31,.35,extension=82)
    ax,ay=pos([-125.05,-135.78,-17])
    star(d,ax,ay,6,'ffeda7')
    light(im,ax,ay,28,28,'ffd894',.79)
    light(im,*pos([48,-23,32]),53,28,'18ffea',.19)
    light(im,*pos([-8,46,30]),11,10,'2dfcec',.65)
    title=canvas();draw_title(title,29.12)
    sign=title.crop((240,61,477,196))
    # gentle drop in value behind the signature
    a=np.array(im).astype('f')
    f=np.exp(-((X-129)/116)**4-((Y-87)/61)**4)
    a*=1-.20*f[...,None]
    im=arrim(a)
    blit(im,sign,8,5)
    star(ImageDraw.Draw(im),34,43,5,'ffffbd','ffffff')
    light(im,34,43,13,14,'ffc552',.75)
    return finish(im,.91)
if __name__=='__main__':
    im=poster()
    save_test(im,'cover')
    zoom(im,8).save(ROOT/'deliver'/'Nightwave_FM_Cover.png')

