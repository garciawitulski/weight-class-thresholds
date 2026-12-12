# rng.R: NumPy's default generator (SeedSequence seeding of PCG64) in R, so that cross-fitting folds, bootstrap draws and simulation
# draws are the same as in the original analysis. Integer draws use the 32-bit halves of each 64-bit output (thresholds_nhb/code/core.R,
# pcg32); uniform doubles come from dqrng's PCG64 set to the same state.
suppressPackageStartupMessages(library(gmp))
source("pcg64.R")
TWO32 <- 4294967296
mul32 <- function(a, b) { a1 <- a %/% 65536; a0 <- a %% 65536; b1 <- b %/% 65536; b0 <- b %% 65536
  (a0 * b0 + ((a1 * b0 + a0 * b1) %% 65536) * 65536) %% TWO32 }
xor32 <- function(a, b) bitwXor(a %/% 65536, b %/% 65536) * 65536 + bitwXor(a %% 65536, b %% 65536)
seedseq_state <- function(seed, n32) {
  INIT_A <- 0x43b0d7e5; MULT_A <- 0x931e8875; INIT_B <- 0x8b51f9dd; MULT_B <- 0x58f38ded; ML <- 0xca01f9dd; MR <- 0x4973f715
  ent <- c(); n <- seed; if (n == 0) ent <- 0 else while (n > 0) { ent <- c(ent, n %% TWO32); n <- n %/% TWO32 }
  h <- INIT_A
  hashmix <- function(v) { v <- xor32(v, h); h <<- mul32(h, MULT_A); v <- mul32(v, h); xor32(v, v %/% 65536) }
  mix <- function(x, y) { r <- (mul32(ML, x) - mul32(MR, y)) %% TWO32; xor32(r, r %/% 65536) }
  pool <- numeric(4)
  for (i in 1:4) pool[i] <- hashmix(if (i <= length(ent)) ent[i] else 0)
  for (s in 1:4) for (d in 1:4) if (s != d) pool[d] <- mix(pool[d], hashmix(pool[s]))
  if (length(ent) > 4) for (s in 5:length(ent)) for (d in 1:4) pool[d] <- mix(pool[d], hashmix(ent[s]))
  hb <- INIT_B; out <- numeric(n32)
  for (i in seq_len(n32)) { v <- pool[(i - 1) %% 4 + 1]; v <- xor32(v, hb); hb <- mul32(hb, MULT_B); v <- mul32(v, hb); out[i] <- xor32(v, v %/% 65536) }
  out
}
PCG_MULT <- as.bigz("47026247687942121848144207491837523525")
pcg_seed <- function(seed) {
  w <- seedseq_state(seed, 8); u64 <- function(lo, hi) as.bigz(hi) * as.bigz(TWO32) + as.bigz(lo)
  v <- c(u64(w[1], w[2]), u64(w[3], w[4]), u64(w[5], w[6]), u64(w[7], w[8])); mod <- as.bigz(2)^128
  s <- v[1] * as.bigz(2)^64 + v[2]; i <- v[3] * as.bigz(2)^64 + v[4]
  inc <- (i * 2 + 1) %% mod; st <- (as.bigz(0) * PCG_MULT + inc) %% mod; st <- (st + s) %% mod; st <- (st * PCG_MULT + inc) %% mod
  c(as.character(st), as.character(inc))
}
# register a seed with the stream generator of core.R (pcg32, perm)
use_seed <- function(seed) { key <- as.character(seed); if (is.null(pcg[[key]])) pcg[[key]] <<- pcg_seed(seed); invisible(key) }
# the 32-bit halves (low, high) of the first n/2 outputs of a registered seed, from the fast generator of pcg64.R (replaces core.R's pcg32)
pcg32 <- function(seed, n) { key <- as.character(seed)
  if (length(stream[[key]]) >= n) return(stream[[key]])
  stopifnot(key %in% names(pcg)); m <- max(ceiling(n / 2), 16384, length(stream[[key]]))
  o <- pcg_outputs(pcg[[key]][1], pcg[[key]][2], m); stream[[key]] <- as.vector(rbind(o$lo, o$hi)); stream[[key]] }
# uniform doubles in [0, 1), the stream of numpy.random.default_rng(seed).random()
np_doubles_init <- function(seed) { k <- pcg_seed(seed); dqrng::dqRNGkind("pcg64")
  dqrng::dqrng_set_state(c("pcg64", as.character(PCG_MULT), k[2], k[1])) }
# Generator.poisson(1.0, size) for a generator used only for Poisson draws: NumPy's multiplication method for lambda < 10, applied to the
# uniform stream of dqrng's PCG64 set to NumPy's state (the same doubles, much faster than pcg64.R for hundreds of millions of draws).
np_poisson_stream <- function(seed) {
  np_doubles_init(seed); buf <- numeric(0); enlam <- exp(-1)
  walk <- compiler::cmpfun(function(len, size) { x <- integer(size); s <- 1L; for (i in seq_len(size)) { l <- len[s]; x[i] <- l - 1L; s <- s + l }; list(x = x, used = s - 1L) })
  list(poisson1 = function(size) {
    need <- 3 * size + 1000; if (length(buf) < need) buf <<- c(buf, dqrng::dqrunif(need - length(buf) + 1e6))
    M <- length(buf); len <- rep(NA_integer_, M); p <- buf; done <- p <= enlam; len[done] <- 1L; k <- 1L
    while (any(!done[seq_len(M - k)])) { idx <- which(!done[seq_len(M - k)]); p[idx] <- p[idx] * buf[idx + k]; k <- k + 1L; nd <- p[idx] <= enlam; len[idx[nd]] <- k; done[idx[nd]] <- TRUE
      if (k > 40) break }
    w <- walk(len, size); stopifnot(!anyNA(w$x)); buf <<- buf[-seq_len(w$used)]; w$x })
}
source("ziggurat.R")
# A NumPy Generator for one seed: raw 64-bit outputs as (lo, hi) 32-bit halves, consumed in order.
np_rng <- function(seed) {
  key <- use_seed(seed); pos <- 0; has32 <- FALSE; buf32 <- 0
  take64 <- function(k) { v <- pcg32(as.numeric(key), 2 * (pos + k)); i <- pos + seq_len(k); pos <<- pos + k; list(lo = v[2 * i - 1], hi = v[2 * i]) }
  dbl <- function(k) { x <- take64(k); (x$hi * 2^21 + x$lo %/% 2048) * 2^-53 }
  next32 <- function() { if (has32) { has32 <<- FALSE; return(buf32) }; x <- take64(1); has32 <<- TRUE; buf32 <<- x$hi; x$lo }
  list(
    random = dbl,
    # Generator.integers(0, n, size) for n <= 2^32: Lemire's method on buffered 32-bit draws (numpy buffered_bounded_lemire_uint32)
    integers = function(n, size) { rng <- n - 1; out <- numeric(size); if (rng == 0) return(out)
      excl <- rng + 1; thr <- ((TWO32 - 1) - rng) %% excl
      for (i in seq_len(size)) { repeat { u <- next32(); m_hi <- (u %/% 65536) * excl; m_lo <- (u %% 65536) * excl
          lo <- ((m_hi %% 65536) * 65536 + m_lo) %% TWO32; hi <- (m_hi %/% 65536) + ((m_hi %% 65536) * 65536 + m_lo) %/% TWO32
          if (lo >= excl || lo >= thr) break }
        out[i] <- hi }
      out },
    # Generator.standard_normal(size): ziggurat (numpy random_standard_normal)
    normal = function(size) { out <- numeric(size); i <- 0
      slow <- function() { x <- take64(1); idx <- x$lo %% 256; sgn <- (x$lo %/% 256) %% 2
        rabs <- (x$hi %% 2^29) * 2^23 + x$lo %/% 512; v <- rabs * ZIG_WI[idx + 1]; if (sgn == 1) v <- -v
        if (rabs < ZIG_KI[idx + 1]) return(v)
        if (idx == 0) { repeat { xx <- -ZIG_INV_R * log1p(-dbl(1)); yy <- -log1p(-dbl(1))
            if (yy + yy > xx * xx) return(if ((rabs %/% 256) %% 2 == 1) -(ZIG_R + xx) else ZIG_R + xx) } }
        if ((ZIG_FI[idx] - ZIG_FI[idx + 1]) * dbl(1) + ZIG_FI[idx + 1] < exp(-0.5 * v * v)) v else NA_real_ }
      while (i < size) {
        base <- pos; m <- (size - i) + 2000; v32 <- pcg32(as.numeric(key), 2 * (base + m)); kk <- base + seq_len(m); lo <- v32[2 * kk - 1]; hi <- v32[2 * kk]
        idx <- lo %% 256; rabs <- (hi %% 2^29) * 2^23 + lo %/% 512; val <- rabs * ZIG_WI[idx + 1]; ng <- (lo %/% 256) %% 2 == 1; val[ng] <- -val[ng]
        acc <- rabs < ZIG_KI[idx + 1]; q <- 1
        for (r in which(!acc)) {
          if (r < q) next
          k <- min(r - q, size - i); if (k > 0) { out[i + seq_len(k)] <- val[q:(q + k - 1)]; i <- i + k; q <- q + k }
          if (i >= size) break
          pos <<- base + q - 1; z <- slow(); q <- pos - base + 1; if (!is.na(z)) { i <- i + 1; out[i] <- z }
          if (i >= size) break
        }
        if (i < size) { k <- min(m - q + 1, size - i); if (k > 0) { out[i + seq_len(k)] <- val[q:(q + k - 1)]; i <- i + k; q <- q + k } }
        pos <<- base + q - 1
      }
      out },
    pos = function() pos)
}
# Generator.multivariate_normal(mean, cov, size), method "svd": x = z %*% (sqrt(s) * vh) + mean
np_mvnorm <- function(g, mean, cov, size) {
  k <- length(mean); z <- matrix(g$normal(size * k), ncol = k, byrow = TRUE); s <- La.svd(cov)
  sweep(z %*% (sqrt(s$d) * s$vt), 2, mean, "+")
}
# Generator.integers(0, n, size) for a generator used only for bounded integers (n < 2^32): Lemire's method on the 32-bit halves of the
# PCG64 outputs, vectorized; a draw whose low product lies under the threshold is rejected and the next half taken, as in NumPy.
np_int_stream <- function(seed) {
  key <- use_seed(seed); p32 <- 0
  list(integers = function(n, size) {
    excl <- n; thr <- ((TWO32 - 1) - (n - 1)) %% excl; out <- numeric(0)
    while (length(out) < size) {
      m <- (size - length(out)) + 64; v <- pcg32(as.numeric(key), p32 + m)[p32 + seq_len(m)]
      mh <- (v %/% 65536) * excl; ml <- (v %% 65536) * excl; low <- (mh %% 65536) * 65536 + ml
      lo32 <- low %% TWO32; hi <- mh %/% 65536 + low %/% TWO32
      ok <- which(lo32 >= thr); need <- size - length(out)
      if (length(ok) >= need) { out <- c(out, hi[ok[seq_len(need)]]); p32 <<- p32 + ok[need] } else { out <- c(out, hi[ok]); p32 <<- p32 + m }
    }
    out },
    pos = function() p32)
}
