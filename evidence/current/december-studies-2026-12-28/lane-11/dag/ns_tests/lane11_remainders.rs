// Reading note: status words here are check states, not verdicts. Every result stays active.
// Lane-11 diagnostic: exact remainder dropped at every truncating site of the N=32 ABC run.
// Runs on a local copy of ns_v5 @005b7f1 whose divisions are wrapped by l11diag::rec
// (same quotient, remainder recorded). Nothing in the solver's arithmetic is changed.
use ns_regularity::ns3d_n32::*;
fn ix(i: usize, d: isize) -> usize { ((i as isize + d).rem_euclid(N as isize)) as usize }
fn max_div(w: &Vort3D) -> i64 {
    let mut m = 0i64;
    for i in 0..N { for j in 0..N { for k in 0..N {
        let d = (w.wx[ix(i,1)][j][k] - w.wx[ix(i,-1)][j][k]) + (w.wy[i][ix(j,1)][k] - w.wy[i][ix(j,-1)][k])
              + (w.wz[i][j][ix(k,1)] - w.wz[i][j][ix(k,-1)]);
        m = m.max(d.abs());
    }}}
    m
}
#[test]
fn remainders_per_site() {
    std::thread::Builder::new().stack_size(256 * 1024 * 1024).spawn(|| {
        // initial-field sites
        let s: Vec<i64> = (0..N).map(|i| qmnf_crtbigint::integer_sine(i, N, NS_SCALE)).collect();
        let (mut nz, mut sum) = (0, 0i64);
        for &v in &s { let r = (1000 * v) % NS_SCALE; if r != 0 { nz += 1; } sum += r.abs(); }
        println!("abc_flow a*sin/NS_SCALE (a=1000): {} of {} table entries drop a nonzero remainder, sum |rem| = {} (units of 1/{})", nz, N, sum, NS_SCALE);
        println!("integer_sine table (scale 10000): {:?}", s);
        let p = NsParams::cfl_max(NS_SCALE * NS_SCALE / 6);
        println!("NsParams: nu_scaled = {}, dt_latt = {}", p.nu_scaled, p.dt_latt);
        let mut w = Vort3D::abc_flow(NS_SCALE / 10);
        for step in 0..20 {
            l11diag::reset();
            let next = ns_step(&w, &p);
            let snap = l11diag::snapshot();
            println!("step {:>2}  max|w| {:>8}  max|2h div w| {:>8}", step, l_inf(&w), max_div(&w));
            for (k, e) in snap.iter().enumerate() {
                if k == 5 { println!("    {:<34} clamp hits {} of {}", l11diag::NAMES[k], e.1, e.0); continue; }
                if k == 6 { println!("    {:<34} max |garner4| = {} vs NTT_MODULUS/2 = {}", l11diag::NAMES[k], e.3, e.4); continue; }
                println!("    {:<34} divisions {:>6}  nonzero rem {:>6}  sum|rem| {:>22}  max|rem| {:>14}  divisor {}", l11diag::NAMES[k], e.0, e.1, e.2, e.3, e.4);
            }
            w = next;
        }
    }).unwrap().join().unwrap();
}
