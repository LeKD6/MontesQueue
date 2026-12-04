# Base R only. One frozen study version, one initial independent rating per cell.
folder <- commandArgs(trailingOnly = TRUE)[1]
read_input <- function(name) read.csv(file.path(folder, name), colClasses = "character",
                                      na.strings = NULL, check.names = FALSE)
ratings <- read_input("ratings.csv")
fields <- read_input("fields.csv")
scales <- read_input("scales.csv")
results <- list()
add <- function(section, field, raters, statistic, units, estimate, detail = "") {
  results[[length(results) + 1L]] <<- data.frame(
    Section = section, Field = field, Raters = raters, Statistic = statistic, N = units,
    Estimate = if (length(estimate) == 1 && is.finite(estimate)) sprintf("%.6f", estimate) else "Unavailable",
    Note = detail, check.names = FALSE)
}
ratio <- function(disagreement, expected) {
  if (!is.finite(expected) || expected <= 0) return(NA_real_)
  1 - disagreement / expected
}

# Absolute agreement, single rating, crossed raters (ICC(A,1), not correlation).
icc <- function(x) {
  n <- nrow(x); k <- ncol(x)
  if (n < 2 || k < 2) return(NA_real_)
  grand <- mean(x); rows <- rowMeans(x); cols <- colMeans(x)
  ms_unit <- k * var(rows); ms_rater <- n * var(cols)
  residual <- sweep(sweep(x, 1, rows), 2, cols) + grand
  ms_error <- sum(residual^2) / ((n - 1) * (k - 1))
  denom <- ms_unit + (k - 1) * ms_error + k * (ms_rater - ms_error) / n
  if (denom == 0) NA_real_ else (ms_unit - ms_error) / denom
}

field_matrix <- function(d, actors, units) {
  x <- matrix(NA_character_, length(units), length(actors), dimnames = list(units,actors))
  i <- d$missing == "" & d$actor %in% actors
  if (any(i)) x[cbind(match(d$unit[i], units), match(d$actor[i], actors))] <- d$value[i]
  x
}

# Coincidence weighting: units with m usable ratings contribute m, not m*(m-1).
alpha <- function(x, levels, type) {
  x <- x[rowSums(!is.na(x)) >= 2,,drop=FALSE]
  if (nrow(x) < 2) return(NA_real_)
  observed <- x[!is.na(x)]
  if (type == "numeric") {
    values <- as.numeric(observed)
    expected <- 2 * var(values)
    disagreement <- sum(apply(x,1,function(row) {
      v <- as.numeric(na.omit(row)); length(v) * 2 * var(v)
    })) / length(values)
    return(ratio(disagreement, expected))
  }
  counts <- tabulate(match(observed,levels), length(levels))
  # Ordinal distances depend on pooled frequencies of the ordered categories.
  centers <- cumsum(counts) - counts/2
  distance <- if (type == "ordinal") outer(centers, centers, "-")^2 else outer(levels,levels,"!=")*1
  n <- sum(counts)
  expected <- sum(outer(counts, counts) * distance) / (n * (n-1))
  disagreement <- sum(apply(x,1,function(row) {
    c <- tabulate(match(na.omit(row),levels),length(levels))
    sum(outer(c,c) * distance) / (sum(c)-1)
  })) / n
  ratio(disagreement,expected)
}

compare_pair <- function(x, type, levels, section, field, label) {
  x <- x[complete.cases(x),,drop=FALSE]; n <- nrow(x)
  note <- "Shared nonmissing units only."
  if (type == "numeric") {
    storage.mode(x) <- "double"
    add(section,field,label,"Mean absolute difference",n,if (n) mean(abs(x[,1]-x[,2])) else NA,note)
    add(section,field,label,"ICC(A,1)",n,icc(x),"Absolute agreement, single rating; needs variation and at least two units.")
  } else {
    i <- match(x[,1],levels); j <- match(x[,2],levels); k <- length(levels)
    add(section,field,label,"Exact agreement (proportion)",n,if (n) mean(i==j) else NA,note)
    weights <- if (type == "ordinal") abs(outer(seq_len(k),seq_len(k),"-"))/(k-1) else outer(levels,levels,"!=")*1
    expected <- if (n) sum(weights * outer(tabulate(i,k)/n,tabulate(j,k)/n)) else NA_real_
    add(section,field,label,if (type=="ordinal") "Cohen's kappa (linear weights)" else "Cohen's kappa",
        n,if(n>=2) ratio(mean(weights[cbind(i,j)]), expected) else NA,
        "Unavailable with fewer than two shared units or no expected disagreement.")
  }
}
humans <- unique(ratings$actor[ratings$kind=="human"])
runs <- unique(ratings$actor[ratings$kind=="model"])
for (field in unique(fields$field)) {
  f <- fields[fields$field==field,]; type <- f$type[1]; levels <- f$level
  d <- ratings[ratings$field==field,]; units <- unique(d$unit)
  h <- d[d$kind=="human",]
  x <- field_matrix(h, humans, units)
  for (a in humans) {
    assigned <- h$actor==a
    add("Coverage",field,a,"Share of assignments with a rating",sum(assigned),
        mean(h$missing[assigned]==""),paste(sum(h$missing[assigned]!=""),"explicit missing"))
  }
  n <- sum(rowSums(!is.na(x))>=2)
  add("Independent human ratings",field,"All humans",paste("Krippendorff's alpha",if(type=="numeric") "interval" else type),
      n,alpha(x,levels,type),"Units with two or more ratings; unavailable without overlap or variation.")
  if (length(humans)>=2) {
    for (pair in combn(humans,2,simplify=FALSE))
      compare_pair(x[,pair,drop=FALSE],type,levels,"Independent human ratings",field,paste(pair,collapse=" / "))
    if (type=="numeric" && length(humans)>2) {
      complete <- x[complete.cases(x),,drop=FALSE]; storage.mode(complete) <- "double"
      add("Independent human ratings",field,"All humans","ICC(A,1)",nrow(complete),icc(complete),
          "Only units scored by the entire roster; absolute agreement, single rating.")
    }
  }
  for (run in unique(d$actor[d$kind=="model"])) {
    m <- field_matrix(d[d$kind=="model",],run,units)
    add("Model coverage",field,run,"Share of study units with a model rating",length(units),
        sum(!is.na(m))/length(units),paste(sum(!is.na(m)),"nonmissing model ratings; omitted fields were not compared."))
    for (a in humans) compare_pair(cbind(x[,a],m[,1]),type,levels,"Human and model ratings",field,
                                   paste(a,"/ model run",run))
  }
}

# Items, not raters, form the scale. Never average across humans to fill gaps.
for (scale in unique(scales$scale)) for (a in humans) {
  items <- scales$field[scales$scale==scale]
  d <- ratings[ratings$kind=="human" & ratings$actor==a & ratings$field %in% items,]
  d$actor <- d$field
  x <- field_matrix(d,items,unique(d$unit))
  x <- x[complete.cases(x),,drop=FALSE]; storage.mode(x) <- "double"
  k <- ncol(x); result <- NA_real_
  if (nrow(x)>=2 && var(rowSums(x))>0)
    result <- k/(k-1)*(1-sum(apply(x,2,var))/var(rowSums(x)))
  add("Multi-item scales",scale,a,"Cronbach's alpha (raw)",nrow(x),result,
      "Internal consistency across declared items, complete units only. Not coder agreement.")
}
write.csv(do.call(rbind,results),file.path(folder,"metrics.csv"),row.names=FALSE,na="")
