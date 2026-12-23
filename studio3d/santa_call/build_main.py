R=open('../reel/main.js').read()
def cut(a,b): i=R.index(a); return R[i:R.index(b,i)]
comet=cut("function comet(","// ============ SEA")
stars=cut("function starDome(","const waveMat")
EA=cut("const EA=await","// ============ 2D overlay").replace("},oth};","}"); 
sat=cut("  const sat=new T.Group();const foil","s.add(sat);")
ov=cut("const FN=","// ============ DIRECTOR")
open('main.js','w').write(open('main.tpl.js').read().replace('//@COMET',comet).replace('//@STARS',stars).replace('//@EARTH',EA).replace('//@SAT',"const SAT=(()=>{"+sat+"return sat})();").replace('//@OVERLAY',ov))
