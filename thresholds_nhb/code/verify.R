suppressPackageStartupMessages(library(data.table))
setDTthreads(2)
keys <- list(c1_cohorts="reform fed cohort switch",c4_distance="reform axis group outcome",c4_episodes="reform fed group",
 c4_meta="group scope",c5_outcomes="reform sample outcome",pl1_estimates="design horizon group outcome",
 pl2_distance="horizon bin",pl3_federations="federation",prf_effects="reform sample group outcome",prf_tests="reform dimension outcome",
 prf_nearfar="reform outcome",prf_iv="reform instrument outcome",prf_ladder="reform outcome model",aud_weighin_2025="variant outcome",
 c6_participation="reform sample outcome",c7_preannouncement="reform group",c8_overlap="reform item",c2_ladder="reform model",
 v1_metrics="target scope model",aud_limit_records="fed quarter",aud_limit_periods="fed period",het_subgroups="reform dimension group outcome",
 v0_cohorts_2026="fed",v2_calibration="target model decile",aud_limit_files="fed file",aud_limit_files_sens="reform sample outcome")
keys$c2_ladder <- "reform spec outcome"
if(!dir.exists("results")) stop("Run an analysis first")
keys$het_age_outcomes <- "reform outcome age_group"
keys$v4_class_distribution <- "scope sex model"
keys$v5_rates_by_distance <- "status bin"
reference <- Sys.getenv("REFERENCE_TABLES","../tables")
compare <- function(file) {
  base <- sub("[.]csv$","",file); path <- file.path("results",file)
  x <- fread(file.path(reference,file),na.strings=c("","NA"))
  status <- function(msg) data.table(table=base,rows=nrow(x),checked=0L,failed=NA_integer_,max_abs=NA_real_,status=msg)
  partial <- FALSE
  if(!file.exists(path) && file.exists(file.path("results",paste0(base,"_partial.csv")))) {
    path <- file.path("results",paste0(base,"_partial.csv"))
    partial <- TRUE
  }
  if(!file.exists(path)||is.null(keys[[base]]))return(status("pending"))
  y <- fread(path,na.strings=c("","NA")); key <- strsplit(keys[[base]]," ")[[1]]
  if(!setequal(names(x),names(y)) || !all(key %in% names(x)))return(status("columns differ"))
  if(partial) x <- x[y[,..key],on=key,nomatch=NULL]
  if(nrow(x)!=nrow(y)||anyDuplicated(x,by=key)||anyDuplicated(y,by=key))return(status("row count or duplicates"))
  setorderv(x,key);setorderv(y,key)
  errors <- rbindlist(lapply(names(x),function(v){
    a <- x[[v]]; b <- y[[v]]
    if(is.numeric(a) && is.numeric(b)){
      d <- abs(as.numeric(a)-as.numeric(b)); both <- is.na(a)&is.na(b)
      d[both] <- 0; d[is.na(d)] <- Inf
      tol <- if(v %in% c("n","n1","n0","athletes","returners","interior","horizon","k","groups","df")) 0 else 1e-7+1e-9*abs(a)
      bad <- which(!is.finite(d)|d>tol)
    } else {
      bad <- which(xor(is.na(a),is.na(b))|as.character(a)!=as.character(b))
      d <- numeric(length(a));d[bad] <- Inf
    }
    if(length(bad)) {
      err <- data.table(table=base,record=do.call(paste,c(as.list(x[bad,..key]),sep=" / ")),column=v,
                        python=as.character(a[bad]),R=as.character(b[bad]),delta=d[bad])
      errors_list[[length(errors_list)+1L]] <<- err
    }
    data.table(n=length(a),failed=length(bad),max_abs=max(d))
  }))
  data.table(table=base,rows=nrow(x),checked=sum(errors$n),failed=sum(errors$failed),max_abs=max(errors$max_abs),
             status=paste0(if(partial)"partial_" else "",if(any(errors$failed))"different" else "pass"))
}
errors_list <- list()
report <- rbindlist(lapply(list.files(reference,pattern="[.]csv$"),compare))
print(report[!status %in% c("pending","pass")])
print(report[,.(tables=.N,rows=sum(rows),cells=sum(checked)),by=status])
if(reference=="../tables") {
  fwrite(report,"comparison.csv")
  fwrite(if(length(errors_list)) rbindlist(errors_list) else data.table(table=character(),record=character(),column=character(),python=character(),R=character(),delta=numeric()),"differences.csv")
}
if(any(!report$status %in% c("pending","pass")) || !any(report$status=="pass")) quit(status=1)
if(any(report$status=="pending")) message("Partial verification only. Pending tables have not been checked.")
