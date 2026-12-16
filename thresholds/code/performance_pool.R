tests <- function(est,se) {
  w <- 1/se^2; m <- weighted.mean(est,w)
  q <- sum(w*(est-m)^2); k <- length(est)
  list(groups=k,chi2=q,df=k-1,p=pchisq(q,k-1,lower.tail=FALSE))
}
labels <- c(dtot="total (%)",dsn="best snatch (%)",dcj="best clean and jerk (%)",dsin="Sinclair total (%)",
 dsinadj="Sinclair total, 250 g deduction added back (%)",dallo="total over body mass^(2/3) (%)",
 dtot_first="total, first competition after the switch against the last before (%)",
 dsucc="successful attempts (percentage points)",dbomb="competitions without a total (percentage points)",down="moving down (percentage points)")
pooled <- function(x,s) c(weighted.mean(x,1/s^2),sqrt(1/sum(1/s^2)))
nf <- E[group=="all",.(near=est[1],near_se=se[1],far=est[2],far_se=se[2],
       diff=est[1]-est[2],diff_se=sqrt(sum(se^2))),by=.(reform,outcome)]
nfpool <- nf[,if(.N==2) as.list(c(pooled(near,near_se),pooled(far,far_se),pooled(diff,diff_se))),by=outcome]
setnames(nfpool,c("outcome","near","near_se","far","far_se","diff","diff_se"))
save_table(rbind(nf,nfpool[,reform:="pooled"],use.names=TRUE)[,label:=labels[outcome]],"prf_nearfar")
e <- E[outcome!="down"]
p0 <- e[,if(.N==2) .(est=weighted.mean(est,1/se^2),se=sqrt(1/sum(1/se^2)),n1=sum(n1),n0=sum(n0)),by=.(sample,group,outcome)]
e <- rbind(e,p0[,reform:="pooled"],fill=TRUE)
save_table(e[,outcome_label:=labels[outcome]],"prf_effects")
t0 <- e[group!="all" & outcome %in% c("dtot","dsn","dcj","dsin","dsucc","dbomb"),
  if(.N>=2)tests(est,se),by=.(reform,dimension=sample,outcome)]
save_table(t0[,q_bh:=p.adjust(p,"BH")],"prf_tests")
