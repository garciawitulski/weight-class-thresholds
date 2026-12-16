source("core.R")
reforms <- c("R18","R25")
causal <- function(ref){
  a <- pool(ref)
  ret <- a[returned==1]
  sets <- list("near the new lower limit (<3% above)"=ret[dL<3],
               "near the new upper limit (<3% below)"=ret[dU<3],
               "all interior athletes"=ret)
  ys <- c("down","up_class","stay","loss2","gain2","dmass","absd","at_new_limit","at_old_limit","down_first")
  rbindlist(lapply(names(sets),function(g) att(sets[[g]],ys)[, `:=`(reform=ref,sample=g)]))
}
c5 <- rbindlist(lapply(reforms,causal))
c5[,p:=2*pnorm(-abs(est/se))][,q_bh:=p.adjust(p,"BH")]
save_table(c5,"c5_outcomes")
cohorts <- function(ref) rbindlist(lapply(ids(ref),function(ep){
  d <- read_data(paste0("ep/",ep,".csv.gz")); n <- nrow(d)
  a <- d[edge=="interior"]; z <- a[returned==1]
  a[,.(reform=ref,fed=fed[1],cohort=if(real[1]==1)"reform" else "comparison",switch=switch[1],
       athletes=n,interior=.N,female_pct=100*mean(female),median_mass=median(w0),n_base_mean=mean(n_base),
       returners=nrow(z),return_pct=100*mean(returned),near=sum(z$dL<3),far=sum(z$dL>=5),
       down_near=100*z[dL<3,mean(down)],down_far=100*z[dL>=5,mean(down)],
       dmass_mean=mean(z$dmass),dmass_sd=sd(z$dmass))]
}))
save_table(rbindlist(lapply(reforms,cohorts)),"c1_cohorts")
meta <- function(est,se) {
  k <- length(est); w <- 1/se^2; fe <- weighted.mean(est,w); Q <- sum(w*(est-fe)^2)
  t2 <- if(k>1)max(0,(Q-k+1)/(sum(w)-sum(w^2)/sum(w))) else 0
  wr <- 1/(se^2+t2); re <- weighted.mean(est,wr); rs <- sqrt(1/sum(wr))
  if(k>1) rs <- max(rs,sqrt(sum(wr*(est-re)^2)/(k-1)/sum(wr)))
  h <- rs*if(k>1) qt(.975,k-1) else 1.96
  list(fe=fe,fe_se=sqrt(1/sum(w)),re=re,re_se=rs,re_lo=re-h,re_hi=re+h,tau=sqrt(t2),
       I2=if(Q>0)100*max(0,(Q-k+1)/Q) else 0,Q=Q,k=k,p_re=2*pt(-abs(re/rs),if(k>1) k-1 else Inf))
}
c4e <- rbindlist(lapply(reforms,function(ref) {
  a <- pool(ref)[returned==1]
  a[,group:=cut(dL,c(0,3,5,Inf),right=FALSE,labels=c("near (<3%)","middle (3-5%)","far (5%+)"))]
  a[,if(min(sum(D),sum(1-D))>=20) att(.SD,"down",xb),by=.(fed,group)][,reform:=ref]
}))
save_table(c4e[,outcome:=NULL],"c4_episodes")
save_table(rbind(c4e[,meta(est,se),by=group][,scope:="both reforms"],
  c4e[,meta(est,se),by=.(group,scope=ifelse(reform=="R18","2018","2025"))],use.names=TRUE),"c4_meta")
distance <- function(a) {
  out <- list()
  for(v in c("dL","dU")) {
    ys <- if(v=="dL") c("down","loss2","at_new_limit","dmass") else c("up_class","gain2","at_new_limit")
    a[,group:=cut(get(v),c(0:6,8,100),right=FALSE,labels=c(paste0(0:5,"-",1:6),"6-8","8+"))]
    out[[v]] <- a[!is.na(group),if(min(sum(D),sum(1-D))>=25) att(.SD,ys),by=group][,
      axis:=if(v=="dL")"distance above the new lower limit (%)" else "distance below the new upper limit (%)"]
  }
  rbindlist(out)
}
save_table(rbindlist(lapply(reforms,function(ref) distance(pool(ref)[returned==1])[,reform:=ref])),"c4_distance")
