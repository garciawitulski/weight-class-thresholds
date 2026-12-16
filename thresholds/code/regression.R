reg <- function(y,X,id,fe=NULL,Z=X,iv=FALSE,term=1L) {
  if(!is.null(fe)){
    g <- match(fe,unique(fe))
    dm <- function(a) a - (rowsum(a,g,reorder=FALSE)/tabulate(g))[g,,drop=FALSE]
    y <- drop(dm(matrix(y))); X <- dm(X)
  }
  A <- inv(crossprod(Z,X)); beta <- A%*%crossprod(Z,y)
  u <- y-drop(X%*%beta); score <- rowsum(Z*u,id,reorder=FALSE)
  G <- nrow(score); n <- length(y)
  correction <- if(iv) 1 else G/(G-1)*(n-1)/max(1,n-ncol(X))
  V <- correction*A%*%crossprod(score)%*%t(A)
  data.table(est=beta[term],se=sqrt(V[term,term]),n=n,athletes=G)
}
mat <- function(a,cols=features(a)) as.matrix(a[,..cols])
fedD <- function(a) sapply(sort(unique(a$fed)),function(f)a$D*(a$fed==f))
diffreg <- function(d,y){
  mid <- as.numeric(d$near+d$far==0)
  reg(y,cbind(d$D*d$near,d$D*mid,d$near,mid,fedD(d),mat(d,xb)),d$xid,paste(d$fed,d$sex,d$L_lo))
}
