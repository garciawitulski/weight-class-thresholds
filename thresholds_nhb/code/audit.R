source("core.R")
source("cohorts.R")
p <- read_data("perf.csv.gz")
variants <- c("(a) as recorded (main analysis)","(b) reform cohort: the 250 g deduction added back to its follow-up weigh-ins",
 "(c) every weigh-in without the costume (national federations adopting the 2023 rule on 1 Oct 2023)",
 "(d) every weigh-in without the costume (national federations adopting the 2023 rule on 26 Jul 2023)")
audit <- function(k){
  a <- pool("R25",function(ep)build(p,episodes[id==ep],k))[returned==1]
  sets <- list(a[dL<3],a[dL<1],a[dU<3],a)
  nm <- c("moving down, up to 3% above the new lower limit","moving down, within 1% above the new lower limit",
          "over the new upper limit, up to 3% below it","mean change of mass (%), all athletes")
  out <- rbindlist(lapply(1:4,function(j){
    z <- att(sets[[j]],c("down","down","up_class","dmass")[j],seeds=splits)
    one <- att(sets[[j]],z$outcome)
    z[,.(variant=variants[k],outcome=nm[j],est=one$est,se=one$se,n1,n0,est_med5=est,split_range)]
  }))
  message(variants[k]," ",out$est[1])
  out
}
save_table(rbindlist(lapply(1:4,audit)),"aud_weighin_2025")
