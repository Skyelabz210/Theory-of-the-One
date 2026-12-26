"""Split the 1927 Collected Papers OCR text into one file per paper (line ranges found by heading search)."""
import sys, json, hashlib
SRC = sys.argv[1]; OUT = sys.argv[2]
starts = [  # (id, title, first line, 1-indexed)
 ("P01","Some properties of Bernoulli's numbers",1572),("P02","On Question 330 of Prof. Sanjana",2355),
 ("P03","Note on a set of simultaneous equations",2499),("P04","Irregular numbers",2651),("P05","Squaring the circle",2787),
 ("P06","Modular equations and approximations to pi",2807),("P07","On the integral int_0^x arctan t / t dt",3796),
 ("P08","On the number of divisors of a number",3960),("P09","On the sum of the square roots of the first n natural numbers",4178),
 ("P10","On the product prod (1 + (x/(a+nd))^3)",4395),("P11","Some definite integrals (Messenger 1915)",4519),
 ("P12","Some definite integrals connected with Gauss's sums",5020),("P13","Summation of a certain series",5491),
 ("P14","New expressions for Riemann's functions xi(s) and Xi(t)",5713),("P15","Highly composite numbers",5994),
 ("P16","On certain infinite series",9724),("P17","Some formulae in the analytic theory of numbers",9809),
 ("P18","On certain arithmetical functions",10035),("P19","A series for Euler's constant gamma",11934),
 ("P20","On the expression of a number in the form ax^2+by^2+cz^2+du^2",12423),
 ("P21","On certain trigonometrical sums and their applications in the theory of numbers",13249),
 ("P22","Some definite integrals (Proc LMS Records 1918)",14568),("P23","Some definite integrals (JIMS 1919)",14644),
 ("P24","A proof of Bertrand's postulate",14898),("P25","Some properties of p(n), the number of partitions of n",15010),
 ("P26","Proof of certain identities in combinatory analysis",15402),("P27","A class of definite integrals",15535),
 ("P28","Congruence properties of partitions (Records 1919)",16513),("P29","Algebraic relations between certain infinite products",16561),
 ("P30","Congruence properties of partitions (Math. Z. 1921)",16603),
 ("P31","Une formule asymptotique pour le nombre des partitions de n (with Hardy)",17002),
 ("P32","Proof that almost all numbers n are composed of about log log n prime factors (with Hardy)",17139),
 ("P33","Asymptotic formulae in combinatory analysis (Records 1917, with Hardy)",17228),
 ("P34","Asymptotic formulae for the distribution of integers of various types (with Hardy)",17253),
 ("P35","The normal number of prime factors of a number n (with Hardy)",18482),
 ("P36","Asymptotic formulae in combinatory analysis (with Hardy, 1918)",19444),
 ("P37","On the coefficients in the expansions of certain modular functions",21250),
 ("QNS","Questions and solutions (JIMS)",21858),("APP1","Appendix I: Notes on the papers (editors; downstream)",22669),
 ("APP2","Appendix II: Further extracts from Ramanujan's letters to Hardy",23378)]
lines = open(SRC, encoding="utf-8").read().split("\n")
idx = []
for i,(pid,title,s) in enumerate(starts):
    e = starts[i+1][2]-1 if i+1 < len(starts) else len(lines)
    body = "\n".join(lines[s-1:e])
    open(f"{OUT}/{pid}.txt","w",encoding="utf-8").write(body)
    idx.append(dict(id=pid,title=title,lines=[s,e],chars=len(body),sha256=hashlib.sha256(body.encode()).hexdigest()))
json.dump(idx, open(f"{OUT}/index.json","w"), indent=1)
for r in idx: print(r["id"], r["lines"], r["chars"], r["title"][:60])
