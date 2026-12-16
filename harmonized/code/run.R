# Run from harmonized/code. Each step starts a fresh R session.
#   Rscript run.R                 Run all steps.
#   Rscript run.R h06_bunching    Run one step after its inputs are ready.
# For local data, set OWL_HARMONIZED to the export or OWL_REPO to the study checkout.
# Otherwise the import downloads the study revision of OpenWeightlifting.
# Both cache directories contain athlete identifiers. Keep them private.
args <- commandArgs(trailingOnly = TRUE)
deps <- c("data.table", "gmp", "R.utils", "jsonlite", "digest", "stringi", "dqrng")
missing <- deps[!vapply(deps, requireNamespace, logical(1), quietly = TRUE)]
if (length(missing)) stop("Install these R packages: ", paste(missing, collapse = ", "))
steps <- c("import", "h10_powerlifting", "h01_harmonize", "h00_build_log", "h02_causal", "h04_eventstudy", "h05_mechanisms", "h13_revision", "h13_rr",
           "h04_identification", "h14_dependence", "h05_selection", "h03_variants", "h07_audits", "h24_heterogeneity", "h25_performance", "h06_bunching",
           "h17_descriptives", "h08_validation", "tables_main", "figures_main", "verify")
if (length(args)) { if (!all(args %in% steps)) stop("Unknown step: ", paste(setdiff(args, steps), collapse = ", ")); steps <- steps[steps %in% args] }
rscript <- file.path(R.home("bin"), if (.Platform$OS.type == "windows") "Rscript.exe" else "Rscript")
fcode <- normalizePath(file.path("..", "..", "thresholds_nhb", "code"))
in_fcode <- function(script) { old <- setwd(fcode); on.exit(setwd(old)); system2(rscript, c("--vanilla", script)) }
import <- function() {
  have <- file.exists(file.path(fcode, "cache", c("perf.csv.gz", "lifts.csv.gz", "owl_harmonized.csv.gz")))
  if (!all(have)) {
    if (!nzchar(Sys.getenv("OWL_HARMONIZED")) && !nzchar(Sys.getenv("OWL_REPO")) && !dir.exists(file.path(fcode, "cache", "OpenWeightlifting", "event_data"))) {
      dir.create(file.path(fcode, "cache"), showWarnings = FALSE); repo <- file.path(fcode, "cache", "OpenWeightlifting")
      message("Cloning OpenWeightlifting into ", repo)
      if (system2("git", c("clone", "--quiet", "https://github.com/euanwm/OpenWeightlifting", shQuote(repo))) != 0 ||
          system2("git", c("-C", shQuote(repo), "checkout", "--quiet", "46bff62fcb2e")) != 0) stop("Could not clone OpenWeightlifting at revision 46bff62fcb2e")
    }
    if (in_fcode("import_wl.R") != 0) return(1L)
  }
  if (!file.exists(file.path(fcode, "cache", "validation_2026.csv.gz")) && in_fcode("prepare_wl.R") != 0) return(1L)
  0L
}
codes <- setNames(integer(length(steps)), steps)
for (s in steps) {
  message("Running ", s); t0 <- Sys.time()
  codes[[s]] <- if (s == "import") import() else system2(rscript, c("--vanilla", paste0(s, ".R")))
  message(s, ": ", if (codes[[s]] == 0) "done" else "FAILED", " in ", format(round(difftime(Sys.time(), t0, units = "mins"), 1)))
  if (codes[[s]] != 0) break
}
print(codes)
if (any(codes != 0)) stop("A step failed; see its output above.")
