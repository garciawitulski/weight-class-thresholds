source("core.R")
source("regression.R")
reforms <- c("R18","R25")
main <- function(ref){
  a <- pool(ref)
  r <- a[returned==1]; n <- r[near==1]
  y <- 100*n$down
  ladder <- rbind(reg(y,cbind(n$D,1),n$xid),
    reg(y,cbind(n$D,1,mat(n)),n$xid),
    reg(y,cbind(n$D,mat(n,xb)),n$xid,paste(n$fed,n$sex,n$L_lo)),
    diffreg(r,100*r$down))
  ladder[, `:=`(spec=c("(1) unadjusted","(2) + controls","(3) + class fixed effects","(4) + cohort effects (near against far)"),
       reform=ref,outcome="down",p=2*pnorm(-abs(est/se)))]
  b <- pool(ref,function(id)read_data(paste0("ep/",id,"_preann.csv.gz")))[returned==1]
  b[,group:=cut(dL,c(0,3,5,Inf),right=FALSE,labels=c("near (<3%)","middle (3-5%)","far (5%+)"))]
  pre <- b[,att(.SD,"down"),by=group][,outcome:=NULL][,reform:=ref]
  multi <- r[D==1,uniqueN(fed),by=xid]
  ov <- data.table(item=c("returners in the reform cohorts (athlete-federation records)","distinct persons","persons in two or more federations"),
     value=c(sum(r$D),nrow(multi),sum(multi$V1>1)))
  eff <- att(n[fed!="IWF"],"down")[,.(item="effect on moving down, near group, national federations only",value=est,se,ess0,y1,cf,y0)]
  ov <- rbind(ov,eff,fill=TRUE)[,reform:=ref]
  sets <- list("near (<3%)"=a[near==1],"far (5%+)"=a[far==1],all=a)
  part <- rbindlist(lapply(names(sets),function(s)att(sets[[s]],c("returned","any_down"))[,
    `:=`(sample=s,outcome=c("returned within 120 days","competed at or below the new lower limit (whole cohort)"))]))
  diff <- diffreg(a,100*a$returned)[,.(sample="near against far",outcome="returned within 120 days (differential)",est,se,n1=sum(a$D),n0=sum(1-a$D))]
  p1 <- a[near==1 & D==1,mean(returned)]; p0 <- a[near==1 & D==0,mean(returned)]
  y1 <- n[D==1,mean(down)];y0 <- n[D==0,mean(down)]
  q <- abs(p1-p0)/max(p1,p0)
  lo <- if(p1>=p0)max(0,(y1-q)/(1-q))-y0 else y1-min(1,y0/(1-q))
  hi <- if(p1>=p0)min(1,y1/(1-q))-y0 else y1-max(0,(y0-q)/(1-q))
  lee <- data.table(sample="near (<3%)",outcome="Lee bounds on the effect on moving down (unadjusted)",
        est=100*(y1-y0),lee_lo=100*lo,lee_hi=100*hi,trimmed_share=100*q,y1=100*p1,cf=100*p0)
  list(ladder,rbind(part,diff,lee,fill=TRUE)[,reform:=ref],pre,ov)
}
tabs <- lapply(reforms,main)
for(i in 1:4)save_table(rbindlist(lapply(tabs,`[[`,i)),c("c2_ladder","c6_participation","c7_preannouncement","c8_overlap")[i])
