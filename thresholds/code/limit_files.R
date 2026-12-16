source("core.R")
source("windows.R")
p <- read_data("perf.csv.gz")
events <- p[lab_plus==FALSE & !is.na(lab_lim),.(event=event[1],date=min(date),n=.N,at_share=mean(round(lab_lim-bw,2)==0)),by=.(fed,file)]
flags <- events[n>=15 & at_share>=.8][,limit_file:=TRUE]
save_table(flags,"aud_limit_files")
p[,flag:=FALSE][flags,on=c("fed","file"),flag:=TRUE]
q <- p[date>=as.IDate("2021-01-01") & lab_plus==FALSE & !is.na(lab_lim) & !flag]
q[,gap:=round(lab_lim-bw,2)]
q <- q[gap>=-.3 & gap<=2]
q[,quarter:=paste0(year(date),"Q",quarter(date))]
q[,period:=fcase(date<as.IDate("2023-07-26"),"underwear, no deduction (to 25 Jul 2023)",
  date<as.IDate("2025-03-17"),"costume, up to 250 g off if over (26 Jul 2023 to 16 Mar 2025)",
  default="costume, 250 g off for every athlete (from 17 Mar 2025)")]
describe <- function(gap) list(n=length(gap),over_limit_pct=100*mean(gap<0),at_limit_pct=100*mean(gap==0),within_250g_pct=100*mean(gap>0&gap<=.25))
save_table(q[,describe(gap),by=.(fed,quarter)][n>=80],"aud_limit_records")
save_table(q[,describe(gap),by=.(fed,period)],"aud_limit_periods")
sensitivity <- function(ref){
  a <- pool(ref,function(ep){
    z <- rbindlist(windows(p,episodes[id==ep]))
    flagged <- z[flag==TRUE,unique(pid)]
    read_data(paste0("ep/",ep,".csv.gz"))[,flag:=pid %in% flagged]
  })[returned==1]
  rbindlist(lapply(c(FALSE,TRUE),function(exclude) rbindlist(lapply(c("down","dmass"),function(v){
    b <- if(v=="down")a[near==1] else a
    z <- att(b[!flag|!exclude],v,seeds=splits)
    z[,.(reform=ref,sample=if(exclude)"without athletes with a record from such an event" else "all returners (main analysis)",
       outcome=if(v=="down")"moving down, up to 3% above the new lower limit" else "mean change of mass (%), all athletes",
       est,se,n1,n0,flagged_reform=b[D==1,sum(flag)],flagged_comparison=b[D==0,sum(flag)])]
  }))))
}
save_table(rbindlist(lapply(c("R18","R25"),sensitivity)),"aud_limit_files_sens")
