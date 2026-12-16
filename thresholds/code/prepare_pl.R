# Build all IPF cohorts from the de-identified extract included in this repository.
source("core.R")
source("cohorts.R")
p <- read_data("raw/ipf_2006_2013.csv.gz")[Event=="SBD" & Sex %in% c("M","F") & !is.na(Date) & BodyweightKg %between% c(35,250)]
p[, `:=`(sex=Sex,date=as.IDate(Date),bw=as.numeric(BodyweightKg),tot=fcoalesce(as.numeric(TotalKg),0),
     fed=ifelse(Federation=="USAPL","USAPL","IPF11"),lab_plus=endsWith(as.character(WeightClassKg),"+"),
     lab_lim=as.numeric(gsub("+","",WeightClassKg,fixed=TRUE)),
     div=fcase(grepl("master",Division,ignore.case=TRUE)|Age>=40,"Masters",
       grepl("jun|teen|youth|sub",Division,ignore.case=TRUE)|Age<24,"Junior",default="Open"),
     meet_type=ifelse(Federation %in% c("IPF","EPF","NAPF","AsianPF","OceaniaPF","AfricanPF","FESUPO","NordicPF","CommonwealthPF"),"international","unclassified"),
     file=paste(Federation,Date,MeetName,sep="|"))]
p[, `:=`(pid=paste(fed,sex,lifter,sep="|"),xid=paste(sex,lifter,sep="|"))]
p <- unique(p,by=c("pid","date","bw","tot"))
for(sc in c("IPFold","IPFnew")){
  p[,valid:={
    lim <- scales[[sc]][[sex[1]]]
    !is.na(lab_lim) & ifelse(lab_plus,lab_lim==last(lim),lab_lim %in% lim)
  },by=sex]
  p[,(paste0("sh_",sc)):=sum(valid)/max(1,sum(!is.na(lab_lim))),by=file]
}
nat <- p[,.(count=.N),by=.(pid,Federation)][,.(natfed=Federation[which.max(count)]),by=pid]
reg <- read_data("pl/episodes_pl.csv")
reg[, `:=`(old="IPFold",new="IPFnew")]
dir.create("cache/pl/ep",recursive=TRUE,showWarnings=FALSE)
for(i in seq_len(nrow(reg))){
  e <- reg[i]; a <- build(p,e)
  a[nat,on="pid",natfed:=i.natfed]
  a[,bin:=cut(dL,c(0:6,8,100),right=FALSE,labels=c(paste0(0:5,"-",1:6),"6-8","8+"))]
  stopifnot(nrow(a)==e$cohort,a[edge=="interior",.N]==e$interior,
            a[edge=="interior",sum(returned)]==e$returners)
  fwrite(a,file.path("cache/pl/ep",paste0(e$id,".csv.gz")))
}
message("Rebuilt ",nrow(reg)," IPF and USAPL cohorts")
