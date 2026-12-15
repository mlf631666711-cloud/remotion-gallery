"""Camera notes for anisotropic 3D plates, rendered at 60 fps. s = seconds from in-point.
Camera axis orbits on the vertical plane. Pan/tilt and turntable are independent.
Each row contains elevation, label angle, vertical aim (mm), horizontal field (mm),
resolution, and the pull of the tab."""
from math import *
def clamp(x):return max(0.,min(1.,x))
def out(x):return 1-(1-clamp(x))**3
def ease(x):return .5-.5*cos(pi*clamp(x))
def lerp(a,b,t):return a+(b-a)*t
def pose(scene,t):
    if scene=='open':
        x=ease((t-.29)/.76)
        j=out(t/.42)
        return (80-8*j-65*x+6*sin(t*2.8)*x, 96-64*j-45*out((t-.4)/.65)+21*clamp((t-1)/1.08), 71*(1-x), 67+12*j+5*x, 960,2340,0.)
    if scene=='macro':
        x=out(t/.47)
        return (16-25*t, -49+45*x+12*t, 26-52*ease((t-.26)/.8),84,1420,2110,0.)
    if scene=='lime':
        return (-24+31*out(t/.96)+5*t, 94-105*out(t/.55)+16*t,0,84,785,1780,0.)
    if scene=='zero':
        return (-25+21*out(t/1.25), -42+37*out(t/.42)+8*t, -36-9*out(t/1.0),86,1216,1870,0.)
    if scene=='click':
        return (56+12*ease(t/.5), -38+48*out(t/.58), 73,62,1312,1252, 66*out((t-.18)/.26)-19*out((t-.442)/.16))
    if scene=='pop':
        x=out(t/.59)
        return (49-49*x-13*t,18-37*x+21*t,40*(1-x),84,820,2180,43-22*out(t/.5))
    if scene=='trio':
        return (24-26*out(t/.87)-7*sin(5*t),-102+98*out(t/.59)+10*t,0,84,687,1520,0.)
    if scene=='flash':
        return (-12+25*t, 55-86*out(t/.6), 25-34*t,84,1472,1970,0.)
    if scene=='final':
        return (-14+22*out(t/.97)+2*t, 46-55*out(t/.61)+11*out((t-.55)/1.5), 0,84,892,1920,0.)
    if scene=='turn':
        # A complete near-level orbit. Ease into each broad face, accelerate through each edge.
        r=clamp((t-.15)/2.55); phi=360*(r-.63*sin(4*pi*r)/(4*pi)) 
        return (17-15*ease(t/1.296)+9*ease((t-1.41)/1.402),phi,0,82,694,1490,0.)
    if scene=='spiral':
        return (-48+72*out(t/1.24)-19*ease((t-1.19)/.798),-124+143*out(t/.887)-23*ease((t-.82)/1.0),0,82,800,1780,22.)
    if scene=='serve':
        return (24-22*out(t/1.4),-26+32*out(t/.714)-6*ease((t-.73)/.79),0,82,715,1504,22.)
    raise KeyError(scene)
counts=dict(open=121,macro=61,lime=91,zero=91,click=31,pop=91,trio=91,flash=31,final=121,turn=180,spiral=120,serve=90)
