source("core.R")
pl <- function(first,second,h) {
  load <- function(tag) read_data(paste0("pl/ep/PL_",tag,"_h",h,".csv.gz"))
  rbind(load(first)[,D:=1],load(second)[,D:=0])[edge=="interior" & returned==1]
}
run_pl <- function(h){
  a <- pl("IPF11_R2011","IPF11_P2009",h)
  b <- pl("IPF11_R2011","USAPL_C2011",h)
  u <- pl("USAPL_C2011","USAPL_P2009",h)
  p <- pl("IPF11_P2010","IPF11_P2008",h)
  grp <- function(x) as.character(cut(x,c(0,3,5,Inf),right=FALSE,labels=c("near (<3%)","middle (3-5%)","far (5%+)")))
  fit <- function(d,ys="down") att(d,ys,xb)[,.(outcome,est,se,y1,cf,n1,n0)]
  a[,group:=grp(dL)]; b[,group:=grp(dL)]
  aa <- a[,fit(.SD,c("down","at_new_limit","at_old_limit","loss2","gain2","dmass")),by=group]
  bb <- b[dL<3|dL>=5,fit(.SD),by=group]
  est <- rbindlist(list(aa[,design:="reform cohort against two years earlier"],
    bb[,design:="same months: switched against USA Powerlifting (not yet switched)"],
    fit(u[dL<3])[, `:=`(group="near (<3%)",design="USA Powerlifting 2011 against 2009 (classes not adopted)")],
    fit(p[dL<3])[, `:=`(group="near (<3%)",design="placebo: 2010 against 2008")]),use.names=TRUE)
  bins <- a[,if(min(sum(D),sum(1-D))>=25) fit(.SD),by=bin][,outcome:=NULL]
  if(h==365) save_table(a[dL<3,if(min(sum(D),sum(1-D))>=40)fit(.SD),by=.(federation=natfed)][,outcome:=NULL],"pl3_federations")
  list(est[,horizon:=h],bins[,horizon:=h])
}
results <- lapply(c(120,365),run_pl)
save_table(rbindlist(lapply(results,`[[`,1)),"pl1_estimates")
save_table(rbindlist(lapply(results,`[[`,2)),"pl2_distance")
