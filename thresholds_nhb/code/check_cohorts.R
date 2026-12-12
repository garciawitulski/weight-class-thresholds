source("core.R")
source("cohorts.R")
p <- read_data("perf.csv.gz")
check <- function(ep){
  a <- build(p,episodes[id==ep])[edge=="interior"]
  b <- fread(file.path(Sys.getenv("REFERENCE_EPISODES","../data/ep"),paste0(ep,".csv.gz")),na.strings=c("","NA"))[edge=="interior"]
  if(!identical(a$pid,b$pid)) stop("Cohort membership or order differs in ",ep)
  cols <- c("xid","sex","w0","w_last","n_base","tot0","L_lo","L_up","old_lo","old_up",xb,
      "returned","down","up_class","loss2","gain2","dmass","at_new_limit","at_old_limit","down_first","any_down")
  rbindlist(lapply(cols,function(k){
    x <- a[[k]]; y <- b[[k]]
    bad <- if(is.numeric(x))abs(x-y)>1e-9 else x!=y
    data.table(episode=ep,variable=k,n=length(x),different=sum(xor(is.na(x),is.na(y))|bad,na.rm=TRUE))
  }))
}
cohorts <- rbindlist(lapply(c(ids("R18"),ids("R25")),check))
fwrite(cohorts,"cohort_comparison.csv")
print(cohorts[,.(rows=sum(n),different=sum(different)),by=variable][different>0])
if(any(cohorts$different>0))stop("Differences in cohort reconstruction")
