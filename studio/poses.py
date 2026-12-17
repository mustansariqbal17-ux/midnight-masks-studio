from athletics import draw
from PIL import Image
import tempfile
def sheet():
    im=Image.new('RGB',(720,960))
    for i,s in enumerate('start sprint chase jump trip down turn reach lift walk finish podium'.split()):
        u=[.27,.26,.68,.5,.78,.31,.38,.87,.51,.24,.62,.24][i]
        im.paste(draw(s,'joy' if i>8 else 'fear' if i in (4,5,6) else 'resolve',u,i+.13,'',0).resize((180,320)),(180*(i%4),320*(i//4)))
    im.save('/tmp/rea-poses.jpg')
if __name__=='__main__':sheet()
