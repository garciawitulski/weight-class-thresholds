episodes <- read_data("episodes.csv")
deduct <- c(IWF="2025-03-17",UK="2025-03-13",US="2025-06-01")
windows <- function(p,r,be=r$switch,H=r$H,sorted=TRUE) {
  S <- r$switch; f <- r$fed
  b <- p[fed==f & date>=be-365 & date<be]
  z <- p[fed==f & date>=S & date<S+H]
  if(r$mode %in% c("real","control")){
    oldcol <- paste0("sh_",r$old); newcol <- paste0("sh_",r$new)
    b <- b[get(oldcol)>=get(newcol)]
    z <- if(r$mode=="real") z[get(newcol)>=get(oldcol)] else z[get(oldcol)>=get(newcol)]
  }
  if(!sorted) return(list(b,z))
  list(setorder(b,pid,date),setorder(z,pid,date))
}
sinclair <- function(tot,bw,sex){
  A <- ifelse(sex=="F",0.787004341,0.722762521)
  b <- ifelse(sex=="F",153.757,193.609)
  ifelse(tot>0,tot*ifelse(bw<b,10^(A*log10(bw/b)^2),1),NA_real_)
}
