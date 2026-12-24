R=open('../reel/main.js').read()
def cut(a,b): i=R.index(a); return R[i:R.index(b,i)]
open('main.js','w').write(open('main.tpl.js').read().replace('//@OVERLAY',cut("const FN=","// ============ DIRECTOR")))
