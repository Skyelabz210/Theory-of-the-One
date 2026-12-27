/* natal_replay.c -- N10: the contract-side state machine (CRAM instance contract, AGENTS.md of Theory-of-the-One) compiled in C on GMP,
   replaying a recorded tape of the Python engine's steps and checking every read.

   There is no gmp.h on this machine: the runtime library libgmp.so.10 is linked and the prototypes it needs are declared here.
   Build : gcc -O2 -o natal_replay natal_replay.c -l:libgmp.so.10
   Run   : natal_replay tape.txt            (controls first, then the tape; prints one line per measurement)
   Tape  : first line  "T <tag> <number of sisters> s1 s2 ..."  (extension lanes 17, 19 are always present)
           I rid x                      ingest x (rung bound, admission)
           O op out a b const la lb     one step on every tray: op 0 add 1 sub 2 mul 3 addi 4 muli 5 neg; la, lb = lifts of each operand first
           G rid sign                   sign read (admission, then the winding of the active pair, one subtraction); sign expected
           C rid q L cell               cell read (two transductions through the declared sister q L); cell expected
   Rules kept: no floating point; no Garner / mixed radix; the inverse is mpz_invert of M/d mod a (the contract's pow(M // d, -1, a));
   K is derived at every read (one subtraction on the active pair) and never stored.
*/
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

typedef struct { int _mp_alloc; int _mp_size; unsigned long *_mp_d; } __mpz_struct;
typedef __mpz_struct mpz_t[1];
typedef __mpz_struct *mpz_ptr;
typedef const __mpz_struct *mpz_srcptr;
extern void __gmpz_init(mpz_ptr);
extern void __gmpz_clear(mpz_ptr);
extern void __gmpz_set(mpz_ptr, mpz_srcptr);
extern void __gmpz_set_ui(mpz_ptr, unsigned long);
extern void __gmpz_set_si(mpz_ptr, long);
extern int __gmpz_set_str(mpz_ptr, const char *, int);
extern void __gmpz_add(mpz_ptr, mpz_srcptr, mpz_srcptr);
extern void __gmpz_sub(mpz_ptr, mpz_srcptr, mpz_srcptr);
extern void __gmpz_mul(mpz_ptr, mpz_srcptr, mpz_srcptr);
extern void __gmpz_mul_si(mpz_ptr, mpz_srcptr, long);
extern void __gmpz_neg(mpz_ptr, mpz_srcptr);
extern void __gmpz_mod(mpz_ptr, mpz_srcptr, mpz_srcptr);
extern void __gmpz_fdiv_q(mpz_ptr, mpz_srcptr, mpz_srcptr);
extern void __gmpz_divexact(mpz_ptr, mpz_srcptr, mpz_srcptr);
extern int __gmpz_cmp(mpz_srcptr, mpz_srcptr);
extern int __gmpz_cmp_si(mpz_srcptr, long);
extern int __gmpz_cmp_ui(mpz_srcptr, unsigned long);
extern void __gmpz_gcd(mpz_ptr, mpz_srcptr, mpz_srcptr);
extern int __gmpz_invert(mpz_ptr, mpz_srcptr, mpz_srcptr);
extern unsigned long __gmpz_fdiv_ui(mpz_srcptr, unsigned long);
#define mpz_init __gmpz_init
#define mpz_clear __gmpz_clear
#define mpz_set __gmpz_set
#define mpz_set_ui __gmpz_set_ui
#define mpz_set_si __gmpz_set_si
#define mpz_set_str __gmpz_set_str
#define mpz_add __gmpz_add
#define mpz_sub __gmpz_sub
#define mpz_mul __gmpz_mul
#define mpz_mul_si __gmpz_mul_si
#define mpz_neg __gmpz_neg
#define mpz_mod __gmpz_mod
#define mpz_fdiv_q __gmpz_fdiv_q
#define mpz_divexact __gmpz_divexact
#define mpz_cmp __gmpz_cmp
#define mpz_cmp_si __gmpz_cmp_si
#define mpz_cmp_ui __gmpz_cmp_ui
#define mpz_gcd __gmpz_gcd
#define mpz_invert __gmpz_invert
#define mpz_fdiv_ui __gmpz_fdiv_ui
#define SGN(x) (((x)->_mp_size > 0) - ((x)->_mp_size < 0))

#define NL 8
#define MAXS 16
static const unsigned long LANEMOD[NL] = {2, 3, 5, 7, 11, 13, 17, 19};
static mpz_t MM, A_ADJ, A_LOW, T1, T2, T3, T4;
static int nsis;
static mpz_t SISMOD[MAXS];
static int GTAG = 1;

typedef struct { mpz_t mod, val; int tag; } Rd;
typedef struct { Rd lane[NL]; Rd g, adj, low; Rd sis[MAXS]; Rd star[3]; int nstar; int tag; } St;

static int ntr(const St *s) { return NL + 3 + nsis + s->nstar; }
static Rd *tr(St *s, int i) {
    if (i < NL) return &s->lane[i];
    i -= NL;
    if (i == 0) return &s->g;
    if (i == 1) return &s->adj;
    if (i == 2) return &s->low;
    i -= 3;
    if (i < nsis) return &s->sis[i];
    return &s->star[i - nsis];
}
static St *st_new(void) {
    St *s = (St *)calloc(1, sizeof(St));
    int i;
    for (i = 0; i < NL; i++) { mpz_init(s->lane[i].mod); mpz_init(s->lane[i].val); mpz_set_ui(s->lane[i].mod, LANEMOD[i]); }
    mpz_init(s->g.mod); mpz_init(s->g.val); mpz_set(s->g.mod, MM);
    mpz_init(s->adj.mod); mpz_init(s->adj.val); mpz_set(s->adj.mod, A_ADJ);
    mpz_init(s->low.mod); mpz_init(s->low.val); mpz_set(s->low.mod, A_LOW);
    for (i = 0; i < nsis; i++) { mpz_init(s->sis[i].mod); mpz_init(s->sis[i].val); mpz_set(s->sis[i].mod, SISMOD[i]); }
    for (i = 0; i < 3; i++) { mpz_init(s->star[i].mod); mpz_init(s->star[i].val); }
    return s;
}
static void st_free(St *s) {
    int i;
    if (!s) return;
    for (i = 0; i < NL; i++) { mpz_clear(s->lane[i].mod); mpz_clear(s->lane[i].val); }
    mpz_clear(s->g.mod); mpz_clear(s->g.val); mpz_clear(s->adj.mod); mpz_clear(s->adj.val); mpz_clear(s->low.mod); mpz_clear(s->low.val);
    for (i = 0; i < nsis; i++) { mpz_clear(s->sis[i].mod); mpz_clear(s->sis[i].val); }
    for (i = 0; i < 3; i++) { mpz_clear(s->star[i].mod); mpz_clear(s->star[i].val); }
    free(s);
}
static St *st_copy(const St *a) {
    St *s = st_new();
    int i, n = ntr(a);
    for (i = 0; i < n; i++) {
        Rd *d = tr(s, i), *r = tr((St *)a, i);
        mpz_set(d->mod, r->mod); mpz_set(d->val, r->val); d->tag = r->tag;
    }
    s->nstar = a->nstar; s->tag = a->tag;
    return s;
}
static void put(Rd *r, mpz_srcptr x, int tag) { mpz_mod(r->val, x, r->mod); r->tag = tag; }
static void pair(St *s, Rd **G, Rd **A) {
    if (s->nstar) { *G = &s->star[0]; *A = &s->star[1]; } else { *G = &s->g; *A = &s->adj; }
}
/* the signed member of a class mod n, into out */
static void signed_cls(mpz_ptr out, mpz_srcptr c, mpz_srcptr n) {
    mpz_add(T4, c, c);
    mpz_set(out, c);
    if (mpz_cmp(T4, n) >= 0) mpz_sub(out, c, n);
}
static void ksigned(St *s, mpz_ptr k) {     /* K over the active pair: (g - s) mod (P + 1), signed; one subtraction */
    Rd *G, *A;
    pair(s, &G, &A);
    mpz_sub(T3, G->val, A->val);
    mpz_mod(T3, T3, A->mod);
    signed_cls(k, T3, A->mod);
}
static int inside(mpz_srcptr k, mpz_srcptr P) {   /* -P // 2 < k < P // 2 (floor divisions) */
    int r;
    mpz_neg(T1, P);
    mpz_set_ui(T2, 2);
    mpz_fdiv_q(T1, T1, T2);
    r = mpz_cmp(T1, k) < 0;
    mpz_fdiv_q(T1, P, T2);
    return r && mpz_cmp(k, T1) < 0;
}
/* admission: 0 ok, 1 O8 (source / event binding), 2 T05 (lock), 3 T03f (defect) */
static int admit(St *s) {
    int i, j, n = ntr(s), nv = 0;
    Rd *views[MAXS + 6], *G, *A;
    mpz_t d, t, kappa;
    int rc = 0;
    for (i = 0; i < n; i++) if (tr(s, i)->tag != s->tag) return 1;
    for (i = 0; i < 6; i++) if (mpz_cmp_ui(s->lane[i].val, mpz_fdiv_ui(s->g.val, LANEMOD[i]))) return 2;
    for (i = 0; i < nsis; i++) views[nv++] = &s->sis[i];
    views[nv++] = &s->lane[6]; views[nv++] = &s->lane[7]; views[nv++] = &s->low;
    if (s->nstar) views[nv++] = &s->star[2];
    mpz_init(d); mpz_init(t); mpz_init(kappa);
    for (i = 0; i < nv && !rc; i++) {
        mpz_gcd(d, MM, views[i]->mod);
        mpz_sub(t, views[i]->val, s->g.val); mpz_mod(t, t, d);
        if (SGN(t)) rc = 2;
    }
    for (i = 0; i < nv && !rc; i++) for (j = i + 1; j < nv && !rc; j++) {
        mpz_gcd(d, views[i]->mod, views[j]->mod);
        mpz_sub(t, views[i]->val, views[j]->val); mpz_mod(t, t, d);
        if (SGN(t)) rc = 2;
    }
    if (!rc && s->nstar) {
        mpz_mod(t, s->star[0].val, s->g.mod); if (mpz_cmp(t, s->g.val)) rc = 2;
        mpz_mod(t, s->star[0].val, s->adj.mod); if (mpz_cmp(t, s->adj.val)) rc = 2;
    }
    if (!rc) {
        pair(s, &G, &A);
        mpz_sub(t, G->val, A->val); mpz_mod(t, t, G->mod); signed_cls(kappa, t, G->mod);
        for (i = 0; i < nv && !rc; i++) {
            mpz_mul(t, A->mod, kappa); mpz_sub(t, views[i]->val, t); mpz_sub(t, t, A->val); mpz_mod(t, t, views[i]->mod);
            if (SGN(t)) rc = 3;
        }
    }
    mpz_clear(d); mpz_clear(t); mpz_clear(kappa);
    return rc;
}
static void ingest(St *s, mpz_srcptr x, int tag) {
    mpz_t P, q, half, k;
    int i;
    s->tag = tag;
    for (i = 0; i < NL; i++) put(&s->lane[i], x, tag);
    put(&s->g, x, tag); put(&s->adj, x, tag); put(&s->low, x, tag);
    for (i = 0; i < nsis; i++) put(&s->sis[i], x, tag);
    mpz_init(P); mpz_init(q); mpz_init(half); mpz_init(k);
    mpz_set(P, MM);
    for (;;) {
        mpz_fdiv_q(q, x, P);
        if (inside(q, P)) break;
        mpz_add(half, P, MM); mpz_set_ui(half, 1); mpz_add(half, half, P); mpz_mul(P, P, half);   /* P *= P + 1 */
    }
    s->nstar = 0;
    if (mpz_cmp(P, MM)) {
        s->nstar = 3;
        mpz_set(s->star[0].mod, P);
        mpz_set_ui(half, 1); mpz_add(s->star[1].mod, P, half); mpz_sub(s->star[2].mod, P, half);
        for (i = 0; i < 3; i++) put(&s->star[i], x, tag);
    }
    mpz_clear(P); mpz_clear(q); mpz_clear(half); mpz_clear(k);
}
static St *lifted(St *a) {          /* P' = P (P + 1); the three readings of the next star from the active pair and K */
    Rd *G, *A;
    St *s = st_copy(a);
    mpz_t k, P, one, b, u, v;
    int i;
    mpz_init(k); mpz_init(P); mpz_init(one); mpz_init(b); mpz_init(u); mpz_init(v);
    ksigned(a, k);
    pair(a, &G, &A);
    mpz_mul(P, G->mod, A->mod);
    mpz_set_ui(one, 1);
    for (i = 0; i < 3; i++) {
        if (i == 0) mpz_set(b, P); else if (i == 1) mpz_add(b, P, one); else mpz_sub(b, P, one);
        mpz_mod(u, G->val, b); mpz_mod(v, G->mod, b); mpz_mod(T1, k, b); mpz_mul(v, v, T1); mpz_add(u, u, v);
        mpz_set(s->star[i].mod, b); put(&s->star[i], u, a->tag);
    }
    s->nstar = 3;
    mpz_clear(k); mpz_clear(P); mpz_clear(one); mpz_clear(b); mpz_clear(u); mpz_clear(v);
    return s;
}
static int sign_read(St *s) {
    mpz_t k;
    Rd *G, *A;
    int r;
    mpz_init(k);
    if (admit(s)) { fprintf(stderr, "admission refused at a sign read\n"); exit(3); }
    ksigned(s, k);
    if (SGN(k)) r = SGN(k);
    else { pair(s, &G, &A); r = SGN(G->val) ? 1 : 0; }
    mpz_clear(k);
    return r;
}
/* ---- transduction through the covering sister (cached per target) ---- */
typedef struct { mpz_t b, d, a, inv, Mb, amod; int kind, idx, where; } TC;   /* where: 0 sis, 1 lane, 2 adj, 3 low */
static TC tcs[64];
static int ntc = 0;
static TC *tc_get(mpz_srcptr b) {
    int i, j;
    mpz_t g, h, c, r;
    for (i = 0; i < ntc; i++) if (!mpz_cmp(tcs[i].b, b)) return &tcs[i];
    TC *t = &tcs[ntc++];
    mpz_init(t->b); mpz_init(t->d); mpz_init(t->a); mpz_init(t->inv); mpz_init(t->Mb); mpz_init(t->amod);
    mpz_set(t->b, b);
    mpz_init(g); mpz_init(h); mpz_init(c); mpz_init(r);
    mpz_gcd(g, MM, b); mpz_divexact(h, b, g);
    mpz_mod(t->Mb, MM, b);
    if (!mpz_cmp_ui(h, 1)) { t->kind = 0; }
    else {
        t->kind = -1;
        for (j = 0; j < nsis + 4 && t->kind < 0; j++) {
            mpz_srcptr am; int where, idx;
            if (j < nsis) { am = SISMOD[j]; where = 0; idx = j; }
            else if (j == nsis) { mpz_set_ui(c, 17); am = c; where = 1; idx = 6; }
            else if (j == nsis + 1) { mpz_set_ui(c, 19); am = c; where = 1; idx = 7; }
            else if (j == nsis + 2) { am = A_ADJ; where = 2; idx = 0; }
            else { am = A_LOW; where = 3; idx = 0; }
            mpz_gcd(g, MM, am); mpz_divexact(r, am, g); mpz_mod(r, r, h);
            if (!SGN(r)) { t->kind = 1; t->where = where; t->idx = idx; mpz_set(t->amod, am); mpz_set(t->d, g); mpz_divexact(t->a, am, g); }
        }
        if (t->kind < 0) { fprintf(stderr, "readability gate: no single sister reads the target\n"); exit(4); }
        if (mpz_cmp_ui(t->a, 1)) {
            mpz_divexact(c, MM, t->d);
            if (!mpz_invert(t->inv, c, t->a)) { fprintf(stderr, "no inverse\n"); exit(5); }
        }
    }
    mpz_clear(g); mpz_clear(h); mpz_clear(c); mpz_clear(r);
    return t;
}
static int readable(mpz_srcptr b) {     /* the contract's readable(): one sister covers h_b */
    mpz_t g, h, c, r;
    int j, ok = 0;
    mpz_init(g); mpz_init(h); mpz_init(c); mpz_init(r);
    mpz_gcd(g, MM, b); mpz_divexact(h, b, g);
    if (!mpz_cmp_ui(h, 1)) ok = 1;
    for (j = 0; j < nsis + 4 && !ok; j++) {
        mpz_srcptr am;
        if (j < nsis) am = SISMOD[j]; else if (j == nsis) { mpz_set_ui(c, 17); am = c; } else if (j == nsis + 1) { mpz_set_ui(c, 19); am = c; } else if (j == nsis + 2) am = A_ADJ; else am = A_LOW;
        mpz_gcd(g, MM, am); mpz_divexact(r, am, g); mpz_mod(r, r, h);
        if (!SGN(r)) ok = 1;
    }
    mpz_clear(g); mpz_clear(h); mpz_clear(c); mpz_clear(r);
    return ok;
}
static void transduce(St *s, mpz_srcptr b, mpz_ptr out) {   /* X mod b from the shell view and one winding class; X never formed */
    TC *t = tc_get(b);
    mpz_t q;
    Rd *sr;
    mpz_mod(out, s->g.val, b);
    if (t->kind == 0) return;
    mpz_init(q);
    if (t->where == 0) sr = &s->sis[t->idx]; else if (t->where == 1) sr = &s->lane[t->idx]; else if (t->where == 2) sr = &s->adj; else sr = &s->low;
    if (!mpz_cmp_ui(t->a, 1)) mpz_set_ui(q, 0);
    else {
        mpz_sub(q, sr->val, s->g.val);
        mpz_divexact(q, q, t->d);
        mpz_mul(q, q, t->inv);
        mpz_mod(q, q, t->a);
    }
    mpz_mod(q, q, b);
    mpz_mul(q, q, t->Mb);
    mpz_add(out, out, q);
    mpz_mod(out, out, b);
    mpz_clear(q);
}
/* ---- one step on every tray ---- */
static St *step(St *a, St *b, int op, mpz_srcptr c) {
    St *s = st_copy(a);
    int i, n = ntr(a);
    mpz_t v;
    mpz_init(v);
    for (i = 0; i < n; i++) {
        Rd *x = tr(a, i), *y = b ? tr(b, i) : NULL, *o = tr(s, i);
        switch (op) {
        case 0: mpz_add(v, x->val, y->val); break;
        case 1: mpz_sub(v, x->val, y->val); break;
        case 2: mpz_mul(v, x->val, y->val); break;
        case 3: mpz_add(v, x->val, c); break;
        case 4: mpz_mul(v, x->val, c); break;
        default: mpz_neg(v, x->val); break;
        }
        mpz_mod(o->val, v, o->mod);
    }
    mpz_clear(v);
    return s;
}
static St *step_add(St *a, long v) {   /* the Update Law step: the pair lifts itself first, then every tray moves by the same map */
    St *st = a, *nx;
    mpz_t k, q, vv;
    Rd *G, *A;
    int owned = 0, i;
    mpz_init(k); mpz_init(q); mpz_init(vv);
    for (;;) {
        ksigned(st, k);
        pair(st, &G, &A);
        mpz_set_si(vv, v); mpz_add(q, G->val, vv); mpz_fdiv_q(q, q, G->mod); mpz_add(q, q, k);
        if (inside(q, G->mod)) break;
        nx = lifted(st); if (owned) st_free(st); st = nx; owned = 1;
    }
    nx = st_copy(st);
    for (i = 0; i < ntr(nx); i++) { Rd *r = tr(nx, i); mpz_set_si(vv, v); mpz_add(q, r->val, vv); mpz_mod(r->val, q, r->mod); }
    if (owned) st_free(st);
    mpz_clear(k); mpz_clear(q); mpz_clear(vv);
    if (admit(nx)) { fprintf(stderr, "step_add refused\n"); exit(6); }
    return nx;
}
static void plus1(Rd *r) { mpz_set_ui(T1, 1); mpz_add(T2, r->val, T1); mpz_mod(r->val, T2, r->mod); }
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + 1e-9 * t.tv_nsec; }
static int gcd_is_1(mpz_srcptr a) { mpz_gcd(T1, MM, a); return !mpz_cmp_ui(T1, 1); }

static void controls(void) {
    int i, rc = 1;
    long x;
    mpz_t big, bx;
    St *base, *other, *m, *mv, *moved;
    int a = -1, caught = 0, total = 0;
    static unsigned char seen[30030];
    int distinct = 0;
    for (x = 0; x < 30030; x++) { long key = (((((x % 2) * 3 + x % 3) * 5 + x % 5) * 7 + x % 7) * 11 + x % 11) * 13 + x % 13; if (!seen[key]) { seen[key] = 1; distinct++; } }
    printf("control distinct primary tuples %d\n", distinct);
    mpz_init(big); mpz_init(bx);
    base = st_new(); mpz_set_si(bx, 12345); ingest(base, bx, 1); if (admit(base)) { printf("control base refused\n"); exit(7); }
    for (i = 0; i < nsis; i++) { mpz_gcd(T1, MM, SISMOD[i]); if (mpz_cmp_ui(T1, 1) > 0) { a = i; break; } }
    m = st_copy(base); plus1(&m->sis[a]);
    printf("control T05 incompatible pair refused %d\n", admit(m) == 2); st_free(m);
    moved = step_add(base, 1);
    mv = st_copy(moved); mpz_set(mv->sis[a].val, base->sis[a].val);
    printf("control T08b single-tray step refused %d\n", admit(mv) == 2); st_free(mv); st_free(moved);
    other = st_new(); mpz_set_si(bx, 54321); ingest(other, bx, 2);
    {
        int okc = 1, cnt = 0;
        m = st_copy(base); mpz_set(m->adj.val, other->adj.val); m->adj.tag = 2; okc &= (admit(m) == 1); cnt++; st_free(m);
        m = st_copy(base); mpz_set(m->low.val, other->low.val); m->low.tag = 2; okc &= (admit(m) == 1); cnt++; st_free(m);
        for (i = 0; i < nsis; i++) if (gcd_is_1(SISMOD[i])) { m = st_copy(base); mpz_set(m->sis[i].val, other->sis[i].val); m->sis[i].tag = 2; okc &= (admit(m) == 1); cnt++; st_free(m); }
        for (i = 6; i < 8; i++) { mpz_set_ui(T3, LANEMOD[i]); if (gcd_is_1(T3)) { m = st_copy(base); mpz_set(m->lane[i].val, other->lane[i].val); m->lane[i].tag = 2; okc &= (admit(m) == 1); cnt++; st_free(m); } }
        printf("control O8 foreign splice refused %d (%d splices)\n", okc, cnt);
    }
    st_free(other);
    /* T03f: off-by-one defect mutants on every d = 1 reading, same source; only the defect check can catch them */
    for (i = 0; i < 2062 + 34; i++) {
        St *st = st_new();
        int j, ns;
        if (i < 2062) mpz_set_si(bx, -100000 + 97 * (long)i);
        else { int n = 9 + 3 * ((i - 2062) / 2); mpz_set_ui(bx, 10); mpz_set_ui(big, 10); { unsigned long e = n; mpz_set_ui(bx, 1); while (e--) mpz_mul_si(bx, bx, 10); } if ((i - 2062) % 2) mpz_neg(bx, bx); }
        ingest(st, bx, 1);
        /* mutants: adj, low, every coprime sister, every coprime extension lane, every star reading */
        {
            St *mu[64]; int nm = 0;
            mu[nm] = st_copy(st); plus1(&mu[nm]->adj); nm++;
            mu[nm] = st_copy(st); plus1(&mu[nm]->low); nm++;
            for (j = 0; j < nsis; j++) if (gcd_is_1(SISMOD[j])) { mu[nm] = st_copy(st); plus1(&mu[nm]->sis[j]); nm++; }
            for (j = 6; j < 8; j++) { mpz_set_ui(T3, LANEMOD[j]); if (gcd_is_1(T3)) { mu[nm] = st_copy(st); plus1(&mu[nm]->lane[j]); nm++; } }
            for (j = 0; j < st->nstar; j++) { mu[nm] = st_copy(st); plus1(&mu[nm]->star[j]); nm++; }
            total += nm;
            for (j = 0; j < nm; j++) { int r = admit(mu[j]); if (r == 2 || r == 3) caught++; st_free(mu[j]); }
            ns = nm;
        }
        (void)ns;
        st_free(st);
    }
    printf("control T03f off-by-one caught %d/%d\n", caught, total);
    /* oracle: transduction and boundary read against x mod b, across the first lift, both signs */
    {
        long bs[6] = {23, 37, 89, 178, 260, 11960};
        int bad = 0, nchk = 0;
        long lim = 30030L * 30031L;
        long step = 2 * lim / 2000;
        for (i = 0; i < 4286 + 2001; i++) {
            St *st = st_new();
            long xv;
            int j;
            Rd *G, *A;
            if (i < 4286) xv = -15000 + 7L * i; else xv = -lim + step * (long)(i - 4286);
            mpz_set_si(bx, xv); ingest(st, bx, 1);
            for (j = 0; j < 6; j++) {
                mpz_set_si(big, bs[j]);
                if (readable(big)) { transduce(st, big, T4); mpz_set_si(bx, xv); mpz_mod(T1, bx, big); nchk++; if (mpz_cmp(T4, T1)) bad++; }
            }
            ksigned(st, big); pair(st, &G, &A); mpz_mul(big, big, G->mod); mpz_add(big, big, G->val);
            mpz_set_si(bx, xv); if (mpz_cmp(big, bx)) bad++;
            st_free(st);
        }
        printf("control oracle transduction and boundary read: %d checks, %d disagree\n", nchk, bad);
    }
    st_free(base);
    mpz_clear(big); mpz_clear(bx);
    (void)rc;
}

#define LINEMAX (1 << 22)
int main(int argc, char **argv) {
    FILE *f;
    char *line = (char *)malloc(LINEMAX), *p;
    long nl = 0, i, maxrid = 0;
    int *lastuse;
    St **S;
    long nops = 0, nreads = 0, ncells = 0, bad = 0, nlifts = 0, ningest = 0;
    double t0, t1;
    mpz_init(MM); mpz_init(A_ADJ); mpz_init(A_LOW); mpz_init(T1); mpz_init(T2); mpz_init(T3); mpz_init(T4);
    mpz_set_ui(MM, 30030); mpz_set_ui(A_ADJ, 30031); mpz_set_ui(A_LOW, 30029);
    if (argc < 2) { fprintf(stderr, "usage: natal_replay tape.txt\n"); return 1; }
    f = fopen(argv[1], "r");
    if (!f) { fprintf(stderr, "no tape\n"); return 1; }
    if (!fgets(line, LINEMAX, f)) return 1;
    p = strtok(line, " \n"); /* T */
    p = strtok(NULL, " \n"); GTAG = atoi(p);
    p = strtok(NULL, " \n"); nsis = atoi(p);
    for (i = 0; i < nsis; i++) { p = strtok(NULL, " \n"); mpz_init(SISMOD[i]); mpz_set_str(SISMOD[i], p, 10); }
    /* first pass: last use of every rid */
    {
        long pos = ftell(f);
        while (fgets(line, LINEMAX, f)) { long r; nl++; if (line[0] == 'I' || line[0] == 'G' || line[0] == 'C') { sscanf(line + 2, "%ld", &r); if (r > maxrid) maxrid = r; }
            else if (line[0] == 'O') { long op, out, a, b; sscanf(line + 2, "%ld %ld %ld %ld", &op, &out, &a, &b); if (out > maxrid) maxrid = out; if (a > maxrid) maxrid = a; if (b > maxrid) maxrid = b; } }
        fseek(f, pos, SEEK_SET);
    }
    lastuse = (int *)calloc(maxrid + 2, sizeof(int));
    S = (St **)calloc(maxrid + 2, sizeof(St *));
    for (i = 0; i <= maxrid; i++) lastuse[i] = -1;
    {
        long pos = ftell(f), ln = 0;
        while (fgets(line, LINEMAX, f)) {
            long r, op, out, a, b;
            if (line[0] == 'I' || line[0] == 'G' || line[0] == 'C') { sscanf(line + 2, "%ld", &r); lastuse[r] = ln; }
            else if (line[0] == 'O') { sscanf(line + 2, "%ld %ld %ld %ld", &op, &out, &a, &b); lastuse[out] = ln; lastuse[a] = ln; if (b >= 0) lastuse[b] = ln; }
            ln++;
        }
        fseek(f, pos, SEEK_SET);
    }
    controls();
    fflush(stdout);
    {
        long ln = 0;
        mpz_t x, c, q, L, y1, y2, cell, qL;
        mpz_init(x); mpz_init(c); mpz_init(q); mpz_init(L); mpz_init(y1); mpz_init(y2); mpz_init(cell); mpz_init(qL);
        t0 = now();
        while (fgets(line, LINEMAX, f)) {
            if (line[0] == 'I') {
                long r; char *xs;
                sscanf(line + 2, "%ld", &r);
                xs = strchr(line + 2, ' ') + 1;
                mpz_set_str(x, xs, 10);
                S[r] = st_new(); ingest(S[r], x, GTAG);
                if (admit(S[r])) { fprintf(stderr, "ingest refused\n"); return 8; }
                ningest++;
            } else if (line[0] == 'O') {
                long op, out, a, b, la, lb, k;
                static char cs[200000];
                int n = sscanf(line + 2, "%ld %ld %ld %ld %s %ld %ld", &op, &out, &a, &b, cs, &la, &lb);
                St *sa, *sb = NULL, *res;
                (void)n;
                mpz_set_str(c, cs, 10);
                sa = S[a]; for (k = 0; k < la; k++) { St *nx = lifted(sa); if (k) st_free(sa); sa = nx; nlifts++; }
                if (b >= 0) { sb = S[b]; for (k = 0; k < lb; k++) { St *nx = lifted(sb); if (k) st_free(sb); sb = nx; nlifts++; } }
                res = step(sa, sb, (int)op, c);
                nops++;
                /* the operand keeps its lifted state (the first run's behaviour) */
                if (la) { if (S[a] != sa) { st_free(S[a]); S[a] = sa; } }
                if (b >= 0 && lb) { if (b == a) { st_free(sb); } else { st_free(S[b]); S[b] = sb; } }
                S[out] = res;
            } else if (line[0] == 'G') {
                long r; int sg, got;
                sscanf(line + 2, "%ld %d", &r, &sg);
                got = sign_read(S[r]);
                nreads++;
                if (got != sg) bad++;
            } else if (line[0] == 'C') {
                long r; static char qs[4096], Ls[4096], cs2[4096];
                sscanf(line + 2, "%ld %s %s %s", &r, qs, Ls, cs2);
                mpz_set_str(q, qs, 10); mpz_set_str(L, Ls, 10); mpz_set_str(cell, cs2, 10);
                if (admit(S[r])) { fprintf(stderr, "admission refused at a cell read\n"); return 9; }
                mpz_mul(qL, q, L);
                transduce(S[r], qL, y1); transduce(S[r], q, y2);
                mpz_sub(y1, y1, y2); mpz_divexact(y1, y1, q);
                ncells++;
                if (mpz_cmp(y1, cell)) bad++;
            }
            /* free what is no longer used */
            {
                long r;
                if (line[0] == 'I' || line[0] == 'G' || line[0] == 'C') { sscanf(line + 2, "%ld", &r); if (lastuse[r] == ln && S[r]) { st_free(S[r]); S[r] = NULL; } }
                else if (line[0] == 'O') {
                    long op, out, a, b; sscanf(line + 2, "%ld %ld %ld %ld", &op, &out, &a, &b);
                    if (lastuse[a] == ln && S[a]) { st_free(S[a]); S[a] = NULL; }
                    if (b >= 0 && lastuse[b] == ln && S[b]) { st_free(S[b]); S[b] = NULL; }
                    if (lastuse[out] == ln && S[out]) { st_free(S[out]); S[out] = NULL; }
                }
            }
            ln++;
        }
        t1 = now();
    }
    printf("replay: %ld tape lines, %ld ingests, %ld tray steps, %ld lifts, %ld sign reads, %ld cell reads, %ld reads that differ from the Python engine\n", nl, ningest, nops, nlifts, nreads, ncells, bad);
    printf("replay seconds %.6f\n", t1 - t0);
    return bad ? 2 : 0;
}
