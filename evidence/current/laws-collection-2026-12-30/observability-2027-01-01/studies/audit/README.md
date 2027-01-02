# Dresden registration and prime-sign audit

Run in an extracted copy with Python 3.9+ standard library and assertions enabled.

    python3 registration.py > new_registration.json
    python3 prime_check.py > new_primes.json

Compare the new JSON with registration.json and primes.json. The registration run writes three CSVs to the working directory. The prime check needs about 130 MB of array storage plus interpreter overhead. No network requests or repository data are used.

## Inputs and conventions

- bearers.csv transcribes the historical slot labels and lists which comparisons are proposed. The two upper numbers are kept as metadata, including the uncertain D25 reading. A blank T value is missing evidence. The code compares the integer portion of a Thompson number. In particular, T510b and T510 count as the same family. A strict match on full labels would keep only T504, which would leave both directions open. The numerals and carrying frame receive no weight. No pixel classifier, inferred missing glyphs or statistical independence claims are involved.
- sky.csv enumerates all 24 skyband assignments. A row tells which field is paired with D25 through D28. The four fields run left to right. text.csv separately enumerates all 120 injections into A through E. An unscored row is neither a match nor a failure.
- The dates in the orbit test are relative and no historical starting numeral is chosen. The local odd-anchor checks use base m, anchor 2m+1. They do not invert 30030 modulo 13.
- prime_check.py constructs an independent reference from a sieve. The class from a modular power is checked against positive odd/even two-square coordinates for all split primes below ten million. For the first million it also computes the order of the Frobenius substitution on X modulo H. Classes 1, 2 and 4 in the JSON are orders. The finite-field check cannot orient the two inverse order-four classes.
- The coefficient comparison uses the address n in q times the square of the Euler product with factors 1-q^(12m). It uses a recurrence on one side and the signed pentagonal convolution on the other. The two ramified/bad Euler factors at 2 and 3 are omitted. The sign in the denominator is opposite to the sign of the coefficient for a prime congruent to 1 modulo 12.
- In the modulus-1332 tally, p=37 is the only prime congruent to 1 modulo 12 divisible by 37. Its cell is the one singleton. Since two joint periods exceed the search interval, checking differences of exactly 6,666,660 is exhaustive for distinct primes sharing the three readings. The projection count was regenerated from known primes. No claim is made about a signed CRAM event stream or a repository build.

## Sources

D25–28 and ritual sequence, Vail and Looper, figure 1 and pp. 125–126
https://revistas-filologicas.unam.mx/estudios-cultura-maya/index.php/ecm/article/download/135/136/136

D74, Velásquez García, figure 9 and note 14
https://www.precolumbia.org/pari/journal/archive/PARI0701.pdf

Day sign catalog
https://www.famsi.org/mayawriting/dictionary/montgomery/daysigns.htm

D74 and D25 captions, Maya Codices Database
https://mayacodices.org/frameDetail.asp?almNum=390&frameNum=1
https://mayacodices.org/frameDetail.asp?almNum=357&frameNum=1

Förstemann, sections on pp. 24 and 25–28
https://book.wiki/full-en/pg43519.html

Taube, alternative D28 reading
https://www.mesoweb.co/publications/Works1/Taube%5B1993%5D2018.pdf#page=7

D24, Venus table, figure 1
https://revistas-filologicas.unam.mx/estudios-cultura-maya/index.php/ecm/article/view/1005/1634

Page sequence and D74
https://www.slub-dresden.de/en/explore/manuscripts/the-dresden-maya-codex/content

Zhi-Hong Sun, Quartic residues and binary quadratic forms, Corollary 5.2
https://maths.hytc.edu.cn/__local/0/B1/DF/12B6FB214E994C8DB41EB154E60_48555FE1_5C8A8.pdf#page=20

Berndt, Kim and Williams, Euler Products in Ramanujan’s Lost Notebook, equations 4.24–4.30
https://people.math.carleton.ca/~williams/papers/pdf/348.pdf#page=33

NumberDB T129, discriminant -144
https://numberdb.org/Hilbert_class_polynomials

Chebotarev density theorem
https://live.ocw.mit.edu/courses/18-785-number-theory-i-fall-2021/mit18_785f21_lec28.pdf
