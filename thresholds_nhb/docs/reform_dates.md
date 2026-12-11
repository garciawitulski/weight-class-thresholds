# Reform dates: announcement, adoption and implementation

Dates were taken from federation documents where one exists and checked against the category labels of the results database (first competition whose labels fit the new scale, last competition whose labels fit the old one). Sources were consulted on 11 December 2026. The analysis uses the switch date of the last column; within each federation, a competition counts as run under the scale that most of its labels fit, and ties are resolved by date.

## Weightlifting (OpenWeightlifting, commit 46bff62, 6 December 2026)

| Reform | Federation | Announced | Official implementation | Evidence in the labels | Switch date used |
|---|---|---|---|---|---|
| 2018 | IWF | 5 Jul 2018 (Executive Board) | 1 Nov 2018 | first new-scale event: World Championships, Nov 2018 | 1 Nov 2018 |
| 2018 | United States | 5 Jul 2018 | local meets could be sanctioned with the new classes from 9 Jul 2018 | first new-scale result 3 Aug 2018; all 1,649 labelled records of August 2018 use the new classes | 1 Aug 2018 |
| 2018 | Australia | 5 Jul 2018 | no dated statement found | old-scale labels 339 in July 2018 and 4 in September 2018 | 1 Sep 2018 |
| 2018 | United Kingdom | 5 Jul 2018 | 1 Oct 2018 (Britain and England), 12 Oct (Wales), 1 Nov (Scotland, Northern Ireland) | consistent | 1 Oct 2018 (prediction training only; fewer than 500 results a year before 2017, so no comparison cohort) |
| 2025 | IWF | 20 Dec 2024; men's 98 kg replaced by 94 kg on 8 May 2025 | 1 Jun 2025 | consistent | 1 Jun 2025 |
| 2025 | United States | 20 Dec 2024 | 1 Jun 2025 | consistent | 1 Jun 2025 |
| 2025 | Australia | 23 Dec 2024 | 1 Jan 2025 | consistent | 1 Jan 2025 |
| 2025 | United Kingdom | 20 Dec 2024 | 14 Apr 2025 | last old-scale competition 4 May, first new 10 May 2025 | 14 Apr 2025 |
| 2025 | France | 20 Dec 2024 | start of the 2025-26 season | last old-scale competition 24 Aug, first new 10 Sep 2025 | 1 Sep 2025 |
| 2026 | IWF | 3 Nov 2025 | 1 Aug 2026 | last old-scale event 23 Jul; first new-scale event 27 Oct 2026 (World Championships) | 1 Aug 2026 |
| 2026 | United States | 3 Nov 2025 (USAW release 21 Nov 2025) | 1 Aug 2026 | first new-scale competition 15 Aug, last old-scale 22 Aug 2026 (August: 644 old labels, 96 new) | 1 Aug 2026 |
| 2026 | Australia | 3 Nov 2025 | 1 Aug 2026; results from 1 Jan 2026 reclassified by recorded body mass | first new-scale competition 8 Aug, last old 2 Aug 2026 | 1 Aug 2026 |
| 2026 | United Kingdom | 3 Nov 2025 | 1 Aug 2026; historical results reassigned by exact body mass | first new 15 Aug, last old 5 Sep 2026 | 1 Aug 2026 |
| 2026 | Ireland | 3 Nov 2025 | 1 Aug 2026 | first new 21 Aug, last old 11 Jul 2026 | 1 Aug 2026 |
| 2026 | Switzerland | 3 Nov 2025 | 1 Aug 2026 | first new 5 Sep; old-scale events until 14 Nov 2026 | 1 Aug 2026 |

After cleaning, France has no results after 8 August 2026 (its last raw record is dated 26 August 2026) and does not enter the 2026 validation. Results reach the repository with a delay: in the United States the number of records falls in the last two weeks of the 2026 follow-up window. Norway is excluded throughout because its body-mass field holds the class and not the weigh-in.

The follow-up of every episode keeps only competitions run under the new scale, so the mixed weeks after a switch (for example August 2026 in the United States) do not enter as post-reform outcomes unless the competition itself used the new classes.

## Scales (upper limits, kg)

| Scale | In force | Men | Women |
|---|---|---|---|
| 1998 | to the 2018 switch | 56, 62, 69, 77, 85, 94, 105 | 48, 53, 58, 63, 69, 75 (90 from 2017) |
| 2018 | to the 2025 switch | 55, 61, 67, 73, 81, 89, 96, 102, 109 | 45, 49, 55, 59, 64, 71, 76, 81, 87 |
| 2025 | to 31 Jul 2026 | 60, 65, 71, 79, 88, 94, 110 | 48, 53, 58, 63, 69, 77, 86 |
| 2026 | from 1 Aug 2026 | 60, 65, 70, 75, 85, 95, 110 | 49, 53, 57, 61, 69, 77, 86 |

Limits kept in 2026: men 60, 65, 110; women 53, 69, 77, 86. Limits moved: men 71 to 70, 79 to 75, 88 to 85, 94 to 95; women 48 to 49, 58 to 57, 63 to 61. No limit was kept in 2018 or in 2025. The 2025 scale restored five women's limits of the 1998 scale (48, 53, 58, 63, 69) and the men's 94, which is why years before 2018 are not used as placebo years for the 2025 limits.

## Powerlifting (OpenPowerlifting, bulk file of 5 December 2026)

The International Powerlifting Federation replaced its classes on 1 January 2011 (men 52, 56, 60, 67.5, 75, 82.5, 90, 100, 110, 125 to 59, 66, 74, 83, 93, 105, 120; women 44, 48, 52, 56, 60, 67.5, 75, 82.5, 90 to 47, 52, 57, 63, 72, 84; the women's 52 kg limit is common to both). In the class labels, every affiliated federation with data moves from the old to the new classes between the fourth quarter of 2010 (96% old labels) and the first quarter of 2011 (97% new), except USA Powerlifting, whose competitions kept the old classes through 2011 and 2012 (91% to 100% old labels by quarter in 2011). USA Powerlifting is therefore used as a not-yet-switched comparison for 2011.


## Other rules and records that bear on the comparisons

**Men's 98 kg class of early 2025.** The set of limits announced on 20 December 2024 had a men's limit at 98 kg. The IWF replaced it by 94 kg on 8 May 2025 ("Update on IWF bodyweight categories", source list below). Australia used the 98 kg class from 18 January to 4 May 2025 (126 records), the United Kingdom from 10 May to 13 July 2025 (130 records) and Ireland in 30 records between February and May 2025; the 94 kg class first appears on 8 May 2025 in the United States, 10 May in Australia, 1 July at IWF events and 19 July in the United Kingdom. The cleaning rule on class labels dropped the 98 kg records. Supplementary Table 'The men's 98 kg limit of early 2025' gives the sensitivity of the 2025 estimates.

**Tie-break rule.** Until the end of 2016 the lighter athlete won a tie on total; from 1 January 2017 the athlete who reached the total first wins (IWF news item of 12 March 2025, which restates the history of the rule; source list below). The comparison cohort of the 2018 reform (2016) and the years without a reform before 2017 were observed under the old rule, which gave a small extra reward to weighing less within a class; the cohorts of the 2025 reform and its years without a reform were all observed under the new rule.

**Labels exclusive to the 2026 set before the switch.** No record of Australia, the United Kingdom, Ireland, Switzerland or the IWF dated before 1 August 2026 carries a class label that exists only in the 2026 set; the United States has 13 such records, which the classification of competitions by the majority of their labels assigns to the outgoing set.

## Sources

* International Weightlifting Federation. Bodyweight categories for the 2028 Olympics in Los Angeles are defined (3 November 2025). https://iwf.sport/2025/11/03/bodyweight-categories-for-the-2028-olympics-in-los-angeles-are-defined/
* International Weightlifting Federation. New bodyweight categories from June 1, 2025 (20 December 2024). https://iwf.sport/2024/12/20/new-bodyweight-categories-from-june-1-2025/
* International Weightlifting Federation. IWF120Y #30, 2016: do it first, no matter your body weight (12 March 2025; history of the tie-break rule). https://iwf.sport/2025/03/12/iwf120y-30-2016-do-it-first-no-matter-your-body-weight/
* International Weightlifting Federation. Update on IWF bodyweight categories (8 May 2025). https://iwf.sport/2025/05/08/update-on-iwf-bodyweight-categories/
* International Weightlifting Federation. IWF establishes World Standards for the new bodyweight categories (5 August 2026). https://iwf.sport/2026/08/05/iwf-establishes-world-standards-for-the-new-bodyweight-categories/
* British Weight Lifting. New weightlifting bodyweight categories to launch on 1 August 2026. https://britishweightlifting.org/article/new-weightlifting-bodyweight-categories-to-launch-on-1-august-2026
* British Weight Lifting. 2025 British Age Group Championships: qualification system (new bodyweight categories in effect from 14 April 2025). https://britishweightlifting.org/resources/2025-british-age-group-championships-qualification-300525154943.pdf
* USA Weightlifting. USAW releases 2025 A/B standards (7 February 2025; categories announced by the IWF on 20 December 2024, in effect on 1 June 2025). https://usaweightlifting.org/news/2025/february/07/usaw-releases-2025-a-b-standards-issues-clarification-on-senior-pan-american-and-world-championships-qualifying
* USA Weightlifting. Amendments to IWF technical rules (body-weight categories as of 1 June 2025). https://assets.contentstack.io/v3/assets/blteb7d012fc7ebef7f/bltf08dd74bafc57fe2/67eb6812ffec043ca9aacaf6/USA_Weightlifting_Amendments_to_IWF_Technical_Rules.pdf
* USA Weightlifting. American Open Series 3: new bodyweight categories, frequently asked questions (2018). https://archive.teamusa.com/usa-weightlifting/events/2018/september/13/american-open-series-3.html
* Australian Weightlifting Federation. Confirmed bodyweight categories to be adopted from 1st January 2025 (23 December 2024, reproduced by the Queensland Weightlifting Association). https://www.qwa.org/confirmed-bodyweight-categories-to-be-adopted-from-1st-january-2025/
* Australian Weightlifting Federation. AWF high performance plan 2018-2022 (August 2018). https://www.awf.com.au/Portals/0/news/2018/AWF%20HIGH%20PERFORMANCE%20PLAN%20Board%20Approved.pdf

Dates without a federation document (Australia 2018, France 2025, Switzerland and Ireland) rest on the label chronology alone and are stated as such in the manuscript.
