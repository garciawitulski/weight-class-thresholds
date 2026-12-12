source("windows.R")
scales <- list(S98pre=list(M=c(56,62,69,77,85,94,105),F=c(48,53,58,63,69,75)),
 S98=list(M=c(56,62,69,77,85,94,105),F=c(48,53,58,63,69,75,90)),
 S18=list(M=c(55,61,67,73,81,89,96,102,109),F=c(45,49,55,59,64,71,76,81,87)),
 S25=list(M=c(60,65,71,79,88,94,110),F=c(48,53,58,63,69,77,86)),
 S26=list(M=c(60,65,70,75,85,95,110),F=c(49,53,57,61,69,77,86)),
 IPFold=list(M=c(52,56,60,67.5,75,82.5,90,100,110,125),F=c(44,48,52,56,60,67.5,75,82.5,90)),
 IPFnew=list(M=c(59,66,74,83,93,105,120),F=c(47,52,57,63,72,84)))
around <- function(w,sx,sc,upper=TRUE){
  lim <- scales[[sc]][[sx[1]]]
  c(NA_real_,lim,NA_real_)[1L+findInterval(w,lim,left.open=TRUE)+as.integer(upper)]
}
build <- function(p,r,variant=1,be=r$switch){
  w <- windows(p,r,be); b <- w[[1]]; z <- w[[2]]; f <- r$fed
  end <- as.IDate(if(f %in% names(deduct))deduct[f] else "2100-01-01")
  if(variant==2 && r$mode=="real") z[date>=end,bw:=bw+.25]
  if(variant>2){
    begin <- as.IDate(if(f=="IWF"||variant==4)"2023-07-26" else "2023-10-01")
    b[date>=begin & date<end,bw:=bw-.25]; z[date>=begin & date<end,bw:=bw-.25]
  }
  a <- b[,.(xid=xid[1],sex=sex[1],w0=median(bw),n_base=uniqueN(date),w_last=last(bw),
       masters=as.numeric(any(div=="Masters",na.rm=TRUE)),junior=as.numeric(any(div=="Junior",na.rm=TRUE)),
       nat_base=as.numeric(any(meet_type %in% c("international","national"))),
       tot0=if(any(tot>0,na.rm=TRUE)) as.numeric(max(tot,na.rm=TRUE)) else NA_real_),by=pid]
  a[, `:=`(fed=f,episode=r$id,switch=r$switch,real=as.integer(r$mode=="real"))]
  a[, `:=`(L_lo=around(w0,sex,r$new,FALSE),L_up=around(w0,sex,r$new),
      old_lo=around(w0,sex,r$old,FALSE),old_up=around(w0,sex,r$old)),by=sex]
  a[, `:=`(edge=fifelse(is.na(L_lo),"lightest class",fifelse(is.na(L_up),"open top class","interior")),
    dL=100*(w0-L_lo)/w0,dU=100*(L_up-w0)/w0,kg_below_old=old_up-w0,
    female=as.numeric(sex=="F"),lw0=log(w0),lnb=log(n_base))]
  a[,lvl:=rank(tot0,na.last="keep")/sum(!is.na(tot0))*100,by=.(sex,old_up)]
  a[,lvl_miss:=as.numeric(is.na(lvl))][is.na(lvl),lvl:=50]
  a[, `:=`(lvl2=(lvl-50)^2/100,lw0_f=lw0*female,bunched_old=as.numeric(kg_below_old %between% c(0,1)))]
  o <- z[,.(w1=median(bw),w1_first=first(bw),minbw=if(.N)min(bw) else NA_real_,n_post=uniqueN(date)),by=pid]
  a <- o[a,on="pid"]
  a[, `:=`(returned=as.numeric(!is.na(w1)),down=as.numeric(w1<=L_lo),up_class=as.numeric(w1>L_up),
      down_first=as.numeric(w1_first<=L_lo),dmass=100*(w1-w0)/w0,any_down=as.numeric(!is.na(minbw)&minbw<=L_lo))]
  a[, `:=`(loss2=as.numeric(dmass<= -2),gain2=as.numeric(dmass>=2))]
  a[returned==1, `:=`(at_new_limit=as.numeric(fcoalesce(around(w1,sex,r$new)-w1,Inf)<=1),
     at_old_limit=as.numeric(fcoalesce(around(w1,sex,r$old)-w1,Inf)<=1)),by=sex]
  a
}
