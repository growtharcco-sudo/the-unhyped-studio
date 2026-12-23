import sys,json
sys.path.insert(0,'/home/claude/the-unhyped-studio/pipeline')
import voice
P=[
("Nineteen fifty five. A phone rings at the base watching for Soviet bombers.","1955. A phone rings at the base watching for Soviet bombers.",0),
("It's a kid. Asking for Santa.",None,.25),
("A store had printed Santa's phone number in the paper.",None,.3),
("It was just a few digits away from the colonel's.",None,.12),
("And no, the colonel didn't play along.",None,.35),
("He said Santa wasn't the one he worried about, coming from the North Pole.",None,.15),
("But that Christmas, someone drew a sleigh on the giant map they used to track unknown aircraft.",None,.45),
("And the military told the press: we're tracking Santa.",None,.3),
("Seventy one years later, they still are.","71 years later, they still are.",.35),
("Radar watches the north.",None,.3),
("And satellites, built to spot the heat of a missile launch,",None,.2),
("look for one red nose.",None,.3),
("Last year, the hotline took about four hundred and forty thousand calls.","Last year, the hotline took about 440,000 calls.",.4),
("All because one kid got the wrong number.",None,.3),
("And every Christmas Eve, that phone still rings.",None,.35)]
ph=[dict(say=a,pause=c,**({'cap':b} if b else {})) for a,b,c in P]
_,t,tot,w=voice.synth(ph,'voice.wav',speed=1.1,lead=0.05,tail=0.9)
json.dump(dict(phrases=ph,times=t,total=tot,words=w),open('timing.json','w'))
for (a,b),p,x in zip(t,ph,w): print(round(a,2),round(b,2),p['say'],'' if x else 'NOT ALIGNED')
print(tot)
