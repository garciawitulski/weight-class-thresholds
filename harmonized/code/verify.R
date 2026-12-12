# verify.R: compares every result file of the R replication (harmonized/results) with the result of the same analysis in the Python run
# of the harmonized analysis (copies in harmonized/reference/python of the files at commit 1343ef5 of the harmonized-analysis branch:
# harmonized/results, harmonized/work/h_main/tables and harmonized/tables/t2_descriptives.csv). Rows are matched after sorting both
# files on all their columns (numbers rounded to four decimals for the sort); numeric columns must agree within the tolerance and text
# columns exactly. Output: harmonized/results/verification.csv; the script stops with an error if a file differs beyond its tolerance.
source("common.R")
REF <- file.path(HROOT, "reference", "python")
TOL <- 5e-6
# documented exceptions: tolerance (absolute) and reason
EXC <- list(
  h06_bunching = list(1e-5, "bootstrap standard errors and intervals differ by less than 1e-5 (floating-point order of the bootstrap sums)"),
  h06_bunching_quarters = list(1e-5, "as h06_bunching"),
  h06_bunching_sens = list(1e-5, "as h06_bunching"),
  h14_samemonths_dependence = list(2e-4, "2018 same-month bootstrap standard error 25.1775 against 25.1774 (not pooled, not reported)"),
  het_age_outcomes = list(0.05, paste("two cells of 141 and 159 athletes differ by up to 0.033 percentage points: the logistic nuisance models",
                                     "stop at slightly different points near separation (scikit-learn L-BFGS against R optim)")),
  h04_inference = list(TOL, "the R file adds four rows of years without a reform that the archived Python file, written before those rows existed, lacks; common rows compared"))
canon <- function(d) { d <- copy(d); for (k in names(d)) if (is.logical(d[[k]])) set(d, j = k, value = as.character(d[[k]]))
  o <- do.call(order, c(unname(lapply(d, function(v) if (is.numeric(v)) round(v, 4) else v)), list(na.last = TRUE, method = "radix"))); d[o] }
cmp_csv <- function(name) {
  a <- fread(file.path(RES, paste0(name, ".csv"))); b <- fread(file.path(REF, paste0(name, ".csv")))
  common <- intersect(names(b), names(a)); a <- a[, ..common]; b <- b[, ..common]
  if (name == "h04_inference") { k <- c("reform", "method"); a <- a[paste(reform, method) %in% paste(b$reform, b$method)] }
  if (nrow(a) != nrow(b)) return(data.table(rows_R = nrow(a), rows_ref = nrow(b), max_abs = NA_real_, text_ok = NA))
  a <- canon(a); b <- canon(b)
  num <- common[vapply(common, function(k) is.numeric(a[[k]]) && is.numeric(b[[k]]), TRUE)]
  d <- vapply(num, function(k) { x <- a[[k]]; y <- b[[k]]; z <- abs(x - y); z[is.na(x) & is.na(y)] <- 0; z[xor(is.na(x), is.na(y))] <- Inf; max(c(0, z)) }, 0)
  txt <- setdiff(common, num); tok <- all(vapply(txt, function(k) identical(as.character(a[[k]]), as.character(b[[k]])) || isTRUE(all.equal(suppressWarnings(as.numeric(a[[k]])), suppressWarnings(as.numeric(b[[k]])), tolerance = 1e-9)), TRUE))
  data.table(rows_R = nrow(a), rows_ref = nrow(b), max_abs = max(c(0, d)), text_ok = tok)
}
flat <- function(x, p = "") if (is.list(x)) unlist(lapply(names(x), function(n) flat(x[[n]], paste0(p, "/", n)))) else setNames(suppressWarnings(as.numeric(x)), rep(p, length(x)))
cmp_json <- function(name) { a <- flat(jsonlite::fromJSON(file.path(RES, paste0(name, ".json")), simplifyVector = FALSE)); b <- flat(jsonlite::fromJSON(file.path(REF, paste0(name, ".json")), simplifyVector = FALSE))
  k <- intersect(names(a), names(b)); a <- a[k]; b <- b[k]; ok <- !is.na(a) & !is.na(b)
  data.table(rows_R = length(a), rows_ref = length(b), max_abs = max(c(0, abs(a[ok] - b[ok]))), text_ok = TRUE) }
files <- list.files(REF)
out <- rbindlist(lapply(files, function(f) { name <- sub("\\.(csv|json)$", "", f)
  if (!file.exists(file.path(RES, f))) return(data.table(file = f, rows_R = NA, rows_ref = NA, max_abs = NA, text_ok = NA, tolerance = NA, status = "missing", note = ""))
  r <- if (endsWith(f, ".json")) cmp_json(name) else cmp_csv(name); tol <- if (!is.null(EXC[[name]])) EXC[[name]][[1]] else TOL
  st <- if (is.na(r$max_abs) || r$rows_R != r$rows_ref) "rows differ" else if (r$max_abs <= tol && isTRUE(r$text_ok)) "agrees" else "differs"
  cbind(data.table(file = f), r, data.table(tolerance = tol, status = st, note = if (!is.null(EXC[[name]])) EXC[[name]][[2]] else "")) }))
save_table(out, "verification")
print(out[, .(file, rows_R, max_abs = signif(max_abs, 3), status)], nrows = 200)
if (any(out$status != "agrees")) stop("Some result files differ from the Python run beyond their tolerance: see harmonized/results/verification.csv")
message("All ", nrow(out), " result files agree with the Python run of the harmonized analysis.")
