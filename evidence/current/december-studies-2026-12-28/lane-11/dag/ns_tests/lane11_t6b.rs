// Reading note: status words here are check states, not verdicts. Every result stays active.
// Lane-11 T6b: kinetic-energy reading of (p-1)+sqrt(E(0)) against the N=32 ABC run.
use ns_regularity::ns3d_n32::*;
fn vel_sq(u: &Vel3D) -> i128 {
    let mut acc: i128 = 0;
    for f in [&u.ux, &u.uy, &u.uz] { for i in 0..N { for j in 0..N { for k in 0..N {
        acc += (f[i][j][k] as i128) * (f[i][j][k] as i128);
    }}}}
    acc
}
fn vel_inf(u: &Vel3D) -> i64 {
    let mut m = 0i64;
    for f in [&u.ux, &u.uy, &u.uz] { for i in 0..N { for j in 0..N { for k in 0..N {
        m = m.max(f[i][j][k].abs());
    }}}}
    m
}
fn isqrt(n: i128) -> i128 { if n < 2 { return n; } let mut x = n; let mut y = (x + 1) / 2; while y < x { x = y; y = (x + n / x) / 2; } x }
#[test]
fn t6b_kinetic_energy_reading() {
    std::thread::Builder::new().stack_size(256 * 1024 * 1024).spawn(|| {
        let p = NsParams::cfl_max(NS_SCALE * NS_SCALE / 6);
        let mut w = Vort3D::abc_flow(NS_SCALE / 10);
        let u0 = biot_savart(&w);
        let sum_u2 = vel_sq(&u0);
        let e_half = sum_u2 / 2; // E = (1/2) sum |u|^2, exact: sum_u2 parity printed below
        println!("sum|u|^2 at t=0 = {}  (parity {})  E0 = sum/2 = {}  isqrt(E0) = {}  bound 10+isqrt = {}",
                 sum_u2, sum_u2 % 2, e_half, isqrt(e_half), 10 + isqrt(e_half));
        println!("isqrt(sum|u|^2) = {}  bound 10+isqrt = {}", isqrt(sum_u2), 10 + isqrt(sum_u2));
        println!("max|u| at t=0 = {}, max|w| at t=0 = {}", vel_inf(&u0), l_inf(&w));
        println!("{:>4} {:>12} {:>22} {:>12}", "step", "max|w|", "sum|u|^2", "max|u|");
        for step in 0..20 {
            let u = biot_savart(&w);
            println!("{:>4} {:>12} {:>22} {:>12}", step, l_inf(&w), vel_sq(&u), vel_inf(&u));
            w = ns_step(&w, &p);
        }
    }).unwrap().join().unwrap();
}
