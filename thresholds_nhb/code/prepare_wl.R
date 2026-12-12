# Rebuild analysis cohorts from cleaned weigh-ins. Do not export identifiers.
source("core.R")
source("cohorts.R")
p <- read_data("perf.csv.gz")
dir.create("cache/ep",recursive=TRUE,showWarnings=FALSE)
cutoff <- as.IDate("2026-08-01")
pre <- p[date<cutoff]
ranking <- function(weight,total,lim){
  j <- findInterval(weight,lim,left.open=TRUE)
  pct <- function(k){
    s <- rep(NA_real_,length(j))
    for(i in 0:length(lim)){
      vals <- sort(total[j==i])
      if(length(vals)>=5) s[j+k==i] <- 100*findInterval(total[j+k==i],vals)/length(vals)
    }
    s
  }
  cur <- pct(0)
  list(cur,pct(-1)-cur,cur-pct(1))
}
prepare <- function(e,post=FALSE){
  be <- e$switch
  if(endsWith(e$id,"_preann")){
    ann <- as.IDate(if(e$new=="S18")"2018-07-05" else "2024-12-20")
    sw <- episodes[id==paste0(e$fed,"_R",substring(e$new,2)),switch]
    be <- be-as.integer(sw-ann)
  }
  a <- build(if(post)p else pre,e,be=be)
  stopifnot(nrow(a)==e$cohort,a[edge=="interior",.N]==e$interior)
  if(e$outcomes==1)stopifnot(a[edge=="interior",sum(returned)]==e$returners)
  a[, `:=`(old=e$old,new=e$new,kg_above_old=w0-old_lo,shift_lo=L_lo-old_lo,shift_up=L_up-old_up)]
  a[,c("rank_cur","rank_gain_down","rank_loss_up"):=ranking(w0,tot0,scales[[e$new]][[sex[1]]]),by=sex]
  a[,rank_miss:=as.numeric(is.na(rank_gain_down))]
  for(v in c("rank_gain_down","rank_loss_up")){
    z <- a[[v]]; z[is.na(z)] <- if(all(is.na(z)))0 else median(z,na.rm=TRUE)
    set(a,j=paste0(v,"_f"),value=z)
  }
  if(e$outcomes==0 && !post) a[,c("w1","w1_first","minbw","n_post","returned","down","up_class","down_first","dmass","any_down","loss2","gain2","at_new_limit","at_old_limit"):=NULL]
  a
}
active <- episodes[id %in% c(ids("R18"),ids("R25"))|endsWith(id,"_preann")|role %in% c("reform","stable scale")|endsWith(id,"_R26_features")]
for(i in seq_len(nrow(active))){
  e <- active[i]
  fwrite(prepare(e),file.path("cache/ep",paste0(e$id,".csv.gz")))
}
message("Built ",nrow(active)," weightlifting episode files")
# Only now attach follow-up outcomes for the retrospective validation.
test <- active[endsWith(id,"_R26_features")]
obs <- rbindlist(lapply(seq_len(nrow(test)),function(i){
  e <- test[i]; a <- prepare(e,TRUE)[edge=="interior"]
  z <- windows(p,e)[[2]][,.(first_post=min(date)),by=pid]
  a[z,on="pid",first_post:=i.first_post]
  a[, `:=`(at_lo=as.numeric((L_lo-w1) %between% c(0,1)),at_up=as.numeric((L_up-w1) %between% c(0,1)))]
  a
}))
f <- read_data("pred_2026_frozen_noname.csv")
for(k in c("xid","fed","sex","w0","n_base","L_lo","L_up","old_lo","old_up","lvl")) {
  if(!isTRUE(all.equal(f[[k]],obs[[k]],tolerance=1e-9)))stop("Frozen cohort mismatch: ",k)
}
for(k in c("returned","w1","n_post","first_post","down","loss2","at_lo","up_class","gain2","at_up"))set(f,j=k,value=obs[[k]])
fwrite(f,"cache/validation_2026.csv.gz")
