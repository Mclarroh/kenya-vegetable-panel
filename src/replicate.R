# From repository root: Rscript src/replicate.R (base R only)
options(digits=14)
d <- read.csv("data/interviews.csv", stringsAsFactors=FALSE)
stopifnot(nrow(d)==6480, !anyDuplicated(d[c("person_id","wave")]),
          !anyDuplicated(d[c("slot_id","wave")]))
base <- subset(d,wave==0)
stopifnot(nrow(base)==2160,all(base$person_id==base$slot_id))
metrics <- list(Household=c("veg_days","purchases","spend_kes"),
                Vendor=c("sales_kes","sources","loss_pct"),
                Intermediary=c("volume_kg","outlets","delay_hours"))
out <- list()
for (g in names(metrics)) {
  b <- base[base$cohort==g,]
  primary <- b[[metrics[[g]][1]]]
  cells <- interaction(b$area, primary<median(primary),drop=TRUE)
  for (t in 0:2) {
    x <- d[d$cohort==g & d$wave==t,]
    i <- match(b$person_id,x$person_id)
    ok <- !is.na(i)
    stopifnot(nrow(x)==nrow(b),sum(ok)==sum(x$replacement==0),
              setequal(b$person_id[!ok],x$replaces[x$replacement==1]))
    resp <- ave(as.numeric(ok),cells,FUN=mean)
    stopifnot(all(resp>0))
    wt <- b$design_w[ok]
    for (m in metrics[[g]]) {
      delta <- x[[m]][i[ok]]-b[[m]][ok]
      out[[length(out)+1]] <- data.frame(cohort=g,wave=t,metric=m,
         retained=sum(ok),all_mean=weighted.mean(x[[m]],x$design_w),
         change=weighted.mean(delta,wt),adjusted=weighted.mean(delta,wt/resp[ok]))
    }
  }
}
ans <- do.call(rbind,out)
ref <- read.csv("outputs/indicators.csv")
keys <- c("cohort","wave","metric")
cmp <- merge(ans,ref,by=keys)
stopifnot(nrow(cmp)==27)
for (v in c("retained","all_mean","change","adjusted")) {
  stopifnot(max(abs(cmp[[paste0(v,".x")]]-cmp[[paste0(v,".y")]]))<1e-7)
}
write.csv(ans,"outputs/r_replication.csv",row.names=FALSE)
cat("PASS: 27 indicator rows match Python across four fields.\n")
