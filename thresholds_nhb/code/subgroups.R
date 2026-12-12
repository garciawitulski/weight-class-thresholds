source("core.R")
# When the harmonized archive is absent the age/experience analyses in
# weightlifting cannot be recovered from the cleaned adult-division file.
raw_path <- Sys.getenv("OWL_HARMONIZED","cache/owl_harmonized.csv.gz")
full <- file.exists(raw_path)
if(full){
  raw <- fread(raw_path,select=c("fed","date","category","gender","event","lifter_name"),na.strings=NULL)
  raw[,date:=as.IDate(date)]
  raw <- raw[!is.na(date)]
  lab <- ifelse(raw$fed=="AUS",raw$gender,raw$category)
  sex <- ifelse(grepl("women|female|girl",tolower(lab)),"F",ifelse(grepl("\\bmen|\\bmale|boy",tolower(lab)),"M",""))
  nm <- stringi::stri_trans_casefold(stringi::stri_replace_all_regex(stringi::stri_trans_nfkd(raw$lifter_name),"\\p{M}",""))
  raw[,pid:=paste(fed,sex,trimws(gsub("[^a-z0-9]+"," ",nm)),sep="|")]
  raw[,youth:=(fed=="US"&grepl("Age Group",lab)) | (fed=="FFH"&grepl("^U1[0-7]\\b",lab)) |
      (fed=="UK"&grepl("Youth|Under 1[3-7]|U1[3-7]|Development|Boy|Girl",lab)) |
      (fed %in% c("CH","IRE")&grepl("yth|u1[0-7]",tolower(lab))) |
      grepl("youth|u17|u15|u13|u-17|u-15|school|kids|under 1[3-7]|children",event,ignore.case=TRUE)]
  seen <- raw[,.(start=min(date)),by=pid]
}
groups <- function(ref){
  if(ref=="PL2011"){
    readpl <- function(tag)read_data(paste0("pl/ep/PL_IPF11_",tag,"_h120.csv.gz"))
    a <- rbind(readpl("R2011")[,D:=1],readpl("P2009")[,D:=0])[edge=="interior" & returned==1]
    ip <- read_data("raw/ipf_2006_2013.csv.gz")[Event=="SBD" & Federation!="USAPL"]
    ip[,pid:=paste("IPF11",Sex,lifter,sep="|")]
    b <- ip[unique(a[,.(pid,switch)]),on="pid",allow.cartesian=TRUE][Date<switch & Date>=switch-365 & !is.na(Age),.(age=min(Age)),by=.(pid,switch)]
    a[b,on=c("pid","switch"),age:=i.age]
    a[,age_group:=as.character(cut(age,c(0,18,24,40,120),right=FALSE,labels=c("sub-junior (under 18)","junior (18 to 23)","open (24 to 39)","masters (40 or older)")))]
  } else {
    a <- pool(ref)
    if(full){
      youth <- raw[youth==TRUE][unique(a[,.(pid,switch)]),on="pid",allow.cartesian=TRUE][date<switch & date>=switch-365,.(pid,switch)]
      a[,age_group:=fcase(junior==1,"junior (under 20)",masters==1,"masters (35 or older)",default="open (senior)")]
      a[youth,on=c("pid","switch"),age_group:="youth (17 or younger)"]
      a[seen,on="pid",experience:=as.character(cut(as.numeric(switch-i.start)/365.25,c(-1,1,3,200),right=FALSE,
        labels=c("less than 1 year","1 to 3 years","3 years or more")))]
    }
    a[lvl_miss==0,level:=as.character(cut(lvl,c(0,33.34,66.67,100.01),right=FALSE,labels=c("lower third","middle third","upper third")))]
    a[,mass:=as.character(cut(rank(w0,ties.method="first"),quantile(seq_len(.N),0:3/3),include.lowest=TRUE,
                  labels=c("lighter third","middle third","heavier third"))),by=sex]
    a <- a[returned==1]
  }
  a[,sx:=ifelse(sex=="F","women","men")]
  if(ref!="PL2011") a[,position:=paste0(sx,", ",ifelse(!is.na(old_lo)&L_lo-old_lo>=0 & L_lo-old_lo<=1.5,
      "old limit up to 1.5 kg below the new one","no old limit just below"))]
  a
}
run_groups <- function(ref){
  d <- groups(ref); n <- d[dL<3]
  cutoff <- if(ref=="PL2011")20 else 25
  fit <- function(x,y){
    if(min(sum(x$D),sum(1-x$D))<cutoff)return(NULL)
    fd <- paste0("fed_",sort(unique(x$fed))[-1])
    att(x,y,c(xb,intersect(fd,names(x))),seeds=splits)[,.(est,se,n1,n0,y1,cf)]
  }
  dims <- c(sex="sx","age group"="age_group","competitive level"="level",experience="experience","body mass"="mass",
             "sex, by position of the old limit"="position")
  tabs <- rbindlist(lapply(names(dims),function(dim){
    k <- dims[[dim]]
    if(!k %in% names(n))return(NULL)
    n[,group:=get(k)]
    n[!is.na(group),fit(.SD,"down"),by=group][, `:=`(dimension=dim,reform=ref,outcome="moving down")]
  }))
  ag <- NULL
  if("age_group" %in% names(d)){
    sets <- list(d[dL<3],d[dU<3],d[dL<3],d[dU>=3 & dU<8])
    ag <- rbindlist(lapply(seq_len(if(ref=="PL2011")3 else 4),function(i){
      nm <- c("moving down","over the new upper limit","loss of 2% or more of body mass","gain of 2% or more of body mass")[i]
      sets[[i]][!is.na(age_group),fit(.SD,c("down","up_class","loss2","gain2")[i]),by=age_group][,`:=`(outcome=nm,reform=ref)]
    }))
  }
  list(tabs,ag,fit(n,"down"))
}
out <- lapply(c("R18","R25","PL2011"),run_groups)
tab <- rbindlist(lapply(out,`[[`,1))
pooled <- function(est,se,n1,n0)list(est=weighted.mean(est,1/se^2),se=sqrt(1/sum(1/se^2)),n1=sum(n1),n0=sum(n0))
wl <- rbindlist(lapply(out[1:2],`[[`,3))[,pooled(est,se,n1,n0)]
wl[, `:=`(n1=NA_real_,n0=NA_real_)]
sport <- rbind(wl,out[[3]][[3]][,.(est,se,n1,n0)])[, `:=`(reform="sport",dimension="sport",outcome="moving down",group=c("weightlifting (2018 and 2025 pooled)","powerlifting (2011)"))]
combined <- tab[reform!="PL2011" & !startsWith(dimension,"sex,"),if(.N==2)pooled(est,se,n1,n0),by=.(dimension,group,outcome)][,reform:="pooled"]
tab <- rbind(tab,combined,sport,fill=TRUE)
ages <- rbindlist(lapply(out,`[[`,2))
for(name in c("het_subgroups","het_age_outcomes")) {
  x <- if(name=="het_subgroups")tab else ages
  if(full) save_table(x,name) else {
    save_table(x,paste0(name,"_partial"))
    if(!file.exists(paste0("../tables/",name,".csv"))) next
    ref <- fread(paste0("../tables/",name,".csv"))
    by_key <- intersect(c("reform","outcome","dimension","group","age_group"),names(x))
    expected <- ref[x,on=by_key]
    stopifnot(nrow(expected)==nrow(x),!anyNA(expected$est))
    for(k in c("est","se","n1","n0","y1","cf"))stopifnot(isTRUE(all.equal(x[[k]],expected[[k]],tolerance=1e-7)))
  }
}
