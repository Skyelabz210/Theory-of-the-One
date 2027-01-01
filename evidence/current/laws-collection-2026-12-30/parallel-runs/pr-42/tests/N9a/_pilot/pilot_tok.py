# feasibility only: does tokenize work on every unit? (no rule hits counted)
import ast, io, subprocess, tokenize, collections
REPO="/home/user/Theory-of-the-One"; COMMIT="4f1ea6198712233ea602472cf4925887bbb9adc7"
files=[f for f in subprocess.run(["git","-C",REPO,"ls-files","*.py"],capture_output=True,text=True).stdout.split("\n") if f]
bad=0; types=collections.Counter(); n=0
for p in files+["AGENTS.md"]:
    src=subprocess.run(["git","-C",REPO,"show",COMMIT+":"+p],capture_output=True).stdout.decode("utf-8")
    try:
        for t in tokenize.generate_tokens(io.StringIO(src).readline): types[tokenize.tok_name[t.type]]+=1
        n+=1
    except Exception as e:
        bad+=1; print("TOKFAIL",p,type(e).__name__,e)
print("units tokenized",n,"fail",bad); print(dict(types))
