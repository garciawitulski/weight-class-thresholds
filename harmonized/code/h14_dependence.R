# h14_dependence.R: inference for the pooled same-month comparisons when the designs share athletes (harmonized/code/
# h14_samemonths_dependence.py of the Python branch): 200 bootstrap samples of persons over the union of each reform's designs, every
# design re-estimated in each draw, and the standard error of the inverse-variance-weighted pooled estimate from the bootstrap covariance.
# Bootstrap draws follow numpy.random.default_rng(2026).choice. Output: harmonized/results/h14_samemonths_dependence.csv
source("common.R"); source("rng.R")
src <- new.env(); sys.source("h04_identification_lib.R", envir = src)
designs <- readRDS(file.path(CACHE, "h_main", "h04_designs.rds"))
B <- fread(file.path(RES, "h04_same_months.csv"))
EST <- c("same months: switched against not yet switched (near)", "difference in differences, net of the same federations and months two years earlier (near)",
         "triple difference: difference in differences, near minus far")
D <- split(designs, sapply(designs, `[[`, "R")); g <- np_int_stream(2026); NB <- 200; rows <- list()
for (R in names(D)) { des <- D[[R]]
  ids <- sort(unique(unlist(lapply(des, function(z) unique(z$a$xid)))))
  draws <- array(NA_real_, c(NB, length(des), 3))
  for (b in seq_len(NB)) {
    pick <- table(ids[g$integers(length(ids), length(ids)) + 1])
    for (j in seq_along(des)) { d <- des[[j]]$a; m <- d[xid %in% names(pick)]; rep <- as.integer(pick[m$xid])
      m <- m[rep(seq_len(nrow(m)), rep)]; m[, xid := paste0(xid, "_", sequence(rep) - 1L)]
      draws[b, j, ] <- tryCatch(src$three(m), error = function(e) rep(NA_real_, 3)) }
    if ((b - 1) %% 50 == 0) message(R, " ", b - 1) }
  for (k in seq_along(EST)) { bb <- B[as.character(reform) == R & estimator == EST[k]]; bb <- bb[match(sapply(des, `[[`, "name"), design)]
    w <- 1 / bb$se^2; w <- w / sum(w); pooled <- sum(w * bb$est); X <- draws[, , k, drop = TRUE]; ok <- !apply(is.na(X), 1, any); C <- cov(X[ok, , drop = FALSE])
    cr <- cor(X[ok, , drop = FALSE])
    rows[[length(rows) + 1]] <- data.table(reform = R, estimator = EST[k], designs = length(des), pooled = pooled, se_independent = sqrt(1 / sum(1 / bb$se^2)),
      se_bootstrap_dependent = sqrt(drop(t(w) %*% C %*% w)), se_bootstrap_design = paste(sprintf("%.2f", sqrt(diag(C))), collapse = " "),
      se_analytic_design = paste(sprintf("%.2f", bb$se), collapse = " "), mean_corr_across_designs = mean(cr[upper.tri(cr)]), draws_used = sum(ok)) } }
save_table(rbindlist(rows), "h14_samemonths_dependence")
