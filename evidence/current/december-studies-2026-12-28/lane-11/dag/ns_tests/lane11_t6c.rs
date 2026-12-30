// Reading note: status words here are check states, not verdicts. Every result stays active.
// Lane-11 T6c: where does the vorticity growth live? Central-difference divergence of w
// and central-difference curl of u = biot_savart(w), compared with w. Exact integers
// (differences are left unscaled: 2*h*div and 2*h*curl in lattice units).
use ns_regularity::ns3d_n32::*;
fn ix(i: usize, d: isize) -> usize { ((i as isize + d).rem_euclid(N as isize)) as usize }
#[test]
fn t6c_divergence_and_curl() {
    std::thread::Builder::new().stack_size(256 * 1024 * 1024).spawn(|| {
        let p = NsParams::cfl_max(NS_SCALE * NS_SCALE / 6);
        let mut w = Vort3D::abc_flow(NS_SCALE / 10);
        println!("{:>4} {:>10} {:>14} {:>14} {:>14}", "step", "max|w|", "max|2h div w|", "max|2h curl u|", "sum (2h div w)^2");
        for step in 0..20 {
            let u = biot_savart(&w);
            let (mut mdiv, mut mcurl, mut sdiv) = (0i64, 0i64, 0i128);
            for i in 0..N { for j in 0..N { for k in 0..N {
                let div = (w.wx[ix(i,1)][j][k] - w.wx[ix(i,-1)][j][k])
                        + (w.wy[i][ix(j,1)][k] - w.wy[i][ix(j,-1)][k])
                        + (w.wz[i][j][ix(k,1)] - w.wz[i][j][ix(k,-1)]);
                mdiv = mdiv.max(div.abs()); sdiv += (div as i128) * (div as i128);
                let cx = (u.uz[i][ix(j,1)][k] - u.uz[i][ix(j,-1)][k]) - (u.uy[i][j][ix(k,1)] - u.uy[i][j][ix(k,-1)]);
                let cy = (u.ux[i][j][ix(k,1)] - u.ux[i][j][ix(k,-1)]) - (u.uz[ix(i,1)][j][k] - u.uz[ix(i,-1)][j][k]);
                let cz = (u.uy[ix(i,1)][j][k] - u.uy[ix(i,-1)][j][k]) - (u.ux[i][ix(j,1)][k] - u.ux[i][ix(j,-1)][k]);
                mcurl = mcurl.max(cx.abs()).max(cy.abs()).max(cz.abs());
            }}}
            println!("{:>4} {:>10} {:>14} {:>14} {:>14}", step, l_inf(&w), mdiv, mcurl, sdiv);
            w = ns_step(&w, &p);
        }
    }).unwrap().join().unwrap();
}
