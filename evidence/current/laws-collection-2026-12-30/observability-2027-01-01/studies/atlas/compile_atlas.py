"""Compile a page index and reversible additive programs. Run in this directory."""
import re, csv, json
from pathlib import Path
from math import gcd, lcm
from collections import Counter
def rows(f):
    return list(csv.DictReader(open(f,encoding='utf8')))
def write(f,data):
    with open(f,'w',encoding='utf8',newline='') as h:
        cw=csv.DictWriter(h,fieldnames=list(data[0]))
        cw.writeheader()
        cw.writerows(data)
def save(f,d):
    Path(f).write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
days='Imix Ik Akbal Kan Chicchan Kimi Manik Lamat Muluk Ok Chuwen Eb Ben Ix Men Kib Kaban Etznab Kawak Ahaw'.split()
faces=rows('routes.csv')
for i,f in enumerate(faces):
    assert int(f['slot'])==i and int(f['partner_slot'])==77-i
    assert faces[77-i]['partner_face']==f['face']
    f['keys']=[]
    f['id']=f['face'] if f['face']!='unnumbered' else 'U'+f['supplied_scan_index']
lookup={f['id']:f for f in faces}
assert len(lookup)==78
def parse(loc):
    out=[]
    for sect in loc.split(','):
        a=re.findall(r'\d+',sect)
        out.extend(range(int(a[0]),int(a[-1])+1))
    return list(dict.fromkeys(out))
programs={}
def add(key,loc,title,word=(),repeat=1,anchor=(0,0),source='F',status='Edition',note='',tags=(),digits=()):
    assert key not in programs
    if not word: status='Open'
    if digits: assert word==[sum(x*w for x,w in zip(digits,[2880000,144000,7200,360,20,1]))]
    if tags: assert len(tags)==len(word)
    programs[key]=dict(key=key,loc=loc,title=title,word=list(word),repeat=repeat,anchor=anchor,source=source,status=status,note=note,tags=list(tags),digits=list(digits),span=sum(word)*repeat if word else None)
    for i in parse(loc): lookup['F'+str(i)]['keys'].append(key)
def tag(k,loc): return 'A'+str(k).zfill(2)
pro=json.load(open('outcomes.json'))
for n in (1,2): add(tag(n,''),'1','Opening record '+str(n),source='B',note='Lost or damaged. No reliable interval program.')
for l in open('opening.txt'):
    number,loc,*v=l.split()
    n=int(number)
    c,s,*w=map(int,v)
    if not w:
        add('A34',loc,'Twenty signs in four columns',source='B',note='Sign layout only. No numerical advance assigned.')
        continue
    repeat=20 if n==38 else 260//sum(w)
    assert sum(w)*repeat==(780 if n==38 else 260)
    note={10:'Two starts share one word.',23:'First 13 inferred from adjacent signs.',29:'Track A rotates the leading boundary to 13 Ahaw before 1 Imix. Five source labels are displaced by one row. B uses 13 Kimi.',38:'Compare two passes with one Mars interval. Distinct starting signs.',39:'13 is the editorial restoration.',33:'Numeral unknown.',47:'Numeral unknown.',51:'Numeral unknown.'}.get(n,'')
    title={7:'Sacrifice scene',8:'Twenty short intervals',10:'Two entry points',14:'Fourteen subdivisions',15:'Fire drilling',28:'Eight subdivisions',29:'Nested tracks',36:'Five equal strides',38:'Twenty passes of 39',39:'Changing burdens',46:'Five twelves and a close'}.get(n,'Almanac '+str(n))
    tags=pro[n-3] if len(w)==len(pro[n-3]) else []
    for suffix,cs in ([('a',(8,20)),('b',(8,10))] if n==10 else [('a',(13,20)),('b',(13,6))] if n==29 else [('',(c,s))]):
        add(tag(n,loc)+suffix,loc,title,w,repeat,cs,'B','Restored' if n in (23,39) or (n,suffix)==(29,'a') else 'Edition',note,tags)
add('V0','24','Thirteen blocks of five returns',[2920],13,source='F/V')
add('V1','46-50','Four Venus intervals',[236,90,250,8],65,source='V',note='One pass per face, five per traversal, thirteen traversals.',tags=['236','90','250','8'])
for n in (9100,33280,68900,185120):
    add('C'+str(n),'24','Candidate correction '+str(n),[n],status='Operand',note='Independent constant. No automatic correction trigger.')
add('H24','24','Hand and divided rectangle',[7200,21,59,4680],status='Restored',note='59 is uncertain. Final boundary is 7,280 + 4,680.')
add('E0','51a-52a','Reference span',[11960],source='F/E',note='Nominal target only.')
eclipse=rows('eclipse_source.csv')
E=[177]*23
for i in [3,13,19]: E[i-1]=148
for i in [6,14]: E[i-1]=178
add('E1','53a-58a,51b-58b','Three lunar interval blocks',E,3,source='F/E',status='Restored',note='Edited sequence. Asterisks in eclipse_source.csv preserve editorial marks. No automatic +2.')
add('M1','58-59','Ten intervals of 78',[78],10,(13,9),'F/M')
add('R60','60','Conflict scene',note='Read-only illustration. No agreed numeric transition in this model.')
for p,side,b,r in [(61,'L',[4,6,14,13,15,1],[4,6,0,11,3,0]),(61,'R',[4,6,9,16,10,1],[4,6,1,9,15,0]),(62,'L',[4,6,7,12,4,10],[4,6,11,10,7,2]),(62,'R',[4,6,9,15,12,19],[4,6,1,9,15,0]),(69,'',[4,5,19,13,12,8],[4,6,1,0,13,10])]:
    for color,v in [('black',b),('red',r)]+([('variant',b[:-1]+[9])] if p==69 else []):
        num=sum(x*w for x,w in zip(v,[2880000,144000,7200,360,20,1]))
        add('S'+str(p)+side+color[0],str(p),('Serpent '+side+' '+color).replace('  ',' '),[num],source='M/F',status='Operand',note='Separate input. Final digit 8 or 9 retained as alternatives.' if p==69 and color!='red' else 'Separate input. No shared epoch assumed.',digits=v)
for j,n in enumerate([1538342,1535004,1268540,1234220,1272544,1272921]):
    add('REF'+str(j+1),('31a,' if j in (0,2,4) else '')+'62-63','Reference number '+str(n),[n],status='Operand',note='Compare the reference sets without adding them together.')
add('Q91','63-64','Twenty steps of 91',[91],20)
add('Q4','63-64,69-73','Four blocks of 1,820',[1820],4,status='Model',note='Common boundary shared by the 91 and 65 schedules.')
A=[9,5,1,10,6,2,11,7,3,12,8,4,13]
B=[11,13,11,1,8,6,4,2,13,6,6,8,2]
add('AB','65-69','Two 91 blocks · A then B',A+B,1,(3,5),note='Upper series in the commentary.')
add('BA','65-69','Two 91 blocks · B then A',B+A,1,(13,3),note='Printed order. The editor also proposes exchange.')
add('BAalt','65-69','Alternate order · A then B',A+B,1,(13,3),status='Restored')
add('W','71-73','Twenty-eight positions of 13',[13],28,status='Restored',note='Commentary grouping with markers 4, 11, 18 and 25.')
add('T65','69-73','Twenty-eight strides of 65',[65],28,(4,12),'F/M')
add('T54','69-73','Thirteen strides of 54',[54],13,(9,14))
add('T702','69-73','Twenty steps of 702',[702],20,(9,14))
add('T7280','70-71','Fifteen steps of 7,280',[7280],15)
add('G70','70','F70C · shifted input',[1567332,-18],source='G',status='Model',note='Load from zero. Second instruction shifts to the selected 1 Pop origin. The written date and computed date differ.')
add('G122','70','Companion distances',[122,138],source='G/F',status='Model',note='Two complementary distances. Test from 4 Eb.')
add('FLOOD','74','5.1.0 distance',[1820],1,(4,12),'F/G',note='The 4 Eb reference is contextual. See the separate boundary experiment.')
add('SEAM','70,74,25-28','Boundary experiment',[1820,1,365,365,365,365],1,(4,12),'G/L/U','Model','Load shifted F70C. Read outgoing Eb after 1,820, then advance once to Ben. The numbered result is a prediction.')
add('Y52','25-28','Annual walk',[365],52,(5,13),'L/U','Model','Starts at the model boundary after the +1 instruction.')
add('Y4','25-28,31b-35b','Move bearer, retain numeral',[4745],4,(10,13),'L','Model','Thirteen annual steps. Directly compare with the short stride.')
add('Y13','25-28','Move numeral, retain bearer',[14600],13,(10,13),'U','Model','Forty annual steps. Together with Y4 gives 53 annual steps.')
def end(key,loc,w,k,c,s,title,status='Edition',note=''):
    add(key,loc,title,w,k,(c,s),'F',status,note)
end('U29','29a-30a',[13]*5,4,11,8,'Five intervals of 13')
add('U30','30a-31a','Separated red and black entries',note='No unique traversal selected.')
add('U31','31a-32a','Eight blocks of 91',[91],8,status='Model',note='A generated ladder to 728. Compare the shared constants on 62–63.')
end('U32','32a-39a',[11,28,12,26,12,19,5,1,20,12,6,8,5,7,12,5,8,11],1,1,0,'Eighteen restored subdivisions','Restored','Uncertain 208. The possible missing 52 is withheld.')
end('U40','40a-41a',[7,4,4,2,1,8],10,10,20,'Six intervals to 26')
end('U42','42a-44a',[3,2,2,6,2,2,2,7],10,13,10,'Eight intervals to 26')
for n in (728,1092,1820,3640): add('U45x'+str(n),'45a','Multiple of 364 · '+str(n),[n],status='Operand')
end('B29','29b-30b',[13]*4,5,3,14,'Four intervals of 13')
end('B30','30b-31b',[65],4,8,10,'Four starts 65 apart')
for long in [False,True]:
    add('LIFT' if long else 'ROW','31b-35b','Eight positions · '+('lifted' if long else 'short'),[9,9,9,2,4,9,4,4699 if long else 19],4,(10,13),'L','Model','Seven internal gaps. Last jump chosen to reach the next row. Row 3 uses edited 10 in place of 11.')
end('B35','35b-37b',[11,6,9,4,7,9,6],5,1,17,'Seven intervals to 52')
end('B38','38b-41b',[16,8,11,10,1,12,6,12,11,11,6],5,6,19,'Double traversal of 260')
end('B41','41b-43b',[12,7,6,21,6],5,6,17,'Five intervals to 52')
add('M2','43b-44b','Mars boundaries',[78],10,(3,8),'M/F')
add('M3','44b-45b','Mars subdivisions',[19,19,19,21],10,(3,8),'M/F','Model','Subdivision repeated from the M2 origin for comparison.')
end('D29','29c-30c',[16,16,16,17],4,3,14,'Three equal jumps and one extra')
end('D30','30c-33c',[13]*9,20,11,20,'Twenty passes of 117')
end('D33','33c-39c',[9,11,20,10,15],4,13,20,'Five intervals to 65')
end('D40','40c-41c',[10,10,10,10,3,9],5,1,20,'Six intervals to 52')
end('D42','42c-45c',[17]+[8]*6,4,13,3,'One long step and six eights')
add('LINK','70,74,25-28,31b-35b','F70C to the four rows',[1820,1]+[1460]*11+programs['LIFT']['word']*4,1,(4,12),'G/L/U','Model','Test path. After the boundary, eleven steps of 1,460 select 10 Ben. Then replay all four rows.')
add('DIFF','24,31b-35b,44b','Difference of the two row strides',[4680],1,source='L/F/U',status='Model',note='Add the difference to the short row, or subtract it from the long row.')
add('JOIN','24,63-64,69-73','Compose four blocks and a row difference',[1820]*4+[4680],source='U/F/L',status='Model',note='Reaches 11,960. This is a cross-table calculation.')
add('SYNC','22a-23a,43b-44b,69-73','Common boundary at 702',[39]*18,source='B/F/M',status='Model',note='18 × 39 = 9 × 78 = 13 × 54. Relative offsets only.')
programs['A19'].update(status='Restored',note='Published 26 + 26. The second sign misses all five printed labels by three. Compare ALT19, RAW19 and SPLIT19.')
programs['A35']['note']='Last column of row 5 predicts 12 Ben. The printed computation gives 12 Men.'
add('RAW19','10b','Reported black intervals',[22,22],1,(13,10),'B/F','Operand','One row only. No 52 closure imposed.')
add('ALT19','10b','Thompson alternative',[29,23],5,(13,10),'B','Restored','Fits middle signs while changing the numeral.')
add('SPLIT19','10b','Separate sign and numeral timing',[169,-117],5,(13,10),'U','Model','Experimental equivalent of sign 29 and coefficient 26 at first stop. Signed return keeps row total 52.')
add('P31','31a','Large F31 operand',[2804100],source='F',status='Operand',note='Direct reading. Compare with BUILD31 and ALT31.')
add('BUILD31','31a,31b-35b','Build the F31 operand',[18980]*147+[4680]*3,source='F/L/U',status='Model',note='147 lifted circuits plus the difference at the Lamat row. Compare the three final registers with P31.')
add('ALT31','31a,69-73','Second F31 expression',[14040]*200+[-3900],source='F',status='Model',note='Alternate arithmetic proposed by Förstemann.')
add('M19','59','Higher Mars ladder',[780],19,(13,9),'F',note='Nineteen multiples to 14,820.')
detail='''Opening damage. Two lost records remain unresolved.
Four short programs use the same 52-unit row width with different internal subdivisions.
A07 divides a 52-unit row into five movements.
Begin the long upper word. A14 and A24 use separate lower programs.
A14 and A15 overlap in the middle register. Lower A24 and A25 have different row widths.
A15 gives way to A16. A25 and A26 change from 65 to 52 below.
Three independent words reach 52 at the row boundary.
Two jumps of 26 in the middle. Six lower jumps also give 52.
The middle and lower words give 65 and 26 respectively.
A08 gives way to A09. Compare the two starts of A29.
A20 continues below A09. Both tracks of A29 share an interval word.
Two starts of A10. A21 and A30 have different lengths.
A11 bisects 52. The lower A31 closes at 26.
Compare uniform A12 with irregular A22. Both return at 52.
A12 and A13 meet above the restored A23. A32 bisects the 52 width.
Start of the later picture group. A34 supplies signs without a numerical program.
Compare restored A39 and A40 with the lower A47 and A48.
A35 starts in the upper register. Two adjoining lower sequences share 52.
A35 moves to A36. Check the middle and lower transitions separately.
Five thirteens above. A43 and A50 both close rows at 52.
A36 moves to A37. The middle program spans 26.
A38 begins across two faces. A45 has four equal gaps.
End of A38. A46 closes a 65 row and A52 closes a 52 row.
Venus entry and correction constants. The hand and divided field have an uncertain reading.
Eb → Ben · east. Signature 9 and damaged 7 at 13–14. Frame candidate 6. Proposed field 2.
Kaban → Etznab · north. Signature 7 and 16 at 15–16. Frame candidate 8. Proposed field 3.
Ik → Akbal · west. Signature 11 and 5 at 14–15. Frame candidate 6. Proposed field 4.
Manik → Lamat · south. Signature 6 and 6 at 15–16. Frame candidate 6. Proposed field 1.
Three entrances. Middle and lower tracks begin at 3 Ix and diverge.
Compare the 65 row in the upper and lower registers with the four starts in the middle.
Compare the 2,804,100 operand in register a with the fourth-row difference in register b. Three other inputs recur on F62–63.
A damaged upper span crosses the central four-row table and lower 117 word.
The lower track switches from 117 to 65. Keep the middle selector independent.
Test the shared eight-position word against the parallel upper and lower schedules.
Transition between the four-row program and seven intervals to 52.
Upper reconstruction continues over the 52 and 65 schedules.
Middle word ends. The lower program continues across the next two faces.
Five repetitions of 104 start in the middle register.
End of the 208 reconstruction and the lower 65 series.
Upper and lower programs give 26 and 52, with different internal boundaries.
The middle register changes from 104 to 52.
New upper 26 program and lower 65 program.
The middle register enters the 78 series, comparable to F22–23 and F58–59.
The 78 series meets its 19, 19, 19, 21 subdivision. Check the 702 boundary.
Upper multiples of 364, middle Mars subdivision and lower 65 word. Last numbered face.
First Venus pass. Across the fold is F74.
Second Venus pass. Across the fold is F73.
Third Venus pass. Across the fold is F72.
Fourth Venus pass. Across the fold is F71.
Fifth Venus pass closes 2,920. Repeat the five-face traversal thirteen times.
Upper reference table. Lower lunar entries 31–36.
Upper reference table. Lower lunar entries 37–40.
Lunar entries 1–6 above and 41–45 below.
Lunar entries 7–13 above and 46–50 below.
Lunar entries 14–18 above and 51–58 below.
Lunar entries 19–22 above and 59–62 below.
Lunar entries 23–26 above and 63–67 below.
Lunar entries 27–30 above and 68–69 below. A new 78 schedule begins.
Continuation of the 78 schedule. Ten intervals span 780.
Conflict illustration. Read without writing a numeric value.
Two serpents, each with black and red positional operands.
Two further serpents and the beginning of the reference set.
Reference numbers and the 91 ladder. Three values correspond to the F31a group.
Complete the 91 schedule. Compare its 1,820 endpoint with F69–73.
Two 182 schedules begin. Compare AB and BA without combining their epochs.
Read the first and second 91-unit lists in the two series.
Middle of the paired schedules. Equal block sums allow order exchange at endpoints.
Test whether exchanging the two lists preserves internal positions.
Final paired schedules, fifth serpent and the 54 and 65 ladders. Preserve both digit variants.
F70C anchor and two sets of distances. Test 122 and 138 independently of the epoch shift.
Two ladders meet the 28-group layout. Four groups on this face in the historical ordering.
Fourteen groups in the upper layout. Compare the 7-group separation of markers.
Ten remaining groups. Compare 54, 702 and 14,040 with the other ladder.
Flood image. Keep four sky fields distinct from five text columns. The next numbered face is F25.'''.splitlines()
assert len(detail)==74
for f in faces:
    n=int(f['id'][1:]) if f['id'][0]=='F' else 0
    f['role']=('Spacer' if not n else 'Interval programs' if n<24 else 'Venus entry' if n==24 else 'Bearer dispatch' if n<=28 else 'Three registers' if n<=45 else 'Venus table' if n<=50 else 'Lunar intervals' if n<=58 else 'Mars series' if n==59 else 'Scene' if n==60 else 'Serpent inputs' if n<=64 else 'Paired schedules' if n<=68 else 'Distance ladders' if n<=73 else 'Flood boundary')
    f['detail']=detail[n-1] if n else 'Unnumbered face. Navigation only. Preserve all registers.'
    f['sources']=' '.join(sorted({s for k in f['keys'] for s in programs[k]['source'].split('/')}|{'K'}))
    f['live']=sum(bool(programs[k]['word']) for k in f['keys'])
    assert not n or f['keys']
write('CRAM_Face_Map.csv',[{**f,'keys':' '.join(f['keys'])} for f in faces])
write('programs.csv',[{k:' '.join(str(x) for x in v) if type(v) in (list,tuple) else v for k,v in p.items()} for p in programs.values()])
save('atlas.json',dict(days=days,faces=faces,programs=programs))
