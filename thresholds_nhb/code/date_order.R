# Reproduce the indirect quicksort used for datetime64 by NumPy. Rows with
# the same competition date can have different totals for a single athlete.
date_order <- function(date) {
  x <- as.integer(date); n <- length(x); p <- seq_len(n)
  if(n<2L)return(p)
  stack <- list(c(1L,n))
  while(length(stack)){
    h <- length(stack); l <- stack[[h]][1L]; r <- stack[[h]][2L]; stack[[h]] <- NULL
    if(r-l>15L) {
      m <- (l+r)%/%2L
      if(x[p[m]]<x[p[l]]) p[c(m,l)] <- p[c(l,m)]
      if(x[p[r]]<x[p[m]]) p[c(m,r)] <- p[c(r,m)]
      if(x[p[m]]<x[p[l]]) p[c(m,l)] <- p[c(l,m)]
      pivot <- x[p[m]]; i <- l; j <- r-1L
      p[c(m,j)] <- p[c(j,m)]
      repeat {
        i <- i+1L; while(x[p[i]]<pivot)i <- i+1L
        j <- j-1L; while(x[p[j]]>pivot)j <- j-1L
        if(i>=j)break
        tmp <- p[i];p[i] <- p[j];p[j] <- tmp
      }
      p[c(i,r-1L)] <- p[c(r-1L,i)]
      stack[[h]] <- c(l,i-1L);stack[[h+1L]] <- c(i+1L,r)
    } else if(r>l) {
      for(i in (l+1L):r){
        j <- i; t <- p[i]
        while(j>l && x[t]<x[p[j-1L]]) {p[j] <- p[j-1L]; j <- j-1L}
        p[j] <- t
      }
    }
  }
  p
}
