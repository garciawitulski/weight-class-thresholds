source("core.R")
source("cohorts.R")
r <- read_data("validation_2026.csv.gz")[returned==1]
rates <- r[,.(n=.N,down=100*mean(down),pred=100*mean(`p_down|selected`),nr=100*mean(`p_down|no response`)),
   by=.(status=ifelse(new_lo==1,"new","unchanged"),bin=cut(dL,c(0:6,8,100),right=FALSE,labels=c(paste0(0:5,"-",1:6),"6-8","8+")))]
save_table(rates,"v5_rates_by_distance")
compare_dist <- function(d,s,scope0) {
  if(nrow(d)<50)return(NULL)
  lims <- scales$S26[[s]]; K <- length(lims)+1L
  old <- findInterval(d$w0,lims,left.open=TRUE)+1L; new <- findInterval(d$w1,lims,left.open=TRUE)+1L
  obs <- tabulate(new,K)/nrow(d); static <- tabulate(old,K)/nrow(d)
  rbindlist(lapply(c("selected","no response"),function(m){
    down <- d[[paste0("p_down|",m)]]; up <- d[[paste0("p_up_class|",m)]]
    pred <- sapply(seq_len(K),function(i) sum(down[pmax(1,old-1)==i])+sum(up[pmin(K,old+1)==i])+sum((1-up-down)[old==i]))/nrow(d)
    data.table(scope=scope0,sex=s,model=m,n=nrow(d),tvd_model=50*sum(abs(pred-obs)),tvd_static=50*sum(abs(static-obs)))
  }))
}
feds <- c("all federations","US","IWF","AUS","UK")
save_table(rbindlist(lapply(feds,function(f) rbindlist(lapply(c("M","F"),function(s)
  compare_dist(r[sex==s & (f=="all federations"|fed==f)],s,f))))),"v4_class_distribution")
