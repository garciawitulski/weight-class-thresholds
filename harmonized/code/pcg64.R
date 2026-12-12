# pcg64.R: NumPy's PCG64 (XSL-RR 128/64) in R. The 128-bit state is held in eight 16-bit limbs and advanced in parallel lanes that start
# at evenly spaced points of the stream (found by jumping ahead with exact big-integer arithmetic), so that millions of outputs take
# seconds. Each output is returned as its low and high 32-bit halves, in the order of the stream.
suppressPackageStartupMessages(library(gmp))
PCG_A <- as.bigz("47026247687942121848144207491837523525"); TWO128 <- as.bigz(2)^128
limbs <- function(x) sapply(0:7, function(i) as.numeric((x %/% as.bigz(2)^(16 * i)) %% 65536))   # x: bigz vector -> matrix (n x 8)
pcg_outputs <- function(state, inc, n) {
  state <- as.bigz(state); inc <- as.bigz(inc); L <- max(1, min(4096, ceiling(n / 64))); B <- ceiling(n / L)
  # affine map of B steps: s -> AB s + CB
  AB <- as.bigz(1); CB <- as.bigz(0); a <- PCG_A; cc <- inc; k <- B
  while (k > 0) { if (k %% 2 == 1) { AB <- (a * AB) %% TWO128; CB <- (a * CB + cc) %% TWO128 }; cc <- ((a + 1) * cc) %% TWO128; a <- (a * a) %% TWO128; k <- k %/% 2 }
  starts <- vector("list", L); s <- state; for (j in seq_len(L)) { starts[[j]] <- s; s <- (AB * s + CB) %% TWO128 }
  S <- limbs(do.call(c, starts)); if (L == 1) S <- matrix(S, 1)
  A <- as.numeric(limbs(PCG_A)); C <- as.numeric(limbs(inc))
  lo <- matrix(0, L, B); hi <- matrix(0, L, B)
  for (t in seq_len(B)) {
    R <- matrix(0, L, 8); carry <- 0
    for (k in 0:7) { acc <- carry + C[k + 1]; for (i in 0:k) acc <- acc + A[i + 1] * S[, k - i + 1]; R[, k + 1] <- acc %% 65536; carry <- acc %/% 65536 }
    S <- R
    rot <- S[, 8] %/% 1024
    x0 <- bitwXor(as.integer(S[, 1]), as.integer(S[, 5])); x1 <- bitwXor(as.integer(S[, 2]), as.integer(S[, 6]))
    x2 <- bitwXor(as.integer(S[, 3]), as.integer(S[, 7])); x3 <- bitwXor(as.integer(S[, 4]), as.integer(S[, 8]))
    vlo <- x0 + 65536 * x1; vhi <- x2 + 65536 * x3
    sw <- rot >= 32; tmp <- vlo; vlo[sw] <- vhi[sw]; vhi[sw] <- tmp[sw]; r <- rot - 32 * sw; p <- 2^r
    lo[, t] <- vlo %/% p + (vhi %% p) * 2^(32 - r); hi[, t] <- vhi %/% p + (vlo %% p) * 2^(32 - r)
  }
  list(lo = as.vector(t(lo))[seq_len(n)], hi = as.vector(t(hi))[seq_len(n)])
}
