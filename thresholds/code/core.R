suppressPackageStartupMessages(library(data.table))
suppressPackageStartupMessages(library(gmp))
invisible(Sys.setlocale("LC_COLLATE","C"))
setDTthreads(2)
root <- normalizePath("..")
read_data <- function(f) {
  path <- file.path("cache",f)
  if(!file.exists(path))path <- file.path(root,"data",f)
  if(!file.exists(path))stop("Missing input ",f,". See the data preparation steps in README.md.")
  fread(path,na.strings=c("","NA"),showProgress=FALSE)
}
dir.create("results",showWarnings=FALSE)
save_table <- function(tab,name) {
  stopifnot(nrow(tab)>0)
  fwrite(tab,file.path("results",paste0(name,".csv")))
  message(name,"  ",nrow(tab))
}
splits <- c(7,1,2,3,11)
# Initial state and increment after NumPy SeedSequence for the five registered seeds.
# No observed or fitted values enter the random generator.
pcg <- list(
 "7"=c("208745520555909116978795849195383758904","261136684632268670825940853076396136793"),
 "1"=c("207833532711051698738587646355624148094","194290289479364712180083596243593368443"),
 "2"=c("139756322654377766727085075210351969228","121863417007658695389390353187995180015"),
 "3"=c("323726261719206589602543583274561722519","222003063171874261427395693950637096479"),
 "11"=c("142231634183583599241308901332361415022","7937318808080196428804369945471644491"))
stream <- new.env()
pcg32 <- function(seed,n) {
  key <- as.character(seed)
  if (length(stream[[key]])>=n) return(stream[[key]])
  stopifnot(key %in% names(pcg))
  a <- as.bigz("47026247687942121848144207491837523525")
  b <- as.bigz(pcg[[key]][2]); two <- as.bigz(2); mod <- two^128
  s <- (a*as.bigz(pcg[[key]][1])+b)%%mod
  while(length(s)*2 < max(n,32768)) {
    s <- c(s,(s*a+b)%%mod)
    b <- ((a+1)*b)%%mod; a <- (a*a)%%mod
  }
  rot <- as.integer(s%/%(two^122))
  chunk <- function(i) as.integer((s%/%(two^(16*i)))%%65536)
  m <- sapply(0:3,function(i) bitwXor(chunk(i),chunk(i+4)))
  get16 <- function(i) m[cbind(seq_along(rot),1L+(i+rot%/%16L)%%4L)]
  r <- lapply(0:3,function(i) floor((get16(i)+65536*get16(i+1))/2^(rot%%16L))%%65536)
  stream[[key]] <- as.vector(rbind(r[[1]]+65536*r[[2]],r[[3]]+65536*r[[4]]))
  stream[[key]]
}
perms <- new.env()
perm <- function(n,seed=7) {
  key <- paste(n,seed)
  if (!is.null(perms[[key]])) return(perms[[key]])
  v <- pcg32(seed,3*n+128); p <- seq_len(n)-1L; k <- 0L
  masks <- 2^ceiling(log2(seq_len(n)))
  for(i in n:2L){
    repeat {
      k <- k+1L
      if(k>length(v)) v <- pcg32(seed,k*2)
      j <- v[k]%%masks[i]+1
      if(j<=i) break
    }
    tmp <- p[i];p[i] <- p[j];p[j] <- tmp
  }
  perms[[key]] <- p
  p
}
stopifnot(all(perm(10)==c(8,0,7,1,3,6,2,4,5,9)),all(perm(10,1)==c(8,4,7,0,1,2,5,9,6,3)))
covars <- c("female","lw0","lw0_f","lvl","lvl2","lvl_miss","lnb","masters","junior")
xb <- c(covars,"dL","dU")
assemble <- function(d) {
  d <- d[edge=="interior"]
  d[, `:=`(absd=abs(dmass),stay=1-down-up_class,near=as.integer(dL<3),far=as.integer(dL>=5))]
  for(f in sort(unique(d$fed))[-1L]) d[,(paste0("fed_",f)):=as.numeric(fed==f)]
  d
}
features <- function(d) c(xb,grep("^fed_",names(d),value=TRUE))
ids <- function(ref) {
  f <- if(ref=="R18") c("US","IWF","AUS") else c("US","IWF","AUS","UK","FFH")
  as.vector(rbind(paste0(f,"_",ref),paste0(f,if(ref=="R18") "_P2016_S18" else "_P2023_S25")))
}
pool <- function(ref,reader=function(id) read_data(paste0("ep/",id,".csv.gz"))) {
  ep <- ids(ref)
  assemble(rbindlist(lapply(seq_along(ep), function(i) reader(ep[i])[,D:=i%%2]),fill=TRUE))
}
logit <- function(X,y,Z,C=1e4) {
  if(min(y)==max(y))return(rep(y[1],nrow(Z)))
  mu <- colMeans(X); X <- sweep(X,2,mu); s <- sqrt(colMeans(X^2)); s[s<1e-13] <- 1
  X <- cbind(sweep(X,2,s,"/"),1); Z <- cbind(sweep(sweep(Z,2,mu),2,s,"/"),1)
  pen <- c(rep(1/C,ncol(X)-1),0); n <- length(y)
  loss <- function(b) {
    u <- drop(X%*%b)
    (sum(pmax(u,0)-u*y+log1p(exp(-abs(u))))+sum(pen*b^2)/2)/n
  }
  grad <- function(b) (drop(crossprod(X,plogis(drop(X%*%b))-y))+pen*b)/n
  fit <- optim(numeric(ncol(X)),loss,grad,method="L-BFGS-B",
               control=list(lmm=10,maxit=2000,factr=64,pgtol=1e-4))
  if(fit$convergence!=0) warning(fit$message)
  plogis(drop(Z%*%fit$par))
}
inv <- function(a,tol=1e-15) {
  x <- svd(a); j <- x$d>max(x$d)*tol
  x$v[,j,drop=FALSE]%*%(t(x$u[,j,drop=FALSE])/x$d[j])
}
# Fit all outcomes with the same missingness pattern together.
one_split <- function(X,Y,D,cl,seed) {
  fold <- perm(max(cl),seed)[cl]%%5
  binary <- apply(Y,2,function(v) all(v %in% 0:1))
  m <- Y*0; e <- numeric(length(D))
  for(k in 0:4) {
    tr <- fold!=k; co <- tr & D==0; te <- !tr
    z <- X[te,,drop=FALSE]; x <- X[co,,drop=FALSE]
    e[te] <- logit(X[tr,,drop=FALSE],D[tr],z)
    for(j in which(binary)) m[te,j] <- logit(x,Y[co,j],z)
    if(any(!binary)) m[te,!binary] <- cbind(1,z)%*%(inv(cbind(1,x),max(dim(x))*.Machine$double.eps)%*%Y[co,!binary,drop=FALSE])
  }
  e <- pmin(.99,pmax(.01,e)); w <- (1-D)*e/(1-e)
  r <- Y-m
  t1 <- colSums(D*r)/sum(D); t0 <- colSums(w*r)/sum(w)
  psi <- D*sweep(r,2,t1)/mean(D)-w*sweep(r,2,t0)/mean(w)
  est <- t1-t0; se <- sqrt(colSums(rowsum(psi,cl,reorder=FALSE)^2))/length(D)
  y1 <- colMeans(Y[D==1,,drop=FALSE])
  data.table(outcome=colnames(Y),est,se,n1=sum(D),n0=sum(1-D),y1,
             y0=colMeans(Y[D==0,,drop=FALSE]),cf=y1-est,ess0=sum(w)^2/sum(w^2))
}
att <- function(d,ys,cols=features(d),seeds=7,pct=setdiff(ys,c("dmass","absd"))) {
  missing <- vapply(ys,function(y) paste(which(is.na(d[[y]])),collapse=","),"")
  out <- rbindlist(lapply(split(ys,missing),function(yy){
    a <- d[!is.na(get(yy[1]))]
    X <- as.matrix(a[,..cols]); storage.mode(X) <- "double"
    X <- X[,apply(X,2,sd)>0,drop=FALSE]
    Y <- as.matrix(a[,..yy]); storage.mode(Y) <- "double"
    stopifnot(all(is.finite(X)),all(is.finite(Y)))
    cl <- match(a$xid,unique(a$xid))
    z <- lapply(seeds,function(s) one_split(X,Y,a$D,cl,s))
    v <- copy(z[[1]])
    if(length(z)>1) {
      es <- do.call(cbind,lapply(z,`[[`,"est")); ss <- do.call(cbind,lapply(z,`[[`,"se"))
      mid <- apply(es,1,median)
      v[, `:=`(est_split7=est,est=mid,cf=y1-mid,se=sqrt(apply(ss^2+(es-mid)^2,1,median)),
                split_range=apply(es,1,function(x) diff(range(x))))]
    }
    v
  }))
  mult <- intersect(names(out),c("est","se","y1","y0","cf","est_split7","split_range"))
  out[outcome %in% pct,(mult):=lapply(.SD,function(x)100*x),.SDcols=mult]
  out[match(ys,outcome)]
}
