source("core.R")
source("cohorts.R")
meta <- jsonlite::fromJSON("../logs/freeze.json")
prep <- function(ep){
  a <- read_data(paste0("ep/",ep,".csv.gz"))
  if(grepl("R26_features",ep)) {
    stopifnot(!any(c("w1","returned","dmass","down","n_post") %in% names(a)))
    a <- a[edge=="interior"]
  } else {
    if(sum(a$returned)<100)return(NULL)
    a <- a[edge=="interior" & returned==1]
  }
  a[, `:=`(new_lo=as.numeric(!L_lo %in% scales[[old[1]]][[sex[1]]]),
       new_up=as.numeric(!L_up %in% scales[[old[1]]][[sex[1]]])),by=sex]
  a[, `:=`(old_edge=as.numeric(is.na(old_lo)|is.na(old_up)),dLc=pmin(12,pmax(0,dL)),dUc=pmin(12,pmax(0,dU)),
    kgb=pmin(12,pmax(0,fcoalesce(kg_below_old,12))),s_lo=pmin(6,pmax(-6,fcoalesce(as.numeric(shift_lo),0))),
    s_up=pmin(6,pmax(-6,fcoalesce(as.numeric(shift_up),0))),intl=as.numeric(fed=="IWF"),
    gain_dn=rank_gain_down_f/100,loss_up=rank_loss_up_f/100,lvl01=lvl/100,ltot=log(tot0))]
  a
}
train <- rbindlist(lapply(episodes[role %in% c("reform","stable scale"),id],prep),fill=TRUE)
te <- rbindlist(lapply(episodes[grepl("_R26_features$",id),id],prep),fill=TRUE)
stopifnot(nrow(train)==meta$training_rows,nrow(te)==meta$athletes_2026)
design <- function(d) with(d,cbind(1,female,lw0,lw0^2,female*lw0))
a <- train[is.finite(ltot)]; X <- design(a)
b <- inv(X,max(dim(X))*.Machine$double.eps)%*%a$ltot
s <- sqrt(mean((a$ltot-X%*%b)^2))
comp <- rbindlist(c(lapply(c(ids("R18")[c(2,4,6)],ids("R25")[seq(2,10,2)]),prep),list(train[episode %in% episodes[role=="stable scale",id]])),fill=TRUE)
for(d in list(train,te,comp)){
  val <- (d$ltot-drop(design(d)%*%b))/s
  set(d,j="abs_level",value=pmin(3,pmax(-3,fcoalesce(val,0))))
}
# Cubic B-splines with equally spaced knots and tangent extrapolation.
basis <- function(x,range0){
  h <- diff(range0)/5; knots <- range0[1]+(-3:8)*h
  z <- pmin(range0[2],pmax(range0[1],x))
  B <- splines::splineDesign(knots,z,ord=4,outer.ok=TRUE)
  i <- which(z!=x)
  if(length(i)) B[i,] <- B[i,,drop=FALSE]+(x[i]-z[i])*splines::splineDesign(knots,z[i],ord=4,derivs=rep(1,length(i)),outer.ok=TRUE)
  B[,1:7]
}
features_sp <- function(a,side){
  cols <- c(if(side=="lo")c("dLc","dUc") else c("dUc","dLc"),"kgb","abs_level","lw0")
  S <- do.call(cbind,lapply(cols,function(k)basis(a[[k]],range(train[[k]]))))
  r <- a[[paste0("new_",side)]]
  lin <- as.matrix(a[,.(female,lw0,lvl01,abs_level,lvl_miss,lnb,masters,junior,intl,gain_dn,loss_up,rank_miss,old_edge,bunched_old)])
  stake <- if(side=="lo") a$gain_dn else a$loss_up
  inter <- cbind(r,r*a$bunched_old,r*a$abs_level,r*a$intl,r*stake,r*a[[paste0("s_",side)]],r*a$female,r*a$masters)
  cbind(S,S[,1:14]*r,lin,inter)
}

for(d in list(train,comp)) d[, `:=`(at_lo=as.numeric((L_lo-w1) %between% c(0,1)),at_up=as.numeric((L_up-w1) %between% c(0,1)))]
features_log <- function(d,side,model) {
  r <- d[[paste0("new_",side)]]
  dist <- if(side=="lo")d$dLc else d$dUc
  oth <- if(side=="lo")d$dUc else d$dLc
  stake <- if(side=="lo")d$gain_dn else d$loss_up
  if(model=="distance only"){
    g <- cut(dist,c(0:6,8,100),right=FALSE,labels=FALSE)
    B <- sapply(2:8,function(k)as.numeric(g==k))
    return(cbind(r,B,B*r))
  }
  block <- cbind(dist,dist^2/10,as.numeric(dist<1),oth)
  x <- cbind(r,r*block,(1-r)*block,r*d$bunched_old,r*d$abs_level,r*d$intl,r*d$kgb,r*dist*d$abs_level/10,
       r*stake,r*d[[paste0("s_",side)]],r*d$female,r*d$masters,
       as.matrix(d[,.(female,lw0,lvl01,abs_level,lvl_miss,lnb,masters,junior,intl,gain_dn,loss_up,rank_miss,old_edge,bunched_old,kgb)]))
  if(model=="behavioural logit + federation")for(f in c("US","IWF","AUS","UK","FFH"))x <- cbind(x,as.numeric(d$fed==f),r*(d$fed==f))
  x
}
ref <- read_data("pred_2026_frozen_noname.csv")
stopifnot(identical(te$xid,ref$xid),identical(te$fed,ref$fed),isTRUE(all.equal(te$w0,ref$w0)))
models <- c("spline logit","base rate","distance only","behavioural logit","behavioural logit + federation","no response")
rows <- list()
for(side in c("lo","up"))for(model in models){
  d <- if(model=="no response")comp else train
  design_matrix <- function(d) if(model=="spline logit")features_sp(d,side) else features_log(d,side,model)
  if(model!="base rate"){ X <- design_matrix(d); Z <- design_matrix(te) }
  targets <- if(side=="lo")c("down","loss2","at_lo") else c("gain2","up_class","at_up")
  for(tg in targets) {
    phat <- if(model=="base rate")rep(mean(train[episode %in% episodes[role=="reform",id],get(tg)]),nrow(te)) else
      logit(X,d[[tg]],Z,if(model=="spline logit").3 else 1)
    # Compare integer millionths: the freeze writes six decimal places.
    x <- round(1e6*pmin(.9999,pmax(.0001,phat)))
    y <- round(1e6*ref[[paste0("p_",tg,"|",model)]])
    rows[[length(rows)+1]] <- data.table(target=tg,model=model,n=length(x),different=sum(x!=y),
       max_abs=max(abs(x-y))/1e6,mean_R=mean(x)/1e6,mean_reference=mean(y)/1e6)
  }
  out <- rbindlist(rows)
  message(side," ",model," ",sum(out$different))
  fwrite(out,"refit_comparison.csv")
}
if(any(out$different>0)) stop("Refitted models differ from frozen predictions")
