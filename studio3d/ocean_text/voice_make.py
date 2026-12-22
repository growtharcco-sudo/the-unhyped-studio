import sys,json
sys.path.insert(0,'/home/claude/the-unhyped-studio/pipeline')
import voice
P=[
("The last text you sent overseas? It went to the bottom of the ocean.",None,0),
("Let's follow it.",None,.12),
("You hit send. Your words turn into light.",None,.2),
("But that light doesn't go up, to a satellite.",None,.15),
("It goes down.",None,.25),
("Past the whales. Past the last of the sunlight. In places, almost five miles down.",None,.45),
("And there it is. The internet.",None,.4),
("It's about as thick as a garden hose.",None,.22),
("Cut it open, and your text is in here. Glass, as thin as a human hair.",None,.22),
("Every call. Every payment. Every meme.",None,.35),
("Over ninety nine percent of data between continents runs through these.","Over 99% of data between continents runs through these.",.15),
("And about two hundred times a year, one gets damaged.","And about 200 times a year, one gets damaged.",.3),
("Not by sharks.",None,.22),
("Mostly by fishing boats, and anchors.",None,.4),
("Still, New York to London? About thirty milliseconds. Faster than you can blink.","Still, New York to London? About 30 milliseconds. Faster than you can blink.",.45),
("So the cloud was never in the sky.",None,.35),
("It's down here. In the dark.",None,.2),
("Waiting for your next text.",None,.25)]
ph=[dict(say=a,pause=c,**({'cap':b} if b else {})) for a,b,c in P]
_,t,tot,w=voice.synth(ph,'voice.wav',speed=1.12,lead=0.05,tail=0.9)
json.dump(dict(phrases=ph,times=t,total=tot,words=w),open('timing.json','w'))
for (a,b),p,x in zip(t,ph,w): print(round(a,2),round(b,2),p['say'],'' if x else 'NOT ALIGNED')
print(tot)
