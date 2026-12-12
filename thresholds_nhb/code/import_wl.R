# Optional import from a pinned checkout or from its harmonised local export.
source("core.R")
source("cohorts.R")
stopifnot(requireNamespace("stringi",quietly=TRUE))
dir.create("cache",showWarnings=FALSE)
path <- Sys.getenv("OWL_HARMONIZED","cache/owl_harmonized.csv.gz")
read_chr <- function(file) fread(file,colClasses="character",na.strings=NULL,encoding="UTF-8",showProgress=FALSE)
if(!file.exists(path)){
  repo <- Sys.getenv("OWL_REPO","cache/OpenWeightlifting")
  stopifnot(dir.exists(file.path(repo,"event_data")))
  # Resolve the study revision in the source checkout before reading any files.
  revision <- function(id) {
    value <- system2("git",c("-C",shQuote(repo),"rev-parse","--verify",id),stdout=TRUE)
    if(length(value)!=1L || !is.null(attr(value,"status")) || !grepl("^[0-9a-f]{40}$",value))
      stop("Cannot resolve the OpenWeightlifting revision. Use a checkout with the study revision in its history.")
    value
  }
  if(!identical(revision("HEAD"),revision("46bff62fcb2e")))
    stop("The OpenWeightlifting checkout does not match the study version linked in the README.")
  old <- c("meet","lifter","body_weight_(kg)","age_category",paste0("snatch_lift_",1:3),paste0("c&j_lift_",1:3),"best_c&j")
  new <- c("event","lifter_name","bodyweight","category",paste0("snatch_",1:3),paste0("cj_",1:3),"best_cj")
  raw <- rbindlist(lapply(c("US","IWF","AUS","UK","FFH","CH","IRE"),function(f){
    files <- sort(list.files(file.path(repo,"event_data",f),pattern="[.]csv$",full.names=TRUE))
    rbindlist(lapply(files,function(file0){
      a <- read_chr(file0)
      setnames(a,old,new,skip_absent=TRUE)
      a[,`:=`(fed=f,file=tools::file_path_sans_ext(basename(file0)))]
    }),fill=TRUE,use.names=TRUE)
  }),fill=TRUE,use.names=TRUE)
  stopifnot(nrow(raw)==595286)
  fwrite(raw,"cache/owl_harmonized.csv.gz")
} else raw <- read_chr(path)
stopifnot(nrow(raw)==595286)
normalize <- function(x){
  s <- stringi::stri_replace_all_regex(stringi::stri_trans_nfkd(x),"\\p{M}","")
  trimws(gsub("[^a-z0-9]+"," ",stringi::stri_trans_casefold(s)))
}
num <- function(x)suppressWarnings(as.numeric(x))
raw[,`:=`(date=as.IDate(date,format="%Y-%m-%d"),key=normalize(lifter_name),bw=num(bodyweight),tot=num(total))]
raw[is.na(category),category:=""];raw[is.na(gender),gender:=""]
lab <- with(raw,ifelse(fed=="AUS",gender,category))
low <- tolower(lab)
raw[,`:=`(sex=fcase(grepl("women|female|girl",low),"F",grepl("\\bmen|\\bmale|boy",low),"M",default=""),
  lab_lim=num(stringi::stri_match_last_regex(lab,"(\\d+(?:\\.\\d+)?)\\D*$")[,2]),
  lab_plus=grepl("(\\+\\s*\\d+(\\.\\d+)?|\\d\\s*\\+|>\\s*\\d+(\\.\\d+)?)\\s*(kg)?\\s*$",low),
  lab=lab,low=low,div="Open",meet_type="unclassified")]
raw[fed=="US",div:=fcase(grepl("^Open (Men|Women)'s",lab),"Open",startsWith(lab,"Junior"),"Junior",grepl("Masters",lab),"Masters",default="Excluded")]
raw[fed=="IWF"&grepl("junior",event,ignore.case=TRUE),div:="Junior"]
raw[fed=="UK",div:=fcase(grepl("Youth|Development|Boy|Girl",lab),"Excluded",grepl("Masters",lab),"Masters",grepl("Junior",lab),"Junior",default="Open")]
raw[fed=="FFH",div:=fcase(startsWith(lab,"SEN"),"Open",startsWith(lab,"U20"),"Junior",grepl("^[MW][0-9]",lab),"Masters",default="Excluded")]
raw[fed %in% c("CH","IRE"),div:=fcase(grepl("yth|u1[0-7]",low),"Excluded",grepl("\\b[mw][0-9]{2}\\b",low),"Masters",grepl("\\bjr\\b|u20",low),"Junior",default="Open")]
raw[fed!="US"&grepl("youth|u17|u15|u13|u-17|u-15|school|kids|under 1[3-7]|children",event,ignore.case=TRUE),div:="Excluded"]
raw[fed=="IWF",meet_type:="international"]
raw[fed=="US",meet_type:=ifelse(grepl("national|american open|olympic trials|north american|world championships|pan american",event,ignore.case=TRUE),"national","local")]
attempts <- c(paste0("snatch_",1:3),paste0("cj_",1:3))
p <- unique(raw,by=c("fed","file","key","category","gender","bw",attempts,"tot"))
p <- p[sex!="" & !is.na(date) & date<as.IDate("2026-11-29") & div!="Excluded" & bw %between% c(35,250)]
wl <- c("S98pre","S98","S18","S25","S26")
p[,ok:=lab_lim %in% unlist(lapply(scales[wl],function(z)z[[sex[1]]])),by=sex]
p <- p[ok|fed=="US"]
p[,`:=`(pid=paste(fed,sex,key,sep="|"),pri=match(div,c("Open","Junior","Masters")),fnum=fcoalesce(num(file),0))]
setorder(p,pid,date,bw,pri,fnum)
dedup <- function(x){
  keep <- logical(length(x)); prev <- -Inf
  for(i in seq_along(x))if(x[i]-prev>.5){keep[i] <- TRUE;prev <- x[i]}
  keep
}
p[,keep:=if(.N>1)dedup(bw) else TRUE,by=.(pid,date)]
p <- p[keep==TRUE]
same_day <- p[,.(conflict=max(bw)/min(bw)>1.1),by=.(pid,date)][conflict==TRUE,pid]
setorder(p,pid,date,fnum)
p[,outlier:={
  z <- log(bw); left <- shift(z); right <- shift(z,type="lead")
  span <- as.numeric(shift(date,type="lead")-shift(date))
  fcoalesce(abs(z-left)>.15 & abs(right-z)>.15 & sign(z-left)== -sign(right-z) & abs(right-left)<.10 & span<=365,FALSE)
},by=pid]
p[,nd:=sum(outlier),by=pid]
p <- p[nd<2 & !outlier & !pid %in% same_day]
# Reproduce first-observed person linkage, including surname-first records.
nm <- unique(p[,.(sex,key,lifter_name)],by=c("sex","key"))
tok <- strsplit(trimws(nm$lifter_name),"\\s+")
tokens <- unlist(tok)
clean <- normalize(tokens)
upper <- stringi::stri_detect_regex(tokens,"\\p{Lu}") & !stringi::stri_detect_regex(tokens,"\\p{Ll}") & nchar(clean)>1
idx <- split(seq_along(tokens),rep(seq_along(tok),lengths(tok)))
link <- function(){
  parent <- seq_len(nrow(nm)); seen <- new.env(hash=TRUE,parent=emptyenv())
  root_of <- function(i){while(parent[i]!=i)i <- parent[i]; i}
  for(i in seq_len(nrow(nm))){
    j <- idx[[as.character(i)]]
    j <- j[nzchar(clean[j])]
    if(!length(j))next
    if(upper[j[1]] && !all(upper[j])){
      k <- which(!upper[j])[1]
      first <- clean[j[k]]; surnames <- clean[j[seq_len(k-1L)]]
    } else {
      first <- clean[j[1]]; surnames <- if(length(j)>1)clean[j[length(j)]] else ""
    }
    for(s in surnames){
      id <- paste(nm$sex[i],first,s,sep="|")
      if(is.null(seen[[id]]))seen[[id]] <- i else parent[root_of(i)] <- root_of(seen[[id]])
    }
  }
  sprintf("x%06d",vapply(seq_along(parent),root_of,integer(1))-1L)
}
nm[,xid:=link()]
p[nm,on=c("sex","key"),xid:=i.xid]
stopifnot(nrow(p)==463755,uniqueN(p$pid)==100407,uniqueN(p$xid)==97323)
for(sc in wl){
  p[,valid:={
    lim <- scales[[sc]][[sex[1]]]
    !is.na(lab_lim)&ifelse(lab_plus,lab_lim==last(lim),lab_lim %in% lim)
  },by=sex]
  p[,(paste0("sh_",sc)):=sum(valid)/max(1,sum(!is.na(lab_lim))),by=.(fed,file)]
}
cols <- c("fed","pid","xid","key","sex","date","file","event","meet_type","div","lab_lim","lab_plus","bw","tot",paste0("sh_",wl))
fwrite(p[,..cols],"cache/perf.csv.gz")
mat <- sapply(raw[,..attempts],num)
raw[,`:=`(sn=num(best_snatch),cj=num(best_cj),made=rowSums(mat>0,na.rm=TRUE),att=rowSums(is.na(mat)|mat!=0))]
for(d in list(raw,p)) d[,`:=`(bw_r=round(bw,2),tot_r=round(fcoalesce(tot,0),1))]
keys <- c("fed","file","key","bw_r","tot_r")
lookup <- unique(raw[,c(keys,"sn","cj","made","att"),with=FALSE],by=keys)
lifts <- lookup[p,on=keys,.(pid=i.pid,date=i.date,sn,cj,made,att)]
stopifnot(nrow(lifts)==nrow(p))
fwrite(lifts,"cache/lifts.csv.gz")
