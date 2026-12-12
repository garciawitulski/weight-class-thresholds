source("core.R")
source("windows.R")
source("date_order.R")
p <- read_data("perf.csv.gz")
l <- read_data("lifts.csv.gz")
stopifnot(identical(p$pid,l$pid),identical(p$date,l$date))
for(v in c("sn","cj","made","att")) set(p,j=v,value=l[[v]])
rm(l)
p[, `:=`(sin=sinclair(tot,bw,sex),allo=ifelse(tot>0,tot/bw^(2/3),NA_real_))]
p[,sinadj:=sin]
for(f in names(deduct)) p[fed==f & date>=as.IDate(deduct[f]),sinadj:=sinclair(tot,bw+.25,sex)]
agg <- function(d,post){
  z <- d[,.(tot=median(as.numeric(tot[tot>0]),na.rm=TRUE),sn=median(as.numeric(sn[sn>0]),na.rm=TRUE),
       cj=median(as.numeric(cj[cj>0]),na.rm=TRUE),sin=median(sin,na.rm=TRUE),
       sinadj=median(if(post)sinadj else sin,na.rm=TRUE),allo=median(allo,na.rm=TRUE),
       succ=sum(made,na.rm=TRUE)/sum(att,na.rm=TRUE),bomb=mean(tot<=0,na.rm=TRUE),
       tot_first=as.numeric(if(post)tot[1] else tot[.N])),by=pid]
  z[!is.finite(succ),succ:=NA_real_]
  z
}
vars <- c("tot","sn","cj","sin","sinadj","allo","tot_first","succ","bomb")
addperf <- function(ep){
  w <- windows(p,episodes[id==ep],sorted=FALSE)
  cohort <- read_data(paste0("ep/",ep,".csv.gz"))
  w <- lapply(w,function(d) {
    d <- d[pid %in% cohort$pid]
    d[date_order(d$date)]
  })
  a <- cohort[edge=="interior" & returned==1]
  b <- agg(w[[1]],FALSE)[a,on="pid"]; z <- agg(w[[2]],TRUE)[a,on="pid"]
  for(v in vars) {
    bv <- b[[v]]; zv <- z[[v]]
    change <- if(v %in% c("succ","bomb"))100*(zv-bv) else ifelse(bv>0 & zv>0,100*(zv/bv-1),NA_real_)
    set(a,j=paste0("d",v),value=change)
  }
  a
}
summarise_groups <- function(a,ys,dim,group){
  rbindlist(lapply(unique(na.omit(group)),function(g){
    d <- a[which(group==g)]
    use <- ys[vapply(ys,function(y) {
      tr <- d$D[!is.na(d[[y]])]; min(sum(tr),sum(1-tr))>=40 || dim!="distance band"
    },logical(1))]
    if(!length(use)) return(NULL)
    att(d,use,seeds=splits,pct="down")[,.(sample=dim,group=g,outcome,est,se,n1,n0,y1,cf)]
  }))
}
run_perf <- function(ref){
  a <- pool(ref,addperf)
  ys <- paste0("d",vars); if(ref=="R18") ys <- setdiff(ys,"dsinadj")
  for(v in setdiff(ys,c("dsucc","dbomb"))){
    x <- a[[v]]; q <- quantile(x,c(.01,.99),na.rm=TRUE)
    set(a,j=v,value=pmin(q[2],pmax(q[1],x)))
  }
  performance_iv(a,ref)

  n <- a[dL<3]; f <- a[dL>=5]
  E <- rbind(summarise_groups(n,c(ys,"down"),"up to 3% above a new lower limit",rep("all",nrow(n))),
           summarise_groups(f,c(ys,"down"),"5% or more above the new lower limit",rep("all",nrow(f))))
  save_table(E,paste0("performance_main_",ref))
  bands <- as.character(cut(a$dL,c(0,1,2,3,5,8,100),right=FALSE,labels=c("0-1%","1-2%","2-3%","3-5%","5-8%","8% or more")))
  level <- ifelse(n$lvl_miss==1,NA,as.character(cut(n$lvl,c(0,33.34,66.67,100.01),right=FALSE,labels=c("lower third","middle third","upper third"))))
  E <- rbind(E,summarise_groups(a,ys,"distance band",bands),summarise_groups(n,ys,"sex",ifelse(n$sex=="F","women","men")),
       summarise_groups(n,ys,"competitive level",level))
  E[,reform:=ref]
  save_table(E,paste0("performance_all_",ref))
  E
}
source("performance_iv.R")
E <- rbindlist(lapply(c("R18","R25"),run_perf))
combine_iv()
source("performance_pool.R")
