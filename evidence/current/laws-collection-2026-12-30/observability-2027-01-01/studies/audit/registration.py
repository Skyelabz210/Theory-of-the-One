"""Catalogue comparisons, calendar controls and exhaustive placements. No OCR.
Run with Python 3.9+ without -O. Numeric family matches collapse T-suffixes.
"""
from itertools import permutations
from collections import Counter
from math import lcm
import csv
import json
assert __debug__
# Page, predecessor day number, bearer day number, predecessor T-family
# (None means not indexed in the cited table), bearer T-family, frame slot,
# two upper slots, two historical prefixes. D25's second sign is damaged.
rows=[
(25,12,13,None,584,6,13,14,9,7),
(26,17,18,526,527,8,15,16,7,16),
(27,2,3,503,504,6,14,15,11,5),
(28,7,8,671,510,6,15,16,6,6)]
sky=(510,561,544,504)
variants=('510b','561','544v','504')
def layouts(n):
    return [tuple((i+step*j)%n for j in range(4))
            for step in (1,-1) for i in range(n)]
def hits(order,field=4):
    return [row[0] for row,j in zip(rows,order) if row[field] is not None and row[field]==sky[j]]
def score(order):
    return len(hits(order))
def write(file,header,data):
    with open(file,'w',newline='',encoding='utf8') as f:
        w=csv.writer(f)
        w.writerow(header)
        w.writerows(data)
def label(o):
    return ''.join(str(x+1) for x in o)
dihedral=layouts(4)
all4=list(permutations(range(4)))
best=max(map(score,dihedral))
winners=[o for o in dihedral if score(o)==best]
assert len(winners)==1 and label(winners[0])=='2341'
winner=winners[0]
assert hits(winner)==[27,28]
assert all(not hits(o,3) for o in all4) # D25 unknown is excluded
write('bearers.csv',('page','preceding_ordinal','bearer_ordinal','preceding_T','bearer_T','frame_slot','slot1','slot2','prefix1','prefix2','second_sign_damaged','assigned_field','assigned_T','same_family'),
      [(*row,row[0]==25,j+1,variants[j],row[4]==sky[j]) for row,j in zip(rows,winner)])
write('sky.csv',('field_for_D25','field_for_D26','field_for_D27','field_for_D28','model','matches','matching_pages'),
      [(*(x+1 for x in o),'forward' if o in dihedral[:4] else 'reverse' if o in dihedral else 'unrestricted_only',score(o),' '.join(map(str,hits(o)))) for o in all4])
contiguous=layouts(5)
def cyclic(o):
    return any(sum((s*(v-u))%5 for u,v in zip(o,o[1:]+o[:1]))==5 for s in (1,-1))
full=list(permutations(range(5),4))
assert len(full)==120 and len(set(contiguous))==10 and sum(map(cyclic,full))==40
assert all(cyclic(o) for o in contiguous)
write('text.csv',('D25','D26','D27','D28','omitted','cyclic_either_way','contiguous_either_way','prefix_evidence'),
      [(*('ABCDE'[x] for x in o),'ABCDE'[next(x for x in range(5) if x not in o)],cyclic(o),o in contiguous,'unscored') for o in full])
# Each possible starting numeral is tested without claiming a painted anchor.
assert all((row[2]-row[1])%20==1 for row in rows)
assert (8-5)%20==3
for first in range(13):
    states=[((12+365*y)%20+1,(first+365*y)%13+1) for y in range(53)]
    assert len(set(states[:-1]))==52 and states[-1]==states[0]
    assert all(d==rows[y%4][2] for y,(d,_) in enumerate(states))
    assert all(len({n for d,n in states[:-1] if d==row[2]})==13 for row in rows)
assert 1820==5*360+20==7*260==5*364 and 5*365-1820==5
assert (1820%20,1820%13)==(0,0) and (1825%20,1825%13)==(5,5)
assert (1820+1)%260==1
assert lcm(260,365)==18980 and lcm(260,365,584)==37960
assert 7200+21+59+4680==11960==23*520 and 37960==73*520
# Stress-test the local odd-anchor formula over complete joint periods.
for m in (6,11,36):
    A=2*m+1
    for x in range(-m*A,m*A):
        assert (-2*(x%A-x%m))%A==(x//m)%A
# Conditional sensitivity to anchor removal and to the ordering of the four fields.
def win_count(keep):
    return sum(keep.issubset(hits(o)) for o in dihedral)
print(json.dumps(dict(
    fields_by_page=label(winner),hits=hits(winner),
    cyclic_score_histogram=dict(Counter(map(score,dihedral))),
    unrestricted_score_histogram=dict(Counter(map(score,all4))),
    cyclic_choices_if_only_D27=win_count({27}),
    cyclic_choices_if_only_D28=win_count({28}),
    arrangements_where_both_shared_signs_can_align=sum(any(score(tuple(a[j] for j in o))==2 for o in dihedral) for a in all4),
    arrangements_tested=len(all4),text_unrestricted=len(full),
    text_cyclic=sum(map(cyclic,full)),text_contiguous=len(contiguous),
    text_prefix_pairs_scored=0,calendar_orbit=52,initial_numerals_checked=13,
    phases_after_1820=[1820%13,1820%20],phases_after_1825=[1825%13,1825%20],
    local_odd_anchor_signed_checks=sum(2*m*(2*m+1) for m in (6,11,36))),indent=2))
