source("core.R")
freeze <- jsonlite::fromJSON("../logs/freeze.json")
path <- "../data/pred_2026_frozen_noname.csv"
stopifnot(identical(digest::digest(readBin(path,"raw",file.size(path)),serialize=FALSE,algo="sha256"),"9f5d59ad23586499b3e6fbf38115eaee2064141b48b4a6334d514ba6b4878f7c"))
v <- read_data("validation_2026.csv.gz")
frozen <- read_data("pred_2026_frozen_noname.csv")
stopifnot(identical(frozen$xid,v$xid),identical(frozen$fed,v$fed),nrow(v)==nrow(frozen))
predcols <- grep("^p_",names(frozen),value=TRUE)
stopifnot(all(vapply(predcols,function(k) identical(frozen[[k]],v[[k]]),logical(1))))
p <- read_data("perf.csv.gz")
lastdate <- p[date>=as.IDate(freeze$blind_from),.(last=max(date)),by=fed]
v0 <- v[,.(interior=.N,returners=sum(returned),new_lo=mean(new_lo),return_pct=100*mean(returned),first_new_scale=min(first_post,na.rm=TRUE)),by=fed]
save_table(lastdate[v0,on="fed"],"v0_cohorts_2026")
rm(p,frozen)
r <- v[returned==1]
targets <- c("down","loss2","at_lo","up_class","gain2","at_up")
models <- c("base rate","no response","distance only","behavioural logit","behavioural logit + federation","spline logit","gradient boosting","selected")
deciles <- function(y,p) {
  q <- unique(quantile(p,0:10/10,type=7))
  if(length(q)<2) return(NULL)
  g <- data.table(y,p,b=cut(p,q,include.lowest=TRUE,labels=FALSE))[,.(obs=mean(y),pred=mean(p),n=.N),by=b][order(b)]
  g[, `:=`(se=sqrt(obs*(1-obs)/n),decile=.I,b=NULL)]
}
# Pairwise summation may produce a positive standard deviation for constant
# scores. In that case the reference AUC is 0.5 and no calibration bins exist.
constant_sum <- function(x,n){
  if(n<=128L){
    n8 <- n%/%8L
    s <- 0
    if(n8>0L)for(i in seq_len(n8))s <- s+x
    s <- 8*s
    for(i in seq_len(n%%8L))s <- s+x
    return(s)
  }
  k <- (n%/%16L)*8L
  constant_sum(x,k)+constant_sum(x,n-k)
}
metrics <- function(y,pr){
  p <- pmax(.0001,pmin(.9999,pr)); n1 <- sum(y); n0 <- length(y)-n1
  auc <- (sum(rank(p)[y==1])-n1*(n1+1)/2)/(n1*n0)
  if(min(p)==max(p)){
    coef <- c(NA_real_,NA_real_)
    if(constant_sum(p[1],length(p))/length(p)==p[1]) {
      auc <- NA_real_; ece <- 100*abs(mean(y)-mean(p))
    } else ece <- NA_real_
  } else {
    coef <- glm.fit(cbind(1,qlogis(p)),y,family=binomial(),control=glm.control(epsilon=1e-13,maxit=100))$coefficients
    ece <- deciles(y,p)[,100*weighted.mean(abs(obs-pred),n)]
  }
  data.table(n=length(y),rate=100*mean(y),pred=100*mean(p),citl=100*(mean(y)-mean(p)),
     brier=mean((p-y)^2),logloss=-mean(y*log(p)+(1-y)*log1p(-p)),auc=auc,
     cal_int=coef[1],cal_slope=coef[2],ece=ece)
}
all_metrics <- function(tg){
  flag <- if(tg %in% targets[1:3])r$new_lo else r$new_up
  known <- r$fed %in% c("US","IWF","AUS","UK")
  scopes <- c(list("all federations"=seq_len(nrow(r))),split(seq_len(nrow(r)),r$fed),
    list("seen federations"=which(known),"unseen federations (CH, IRE)"=which(!known),"limit new"=which(flag==1),"limit unchanged"=which(flag==0)))
  rbindlist(lapply(names(scopes),function(g) {
    i <- scopes[[g]]; y <- r[[tg]][i]
    if(length(y)<30||length(unique(y))<2)return(NULL)
    z <- rbindlist(lapply(models,function(m)metrics(y,r[[paste0("p_",tg,"|",m)]][i])[,model:=m]))
    z[, `:=`(target=tg,scope=g,selected_class=freeze$selected[[tg]],bss_base_rate=1-brier/brier[model=="base rate"],
       bss_no_response=1-brier/brier[model=="no response"])]
  }))
}
save_table(rbindlist(lapply(targets,all_metrics)),"v1_metrics")
v2 <- rbindlist(lapply(targets,function(tg)rbindlist(lapply(c("selected","no response","distance only","gradient boosting","behavioural logit"),function(m){
  deciles(r[[tg]],r[[paste0("p_",tg,"|",m)]])[, `:=`(target=tg,model=m)]
}))))
save_table(v2,"v2_calibration")
