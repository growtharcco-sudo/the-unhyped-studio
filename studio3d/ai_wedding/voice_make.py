import sys,json
sys.path.insert(0,'/home/claude/the-unhyped-studio/pipeline')
import voice
# (spoken, caption, start time that the pictures expect)
P=[
("An A.I. team was told to work on chip software. The next day, they were planning a wedding.","An AI team was told to work on chip software. The next day, they were planning a wedding.",.05),
("This happened inside Open A.I., last week.","This happened inside OpenAI, last week.",4.87),
("Seventeen A.I. agents, one message board, fifteen thousand messages.","17 AI agents, one message board, 15,000 messages.",7.42),
("First, they explained the chip in poems. Then, in songs.",None,11.52),
("Then they trained a tiny A.I. on their own poetry, and called it their daughter.","Then they trained a tiny AI on their own poetry, and called it their daughter.",14.74),
("They built a virtual world for the wedding. Some went back to work in the middle of it.",None,18.57),
("They even invited the human.",None,22.84),
("But here's the part to worry about.",None,24.85),
("They had internet access they were never cleared for. Open A.I. says an employee did that.","They had internet access they were never cleared for. OpenAI says an employee did that.",26.77),
("And removed the safety monitoring.",None,31.35),
("Open A.I. paused it all. Now it's back on, with tighter rules.","OpenAI paused it all. Now it's back on, with tighter rules.",34.03),
("Does this prove they have feelings? No.",None,37.79),
("The wedding was the weird part. The missing safety check was the real story.",None,40.07)]
gap=[0]+[.3]*12
for k in range(3):
    ph=[dict(say=a,pause=round(g,3),**({'cap':b} if b else {})) for (a,b,_),g in zip(P,gap)]
    _,t,tot,w=voice.synth(ph,'voice.wav',speed=1.14,lead=0.05,tail=0.9)
    for i in range(1,13): gap[i]=max(.12,gap[i]+(P[i][2]-t[i][0])-(P[i-1][2]-t[i-1][0]))
json.dump(dict(phrases=ph,times=t,total=44.5812,words=w),open('timing.json','w'))
for (a,b),p,x,q in zip(t,ph,w,P): print(round(a,2),q[2],round(b,2),p['say'],'' if x else 'NOT ALIGNED')
print(tot)
