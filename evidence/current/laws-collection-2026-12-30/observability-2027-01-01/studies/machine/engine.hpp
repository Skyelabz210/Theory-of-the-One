#pragma once
#include <cstdint>
#include <optional>
#include <stdexcept>

namespace folded {
using i64=std::int64_t;
constexpr int M=30030, A=13432;
constexpr int mod(i64 x,int n){return int((x%n+n)%n);}

// A common epoch and source identity are caller obligations. This tests arithmetic only.
class State {
    int r_,s_;
    constexpr State(int r,int s):r_(r),s_(s){}
public:
    static constexpr std::optional<State> ingest(int r,int s){
        if(r<0 || r>=M || s<0 || s>=A || (r-s)%2!=0) return std::nullopt;
        return State(r,s);
    }
    // External constant, e.g. a signed instruction operand. Never accumulates a source count.
    static constexpr State literal(i64 x){return State(mod(x,M),mod(x,A));}
    constexpr int r() const{return r_;}
    constexpr int s() const{return s_;}
    constexpr State operator+(State b) const{return State((r_+b.r_)%M,(s_+b.s_)%A);}
    constexpr State operator-(State b) const{return State(mod(r_-b.r_,M),mod(s_-b.s_,A));}
    constexpr State operator*(State b) const{return State(r_*b.r_%M,s_*b.s_%A);}
    constexpr bool operator==(State b) const{return r_==b.r_ && s_==b.s_;}
    // Parallel output selectors. Each uses only two residues, one fixed weight and one modulus.
    constexpr int read(int n) const {
        int w=0;
        switch(n){
            case 4: case 8: case 23: case 73: case 584: case A: return s_%n;
            case 3: case 5: case 7: case 11: case 13: case 91: case M: return r_%n;
            case 52: case 78: w=40; break;
            case 260: case 780: w=196; break;
            case 364: w=92;break;
            case 365: w=146;break;
            case 520: case 1820: w=456;break;
            case 1460: w=876;break;
            case 2920: w=2336;break;
            case 11960: w=10856;break;
            case 18980: w=18396;break;
            case 37960: w=37376;break;
            default: throw std::invalid_argument("unsupported port");
        }
        return mod(s_+i64(w)*(r_-s_),n);
    }
};
// Reversible multiply-add on three states. Controls remain available, even for nonunits.
struct Registers {
    State left,right,target;
    constexpr Registers forward()const{return {left,right,target+left*right};}
    constexpr Registers inverse()const{return {left,right,target-left*right};}
};
struct Sheet {
    int u, phase;
    // phase is a bounded output modulo 2392. State holds neither phase nor a quotient.
    constexpr int selector()const{return phase%4;}
    constexpr int address52()const{return phase%52;}
    constexpr int venus()const{return (u+365*(phase%8))%584;}
    constexpr int lifted()const{return u+365*selector();}
    constexpr Sheet combine(Sheet b)const{
        return {(u+b.u)%365,(phase+b.phase+(u+b.u>=365))%2392};
    }
};
constexpr std::optional<Sheet> decode(int h,int e){
    if(h<0 || h>=365 || e<0 || e>=11960 || (e-h)%5!=0) return std::nullopt;
    return Sheet{h,mod(1717*(e-h),2392)};
}
constexpr std::optional<Sheet> decode_venus(int v,int e){
    if(v<0 || v>=584 || e<0 || e>=11960 || (e-v)%8!=0) return std::nullopt;
    return decode(mod(v+146*(e-v),365),e);
}
constexpr Sheet observe(State x){return *decode(x.read(365),x.read(11960));}
struct Witnesses{int h,e,mars,season,eleven;};
constexpr Witnesses witness(State x){
    return {x.read(365),x.read(11960),x.read(780),x.read(1820),x.read(11)};
}
// Supply independently measured witnesses for error detection. Do not self-certify.
constexpr bool accepts(State x,Witnesses w){
    return x.read(365)==w.h && x.read(11960)==w.e && x.read(780)==w.mars
        && x.read(1820)==w.season && x.read(11)==w.eleven;
}
}
