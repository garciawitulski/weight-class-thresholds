# Run from thresholds_nhb/code. Each module has a fresh R session.
args <- commandArgs(trailingOnly=TRUE)
stopifnot(dir.exists("../data"),dir.exists("../tables"))
deps <- c("data.table","gmp","R.utils","jsonlite","digest")
missing <- deps[!vapply(deps,requireNamespace,logical(1),quietly=TRUE)]
if(length(missing))stop("Install these R packages: ",paste(missing,collapse=", "))
Sys.unsetenv("REFERENCE_TABLES")
jobs <- c("prepare_pl","prepare_wl","causal","extra","powerlifting","performance","audit","limit_files","validation","distribution","subgroups","refit","verify")
if(length(args)){
  if(!all(args %in% c("import_wl","check_cohorts",jobs)))stop("Unknown module")
  jobs <- args
}
runner <- file.path(R.home("bin"),if(.Platform$OS.type=="windows") "Rscript.exe" else "Rscript")
codes <- setNames(integer(length(jobs)),jobs)
for(job in jobs){
  message("Running ",job)
  codes[[job]] <- system2(runner,c("--vanilla",paste0(job,".R")))
}
print(codes)
if(any(codes!=0))stop("Some modules are incomplete or differ from the reference. Review the module output and comparison reports.")
