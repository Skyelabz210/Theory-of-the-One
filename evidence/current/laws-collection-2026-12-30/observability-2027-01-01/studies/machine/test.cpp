#include "engine.hpp"
#include <iostream>
#include <numeric>
#include <random>
#include <cassert>
#include <array>
#ifdef NDEBUG
#error Assertions must be enabled
#endif
using namespace folded;
constexpr int L=873080, T=18334680, P=201681480;
int main(){
    static_assert(std::lcm(M,A)==P && 11*T==P);
    static_assert((1717*365)%2392==1);
    assert(!State::ingest(-1,1) && !State::ingest(M,0) && !State::ingest(0,A));
    assert(!decode(365,0) && !decode(1,0) && !decode_venus(0,4));
    bool refused=false;
    try{(void) State::literal(0).read(89);}catch(const std::invalid_argument&){refused=true;}
    assert(refused);
    int smaller=0;
    for(int n=1;n<A;n++) if(std::lcm(M,n)%L==0) ++smaller;
    assert(smaller==0);
    // Independent absolute oracle. Engine APIs receive residues, never i.
    std::uint64_t pairs=0;
    for(int i=0;i<P;i++){
        auto x=State::ingest(i%M,i%A);assert(x);
        assert(!State::ingest(i%M,(i%A)^1));
        assert(x->read(11)==i%11);
        assert(x->read(365)==i%365 && x->read(584)==i%584 && x->read(260)==i%260);
        assert(x->read(11960)==i%11960 && x->read(780)==i%780 && x->read(1820)==i%1820);
        if(i<T){
            assert(x->read(1460)==i%1460 && x->read(364)==i%364 && x->read(37960)==i%37960);
            for(int n:{3,4,5,7,8,13,23,52,73,78,91,520,2920,18980,M,A})assert(x->read(n)==i%n);
        }
        ++pairs;
    }
    int hidden=0,post=0;
    for(int i=0;i<L;i++){
        Sheet a=decode(i%365,i%11960).value(),b=decode_venus(i%584,i%11960).value();
        assert(a.phase==i/365 && a.u==i%365 && a.phase==b.phase && a.u==b.u);
        assert(a.selector()==i/365%4 && a.lifted()==i%1460 && a.venus()==i%584);
        assert(a.address52()==mod(i%11960-i%365,52));
        Sheet y=a.combine(observe(State::literal(1820)));
        Sheet z=y.combine(observe(State::literal(1)));
        assert(y.phase==(i+1820)/365%2392 && y.u==(i+1820)%365);
        assert(z.phase==(i+1821)/365%2392 && z.u==(i+1821)%365);
        if(y.selector()==a.selector())++hidden;
        if(z.selector()!=y.selector())++post;
        auto v=State::literal(i+L/2);
        assert(v.read(260)==i%260 && v.read(365)==i%365);
        assert(v.read(584)==(i+292)%584 && v.read(11960)==(i+5980)%11960);
        assert(observe(v).address52()==a.address52());
    }
    assert(hidden==11960 && post==2392);
    int wrong=0;
    for(int a=0;a<365;a++) for(int b=0;b<365;b++){
        auto s=Sheet{a,0}.combine({b,0});
        assert(s.u==(a+b)%365 && s.phase==(a+b)/365);
        wrong+=s.selector()!=0;
    }
    // Exhaust every nonzero change to one lane. Linearity makes counts origin-independent.
    int rejected=0, core=0, plus=0, full=0;
    State base=State::literal(1567332-18);
    auto w=witness(base);
    for(int lane:{M,A})for(int j=1;j<lane;j++){
        auto cand=State::ingest((base.r()+(lane==M?j:0))%M,(base.s()+(lane==A?j:0))%A);
        if(!cand){rejected++;continue;}
        auto x=*cand;
        if(x.read(365)==w.h && x.read(11960)==w.e){
            ++core;
            if(x.read(780)==w.mars && x.read(1820)==w.season)++plus;
        }
        if(accepts(x,w))++full;
    }
    assert(rejected==21731 && core==230 && plus==10 && full==0);
    std::mt19937_64 rng(1820);
    for(int j=0;j<1000000;j++){
        i64 a=i64(rng()%4000000001ULL)-2000000000LL,b=i64(rng()%4000000001ULL)-2000000000LL;
        State x=State::literal(a),y=State::literal(b);
        assert(x+y==State::literal(a+b) && x-y==State::literal(a-b) && x*y==State::literal(a*b));
        assert((x+y)-y==x);
        i64 z=i64(rng()%4000000001ULL)-2000000000LL;
        Registers in{x,y,State::literal(z)};
        auto out=in.forward(),back=out.inverse();
        assert(out.target==State::literal(z+a*b));
        assert(back.left==x && back.right==y && back.target==in.target);
        assert(in.inverse().forward().target==in.target);
        Sheet c=observe(x).combine(observe(y)),d=observe(x+y);
        assert(c.phase==d.phase && c.u==d.u);
        for(int n:{260,365,584,11960,780,1820}) assert((x*y).read(n)==mod(a*b,n));
    }
    std::cout<<"{\n  \"valid_pairs_checked\": "<<pairs<<", \"invalid_pairs_rejected\": "<<pairs
      <<",\n  \"smaller_single_moduli_sufficient\": "<<smaller<<", \"full_port_subcycle\": "<<T
      <<",\n  \"two_input_decodes_per_route\": "<<L<<", \"selector_unchanged_after_1820\": "<<hidden
      <<",\n  \"selector_edge_on_following_tick\": "<<post<<", \"carry_free_rule_failures\": "<<wrong
      <<",\n  \"operand_offset_pairs\": 133225, \"signed_operand_trials\": 1000000,"
      <<"\n  \"single_lane_substitutions\": "<<M+A-2<<", \"parity_rejected\": "<<rejected
      <<",\n  \"undetected_with_H_E\": "<<core<<", \"undetected_with_H_E_780_1820\": "<<plus
      <<",\n  \"undetected_with_all_plus_11\": "<<full<<", \"unexpected_mismatches\": 0\n}\n";
}
