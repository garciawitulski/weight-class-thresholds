# h04_identification_lib.R: the estimators of the same-month designs (sourced by h04_identification.R and h14_dependence.R).
source("common.R")
prep <- function(a) { a <- a[edge == "interior" & returned == 1]; a[, `:=`(near = as.numeric(dL < 3), one = 1, y = 100 * down)]
  for (f in sort(unique(a$fed))) set(a, j = paste0("f_", f), value = as.numeric(a$fed == f)); a }
three <- function(a, full = FALSE) { fd <- paste0("f_", sort(unique(a$fed))[-1])
  cur <- a[yr == 1 & near == 1][, D := sw]; r1 <- att(cur, "down", xb)
  d <- a[near == 1][, both := sw * yr]; f2 <- cl_ols(d$y, as.matrix(d[, c("one", "both", "yr", fd, xb), with = FALSE]), d$xid)
  e <- a[dL < 3 | dL >= 5][, both := sw * yr]; for (c in c("both", "yr", "sw")) set(e, j = paste0(c, "_n"), value = e[[c]] * e$near)
  fn <- character(0); for (f in sort(unique(e$fed))[-1]) { set(e, j = paste0("fn_", f), value = e[[paste0("f_", f)]] * e$near); fn <- c(fn, paste0("fn_", f)) }
  X <- c("one", "both_n", "both", "yr", "yr_n", "near", "sw_n", paste0("f_", sort(unique(e$fed))[-1]), fn, xb); X <- X[sapply(X, function(x) x == "one" || sd(e[[x]]) > 0)]
  f3 <- cl_ols(e$y, as.matrix(e[, ..X]), e$xid); i <- match("both_n", X)
  if (!full) return(c(r1$est, f2$b[2], f3$b[i]))
  list(r1 = r1, f2 = c(f2$b[2], sqrt(f2$V[2, 2]), sum(d$both == 1), sum(d$both == 0)), f3 = c(f3$b[i], sqrt(f3$V[i, i]), sum(e$both == 1), sum(e$both == 0))) }
