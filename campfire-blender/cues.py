"""Writes out/cues.json from the film's own timing (layout.py), so sound and picture cannot drift apart."""
import json,layout as L
A,B,C=L.SHOTS['A'],L.SHOTS['B'],L.SHOTS['C']; e=lambda f,k,i,**o:dict(f=f,kind=k,id=i,**o)
ev=[e(17,'touch','strike:contact',pan=-.35),e(L.STRIKE0+1,'scrape','strike:scrape',pan=-.25),e(L.IGN,'ignite','strike:flare',pan=.1),e(L.IGN+4,'whoosh','strike:fireball',pan=.1),
    e(A+L.TOUCH+1,'pop','tinder:catch',pan=0),e(A+B,'whoosh','blaze:cut',pan=0),e(A+B+30,'burst','blaze:sparks',pan=-.1),e(A+B+C+40,'burst','camp:sparks:1',pan=-.05),e(A+B+C+106,'burst','camp:sparks:2',pan=.05),e(A+B+C+76,'owl','camp:owl',pan=-.6)]
n=0
for s,d in(('strike',A),('tinder',B),('blaze',C),('camp',L.SHOTS['D'])): ev.append(None); n+=d
json.dump(dict(fps=L.FPS,total=n,acts=dict(strike={'from':0,'dur':A},tinder={'from':A,'dur':B},blaze={'from':A+B,'dur':C},camp={'from':A+B+C,'dur':L.SHOTS['D']}),events=sorted([x for x in ev if x],key=lambda x:x['f'])),open('out/cues.json','w'),indent=1)
