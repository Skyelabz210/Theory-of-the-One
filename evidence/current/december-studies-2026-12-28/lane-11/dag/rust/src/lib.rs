//! Reading note: status words here are check states, not verdicts. Every result stays active.
//!
//! Lane-11 test DAG nodes T2 and T4. Exact integers only, no floats, no truncation.
//!
//! T2: SD-11 as a typed context. A `ShadowSector` can only be built from a
//! square index m as phase(m) = -(m^2) mod 11, the label used in
//! Theory-of-the-One `ShadowHecke.lean`. Its negation, `ShadowDegreeClass`,
//! is always in SD-11 = {0,1,3,4,5,9}. The Hecke-at-5 map r -> 4r keeps both
//! types. Untyped K-Elimination (`winding`) is a plain function and is not
//! constrained by SD-11.
//!
//! T4: shadow depth from a sister reading. Same source X, primary payload M,
//! sister modulus A. With d = gcd(M, A), the readings give K mod A/d where
//! K = floor(X / M). Shared factor handling follows the project rule:
//! authenticity check (s - r) mod d == 0, then K = ((s - r)/d) * (M/d)^-1 mod A/d.

pub const SD11: [u8; 6] = [0, 1, 3, 4, 5, 9];
pub const OCCUPIED: [u8; 6] = [0, 2, 6, 7, 8, 10];

/// Shadow sector label r = -(m^2) mod 11. Constructed only from a square index.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct ShadowSector(u8);

/// Shadow degree class -r = m^2 mod 11. Always in SD-11.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct ShadowDegreeClass(u8);

impl ShadowSector {
    pub fn from_square_index(m: u64) -> Self {
        let sq = ((m % 11) * (m % 11)) % 11;
        ShadowSector(((11 - sq) % 11) as u8)
    }
    pub fn label(self) -> u8 { self.0 }
    pub fn degree_class(self) -> ShadowDegreeClass { ShadowDegreeClass((11 - self.0) % 11) }
    /// Hecke T(25) sector action, ShadowHecke.sourceFive_eta: r -> 4r (4 = 25^-1 mod 11).
    pub fn hecke5(self) -> Self { ShadowSector(((4 * self.0 as u16) % 11) as u8) }
}

impl ShadowDegreeClass {
    pub fn class(self) -> u8 { self.0 }
    pub fn hecke5(self) -> Self { ShadowDegreeClass(((4 * self.0 as u16) % 11) as u8) }
}

pub fn gcd(mut a: u64, mut b: u64) -> u64 {
    while b != 0 { let t = a % b; a = b; b = t; }
    a
}

/// Public inverse of a mod m by extended Euclid (precomputed constant in practice).
pub fn inv_mod(a: u64, m: u64) -> Option<u64> {
    let (mut t, mut nt, mut r, mut nr) = (0i128, 1i128, m as i128, (a % m) as i128);
    while nr != 0 {
        let q = r / nr; // exact quotient of the Euclid step
        (t, nt) = (nt, t - q * nt);
        (r, nr) = (nr, r - q * nr);
    }
    if r != 1 { return None; }
    Some(t.rem_euclid(m as i128) as u64)
}

#[derive(Debug, PartialEq, Eq)]
pub enum WindingError { NotAuthentic, Degenerate }

/// Untyped winding from same-source readings r = X mod M, s = X mod A.
/// Returns (K mod A/d, A/d). No SD-11 constraint applies here.
pub fn winding(r: u64, s: u64, m: u64, a: u64) -> Result<(u64, u64), WindingError> {
    let d = gcd(m, a);
    let h = a / d;
    let diff = (s as i128 - r as i128).rem_euclid(a as i128) as u64;
    if diff % d != 0 { return Err(WindingError::NotAuthentic); }
    if h == 1 { return Ok((0, 1)); }
    let inv = inv_mod((m / d) % h, h).ok_or(WindingError::Degenerate)?;
    // Exact product: two values below h can multiply past u64, so form it in u128.
    let k = ((diff / d) % h) as u128 * inv as u128 % h as u128;
    Ok((k as u64, h))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn t2_typed_sector_always_occupied_and_degree_in_sd11() {
        for m in 0..(11 * 2000u64) {
            let r = ShadowSector::from_square_index(m);
            assert!(OCCUPIED.contains(&r.label()), "m={m}");
            assert!(SD11.contains(&r.degree_class().class()), "m={m}");
            assert!(OCCUPIED.contains(&r.hecke5().label()));
            assert!(SD11.contains(&r.degree_class().hecke5().class()));
            // Hecke commutes with the degree relabel
            assert_eq!(r.hecke5().degree_class(), r.degree_class().hecke5());
        }
    }

    #[test]
    fn t2_every_occupied_label_is_reached() {
        let mut seen = [false; 11];
        for m in 0..11u64 { seen[ShadowSector::from_square_index(m).label() as usize] = true; }
        for r in 0..11u8 { assert_eq!(seen[r as usize], OCCUPIED.contains(&r)); }
    }

    #[test]
    fn t2_hecke5_orbit_order_five() {
        let start = ShadowSector::from_square_index(1); // label 10
        assert_eq!(start.label(), 10);
        let mut x = start;
        let mut path = vec![x.label()];
        for _ in 0..5 { x = x.hecke5(); path.push(x.label()); }
        assert_eq!(path, vec![10, 7, 6, 2, 8, 10]);
    }

    #[test]
    fn t2_untyped_winding_is_unconstrained() {
        // M = 2, A = 11, X = 4: K = 2, not in SD-11.
        let (k, h) = winding(4 % 2, 4 % 11, 2, 11).unwrap();
        assert_eq!((k, h), (2, 11));
        assert!(!SD11.contains(&(k as u8)));
        // every K in 0..11 occurs for M = 2
        let mut seen = [false; 11];
        for x in 0..22u64 { seen[winding(x % 2, x % 11, 2, 11).unwrap().0 as usize] = true; }
        assert!(seen.iter().all(|&b| b));
    }

    /// T4a: S8 payload 881790 (gcd with 121 is 1). Sister 121 recovers dK mod 121,
    /// so every increment in [0, 49] (the refresh carry radius) is named uniquely.
    #[test]
    fn t4_s8_payload_121_sister_covers_radius_49() {
        let m: u64 = 2 * 3 * 5 * 7 * 13 * 17 * 19;
        assert_eq!(m, 881_790);
        assert_eq!(gcd(m, 121), 1);
        let a = 121u64;
        let sources = [0u64, 1, 123, m - 1, m + 123, 7 * m + 5, 40 * m + 881_789];
        for &x in &sources {
            for delta in 0..=49u64 {
                let y = x + m * delta;
                let (k0, h) = winding(x % m, x % a, m, a).unwrap();
                let (k1, _) = winding(y % m, y % a, m, a).unwrap();
                assert_eq!(h, 121);
                assert_eq!((k1 + h - k0) % h, delta, "x={x} delta={delta}");
            }
        }
        // A lone 11 reading aliases delta and delta + 11.
        let x = 123u64;
        let y1 = x + m * 4; let y2 = x + m * 15;
        assert_eq!(y1 % m, y2 % m);
        assert_eq!(y1 % 11, y2 % 11);
        // 121 separates them.
        assert_ne!(winding(y1 % m, y1 % 121, m, 121).unwrap().0,
                   winding(y2 % m, y2 % 121, m, 121).unwrap().0);
        // and aliases at 121.
        let y3 = x + m * (4 + 121);
        assert_eq!(winding(y1 % m, y1 % 121, m, 121).unwrap().0,
                   winding(y3 % m, y3 % 121, m, 121).unwrap().0);
    }

    /// T4b: on the S6 primary itself (M = 30030, gcd(M,121) = 11), a 121 sister
    /// gives only K mod 11; a 1331 sister gives K mod 121.
    #[test]
    fn t4_s6_primary_needs_1331_for_radius_49() {
        let m: u64 = 30_030;
        assert_eq!(gcd(m, 121), 11);
        assert_eq!(gcd(m, 1331), 11);
        let mut alias_121 = false;
        for x in (0..m * 200).step_by(997) {
            let k = x / m;
            let (k121, h121) = winding(x % m, x % 121, m, 121).unwrap();
            assert_eq!(h121, 11);
            assert_eq!(k121, k % 11);
            let (k1331, h1331) = winding(x % m, x % 1331, m, 1331).unwrap();
            assert_eq!(h1331, 121);
            assert_eq!(k1331, k % 121);
            if k >= 11 { alias_121 = true; }
        }
        assert!(alias_121);
        // radius 49 on S6 with 1331
        for delta in 0..=49u64 {
            let x = 12_345u64; let y = x + m * delta;
            let (k0, _) = winding(x % m, x % 1331, m, 1331).unwrap();
            let (k1, h) = winding(y % m, y % 1331, m, 1331).unwrap();
            assert_eq!((k1 + h - k0) % h, delta);
        }
        // authenticity check catches a reading from a different source
        assert_eq!(winding(1, 2, m, 121), Err(WindingError::NotAuthentic));
    }

    /// Wide moduli: the product of the reduced difference and the public inverse
    /// can exceed u64, so it is formed in u128 before reduction.
    #[test]
    fn t4_winding_exact_for_wide_moduli() {
        let (m, a) = (2u64, (1u64 << 63) - 1);
        let x = a - 1;
        assert_eq!(winding(x % m, x % a, m, a), Ok(((1u64 << 62) - 1, a)));
    }
}
