// Reading note: status words here are check states, not verdicts. Every result stays active.
// Is biot_savart's output the ABC velocity, or the fused residue representative of a rational?
use ns_regularity::ns3d_n32::*;
#[test]
fn bs_output_vs_abc() {
    std::thread::Builder::new().stack_size(256 * 1024 * 1024).spawn(|| {
        let w = Vort3D::abc_flow(NS_SCALE / 10);
        let u = biot_savart(&w);
        let (mut uw, mut uu, mut ww) = (0i128, 0i128, 0i128);
        let mut hist = [0u64; 10];
        for (fu, fw) in [(&u.ux, &w.wx), (&u.uy, &w.wy), (&u.uz, &w.wz)] {
            for i in 0..N { for j in 0..N { for k in 0..N {
                let (a, b) = (fu[i][j][k] as i128, fw[i][j][k] as i128);
                uw += a * b; uu += a * a; ww += b * b;
                let bin = (((a + 470) * 10) / 940).clamp(0, 9) as usize; hist[bin] += 1;
            }}}
        }
        println!("sum u.w = {}  sum u^2 = {}  sum w^2 = {}", uw, uu, ww);
        println!("(sum u.w)^2 = {}   sum u^2 * sum w^2 = {}", uw * uw, uu * ww);
        println!("histogram of u components over [-470,470] in 10 equal bins: {:?}", hist);
        println!("NTT_MODULUS/2 / 2^30 = {} rem {}", (NTT_MODULUS / 2) / (1u64 << 30), (NTT_MODULUS / 2) % (1u64 << 30));
    }).unwrap().join().unwrap();
}
