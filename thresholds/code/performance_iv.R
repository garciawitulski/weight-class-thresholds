source("regression.R")
performance_iv <- function(a,ref) {
  n <- a[near==1]; both <- a[near==1|far==1]
  lad <- rbindlist(lapply(c("dtot","dsin"),function(v){
    d <- n[!is.na(get(v))]; y <- d[[v]]
    key <- ifelse(is.na(d$old_up),NA_character_,paste0(d$fed,"_",d$old_up,".0"))
    cls <- sapply(sort(unique(key))[-1],function(k)as.numeric(!is.na(key)&key==k))
    b <- both[!is.na(get(v))]
    o <- rbind(reg(y,cbind(d$D,1),d$xid),reg(y,cbind(d$D,1,mat(d)),d$xid),
        reg(y,cbind(d$D,1,mat(d),cls),d$xid),
        reg(b[[v]],cbind(b$D*b$near,1,b$near,fedD(b),mat(b)),b$xid))
    o[,.(reform=ref,outcome=v,model=c("(1) unadjusted","(2) with covariates","(3) with federation-by-class fixed effects",
       "(4) near-far contrast with a cohort effect for each federation"),est,se,n)]
  }))
  fit <- function(d,v,interaction){
    d <- d[!is.na(get(v))]
    ctrl <- if(interaction) cbind(d$near,fedD(d),mat(d)) else mat(d)
    C <- cbind(1,ctrl[,apply(ctrl,2,sd)>0,drop=FALSE])
    Z <- cbind(if(interaction)d$near*d$D else d$D,C)
    W <- cbind(d$down,C)
    fit <- reg(d[[v]],W,d$xid,Z=Z,iv=TRUE)
    fs <- drop(inv(Z,max(dim(Z))*.Machine$double.eps)%*%d$down)[1]
    name <- if(interaction)"reform cohort x near a new limit (near and far groups)" else "reform cohort (near group only)"
    fit[,.(reform=ref,instrument=name,outcome=v,est,se,first_stage=fs,n)]
  }
  iv <- rbindlist(lapply(c("dtot","dsn","dcj","dsin","dallo","dsucc","dbomb","dtot_first"),
        function(v)rbind(fit(n,v,FALSE),fit(both,v,TRUE))))
  save_table(iv,paste0("iv_",ref));save_table(lad,paste0("ladder_",ref))
}
combine_iv <- function() {
  both <- function(prefix) rbindlist(lapply(c("R18","R25"),function(s)fread(paste0("results/",prefix,s,".csv"))))
  iv <- both("iv_"); lad <- both("ladder_")
  pooled <- iv[,.(est=weighted.mean(est,1/se^2),se=sqrt(1/sum(1/se^2)),n=sum(n)),by=.(instrument,outcome)]
  save_table(rbind(iv,pooled[,reform:="pooled"],fill=TRUE),"prf_iv")
  e <- both("performance_all_")[startsWith(sample,"up to") & outcome %in% c("dtot","dsin"),
     .(reform,outcome,model="AIPW (estimator of the main analysis)",est,se,n=n1+n0)]
  save_table(rbind(lad,e),"prf_ladder")
}
