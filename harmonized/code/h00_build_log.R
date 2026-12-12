# h00_build_log.R: the record of the cleaning of the OpenWeightlifting records (thresholds_nhb/code/01_build.py): records remaining after
# each cleaning step, by federation, and the counts of name keys, persons, performances and athletes. It repeats, step by step and in the
# order of the original build, the cleaning that thresholds_nhb/code/import_wl.R applies, and checks that it ends with the same records.
# Input: thresholds_nhb/code/cache/owl_harmonized.csv.gz and perf.csv.gz (import_wl.R). Outputs: harmonized/results/cleaning_flow.csv,
# build.json, h16_counts.json.
source("common.R")
FEDS <- c("US", "IWF", "AUS", "UK", "FFH", "CH", "IRE")
raw <- fread(file.path(FCODE, "cache", "owl_harmonized.csv.gz"), colClasses = "character", na.strings = NULL, encoding = "UTF-8")
normalize <- function(x) { s <- stringi::stri_replace_all_regex(stringi::stri_trans_nfkd(x), "\\p{M}", ""); trimws(gsub("[^a-z0-9]+", " ", stringi::stri_trans_casefold(s))) }
num <- function(x) suppressWarnings(as.numeric(x))
raw[, `:=`(date = as.IDate(date, format = "%Y-%m-%d"), key = normalize(lifter_name), bw = num(bodyweight), tot = num(total))]
raw[is.na(category), category := ""]; raw[is.na(gender), gender := ""]
lab <- with(raw, ifelse(fed == "AUS", gender, category)); low <- tolower(lab)
raw[, `:=`(sex = fcase(grepl("women|female|girl", low), "F", grepl("\\bmen|\\bmale|boy", low), "M", default = ""),
           lab_lim = num(stringi::stri_match_last_regex(lab, "(\\d+(?:\\.\\d+)?)\\D*$")[, 2]), div = "Open", lab = lab, low = low)]
raw[fed == "US", div := fcase(grepl("^Open (Men|Women)'s", lab), "Open", startsWith(lab, "Junior"), "Junior", grepl("Masters", lab), "Masters", default = "Excluded")]
raw[fed == "IWF" & grepl("junior", event, ignore.case = TRUE), div := "Junior"]
raw[fed == "UK", div := fcase(grepl("Youth|Development|Boy|Girl", lab), "Excluded", grepl("Masters", lab), "Masters", grepl("Junior", lab), "Junior", default = "Open")]
raw[fed == "FFH", div := fcase(startsWith(lab, "SEN"), "Open", startsWith(lab, "U20"), "Junior", grepl("^[MW][0-9]", lab), "Masters", default = "Excluded")]
raw[fed %in% c("CH", "IRE"), div := fcase(grepl("yth|u1[0-7]", low), "Excluded", grepl("\\b[mw][0-9]{2}\\b", low), "Masters",
                                         grepl("\\bjr\\b|u20", low), "Junior", default = "Open")]
raw[fed != "US" & grepl("youth|u17|u15|u13|u-17|u-15|school|kids|under 1[3-7]|children", event, ignore.case = TRUE), div := "Excluded"]
flow <- list(); step <- function(name, d) for (f in FEDS) flow[[length(flow) + 1]] <<- data.table(fed = f, step = name, n = sum(d$fed == f))
step("Records in the repository", raw)
attempts <- c(paste0("snatch_", 1:3), paste0("cj_", 1:3))
r <- unique(raw, by = c("fed", "file", "key", "category", "gender", "bw", attempts, "tot")); step("Exact duplicate rows removed", r)
r <- r[sex != "" & !is.na(date) & date < as.IDate("2026-11-29")]; step("Sex or date missing", r)
r <- r[div != "Excluded"]; step("Youth, age-group or unlabelled divisions (youth scales)", r)
r <- r[!is.na(bw) & bw >= 35 & bw <= 250]; step("Body mass missing, below 35 kg or above 250 kg", r)
senior <- lapply(c(M = "M", F = "F"), function(s) sort(unique(unlist(lapply(SCALES[c("S98pre", "S98", "S18", "S25", "S26")], `[[`, s)))))
r[, ok := mapply(function(l, s) !is.na(l) && l %in% senior[[s]], lab_lim, sex)]; r <- r[fed == "US" | ok]
step("Class label outside the senior scales (federations other than the US)", r)
r[, `:=`(pid = paste(fed, sex, key, sep = "|"), pri = match(div, c("Open", "Junior", "Masters")), fnum = fcoalesce(num(file), 0))]
setorder(r, pid, date, bw, pri, fnum)
dedup <- function(x) { keep <- logical(length(x)); prev <- -Inf; for (i in seq_along(x)) if (x[i] - prev > .5) { keep[i] <- TRUE; prev <- x[i] }; keep }
r[, keep := if (.N > 1) dedup(bw) else TRUE, by = .(pid, date)]; r <- r[keep == TRUE]; step("Same performance published twice (same date, body mass within 0.5 kg)", r)
hom1 <- r[, .(c = max(bw) / min(bw) > 1.10), by = .(pid, date)][c == TRUE, unique(pid)]
setorder(r, pid, date, fnum)
r[, disc := { z <- log(bw); lp <- shift(z); ln <- shift(z, type = "lead"); span <- as.numeric(shift(date, type = "lead") - shift(date))
  fcoalesce(abs(z - lp) > .15 & abs(ln - z) > .15 & sign(z - lp) == -sign(ln - z) & abs(ln - lp) < .10 & span <= 365, FALSE) }, by = pid]
r[, nd := sum(disc), by = pid]; hom2 <- unique(r[nd >= 2, pid])
r <- r[!(disc & nd == 1)]; step("Isolated record discordant with the athlete's trajectory", r)
r <- r[!pid %in% union(hom1, hom2)]; step("Name keys excluded as confirmed homonyms", r)
for (f in FEDS) flow[[length(flow) + 1]] <- data.table(fed = f, step = "Athletes (sex and name keys) in the cleaned data", n = uniqueN(r[fed == f, pid]))
flow <- rbindlist(flow); flow[, removed := c(0L, -diff(n)), by = fed]; flow[step %in% c("Records in the repository", "Athletes (sex and name keys) in the cleaned data"), removed := 0L]
perf <- fread(file.path(FCODE, "cache", "perf.csv.gz"), na.strings = c("", "NA"))
stopifnot(nrow(r) == nrow(perf), uniqueN(r$pid) == uniqueN(perf$pid))
save_table(flow[, .(fed, step, n, removed)], "cleaning_flow")
nk <- unique(perf[, .(sex, key, xid)], by = c("sex", "key")); cl <- nk[, .N, by = xid]
build <- list(raw_rows = nrow(raw), person_key = list(name_keys = nrow(nk), persons = uniqueN(nk$xid), largest_cluster = max(cl$N), clusters_with_3_or_more_keys = sum(cl$N >= 3)),
              performances = nrow(perf), athletes = uniqueN(perf$pid), homonym_keys = length(union(hom1, hom2)),
              by_fed = lapply(setNames(FEDS, FEDS), function(f) list(performances = sum(perf$fed == f), athletes = uniqueN(perf[fed == f, pid]),
                                                                    first = as.character(min(perf[fed == f, date])), last = as.character(max(perf[fed == f, date])))))
writeLines(jsonlite::toJSON(build, auto_unbox = TRUE, pretty = TRUE), file.path(RES, "build.json"))
pl <- read_data("pl/perf_pl.csv.gz"); groups <- pl[, uniqueN(fed), by = xid]
h16 <- list(weightlifting = list(source = "harmonized/results/build.json", performances = build$performances, athletes_federation_sex_name_key = build$athletes,
                                 name_keys = build$person_key$name_keys, persons_after_linkage = build$person_key$persons),
            powerlifting = list(source = "harmonized/cache/h_main/pl/perf_pl", performances = nrow(pl), athletes_federation_group_sex_name_key = uniqueN(pl$pid),
                                persons_sex_name_key = uniqueN(pl$xid), persons_in_both_federation_groups = sum(groups$V1 > 1)))
writeLines(jsonlite::toJSON(h16, auto_unbox = TRUE, pretty = TRUE), file.path(RES, "h16_counts.json"))
