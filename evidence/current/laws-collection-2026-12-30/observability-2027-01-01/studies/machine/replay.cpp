#include "engine.hpp"
#include <iostream>
#include <string>
#include <limits>
using namespace folded;
// Boundary convention for this example: X = Long Count - 18, u = 0 at 1 Pop.
// The register engine itself has no dates and no hard-coded page numbers.
int page(Sheet s){return 25+(1+s.selector())%4;}
void show(const char* op,State x){
    auto o=observe(x);
    std::cout<<op<<','<<x.r()<<','<<x.s()<<','<<o.u<<','<<x.read(11960)<<','<<x.read(260)<<','
        <<x.read(584)<<','<<x.read(780)<<','<<x.read(1820)<<','<<x.read(11)<<','<<o.address52()
        <<','<<o.selector()<<','<<page(o)<<','<<1+mod(x.read(260)+21,13)<<','<<1+mod(x.read(260)+17,20)
        <<','<<(o.u+1)%365<<'\n';
}
int lane(std::string s,int bound){
    if(s.empty() || s.find_first_not_of("0123456789")!=std::string::npos) throw std::invalid_argument("lane");
    auto v=std::stoll(s);
    if(v>=bound)throw std::invalid_argument("range");
    return int(v);
}
int main(int argc,char**argv)try{
    if(argc!=1 && argc!=3)throw std::invalid_argument("args");
    State start=argc==1?State::ingest(5754,9202).value():
        State::ingest(lane(argv[1],M),lane(argv[2],A)).value();
    auto block=State::literal(1820),tick=State::literal(1),step=State::literal(365);
    auto before=start+block,edge=before+tick;
    std::cout<<"instruction,r30030,s13432,u,e11960,t260,v584,m780,w1820,rank11,address52,selector,page_slot,numeral,sign_ordinal,offset_from_0_Pop\n";
    show("input",start);show("block",before);show("tick",edge);
    for(int j=1;j<=4;j++)show("stride",edge+State::literal(j)*step);
    show("undo_tick_and_block",edge-tick-block);
    if(!(edge-tick-block==start))return 1;
    return 0;
}catch(const std::exception&){
    std::cerr<<"Rejected input. Use replay [r30030 s13432] with canonical residues of matching parity.\n";
    return 2;
}
