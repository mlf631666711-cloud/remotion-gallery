from PIL import Image
from scene import ROOT
from art import typeplate
if __name__=='__main__':
    (ROOT/'project').mkdir(exist_ok=True)
    for s in (0,4,5):
        Image.frombytes('RGBA',(3840,2160),typeplate(s)).save(ROOT/'project'/f'title-{s}.png')
