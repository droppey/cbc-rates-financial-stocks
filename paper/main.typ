// Every result below is read from results.json; prose that depends on a result is guarded by an assert.
#let r = json("/results/results.json")
#let S = r.summary
#let C = S.cut
#let H = S.hike
#let X = r.robust.ex_crisis
#let PS = r.robust.per_stock
#let PW = r.power

// ---------- formatting ----------
#let fmt(x, d: 2) = {
  if x == none { return "—" }
  let y = calc.round(calc.abs(x), digits: d)
  let parts = str(y).split(".")
  let frac = if parts.len() > 1 { parts.at(1) } else { "" }
  while frac.len() < d { frac += "0" }
  let body = if d > 0 { parts.at(0) + "." + frac } else { parts.at(0) }
  if x < 0 and y > 0 { "−" + body } else { body }
}
#let pc(x, d: 2) = if x == none { "—" } else { fmt(100 * x, d: d) + "%" }
#let spc(x, d: 2) = if x == none { "—" } else if x > 0 and calc.round(100 * x, digits: d) > 0 { "+" + pc(x, d: d) } else { pc(x, d: d) }
#let pp(x, d: 2) = fmt(100 * x, d: d) + " percentage points"
#let rate(x) = {
  let s = fmt(x, d: 3)
  if s.ends-with("0") { s.slice(0, s.len() - 1) } else { s }
}
#let pe(p) = if p < 0.001 { "< 0.001" } else { "= " + fmt(p, d: 3) }
#let words = ("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten")
#let nw(n) = if n < words.len() { words.at(n) } else { str(n) }

// ---------- derived values ----------
#let sig(g) = g.d0_4.p < 0.05 and g.placebo_p < 0.05
#let ev = r.events
#let cuts = ev.filter(e => e.direction == "cut")
#let diff(e) = e.life.d0_4 - e.bank.d0_4
#let crisis(e) = e.day0.slice(0, 4) in ("2008", "2009")
#let n-crisis-cuts = cuts.filter(crisis).len()
#let worst = cuts.sorted(key: diff).first()
#let rest = cuts.filter(e => e.id != worst.id).map(diff)
#let rest-mean = rest.sum() / rest.len()
#let calm-rest = cuts.filter(e => not crisis(e) and e.id != worst.id).map(diff)
#let calm-rest-mean = calm-rest.sum() / calm-rest.len()
#let crisis-mean = cuts.filter(crisis).map(diff).sum() / n-crisis-cuts
#let mean(xs) = xs.sum() / xs.len()
#let ssd(xs) = {
  let m = mean(xs)
  xs.map(x => (x - m) * (x - m)).sum()
}
#let sd(xs) = calc.sqrt(ssd(xs) / (xs.len() - 1))
#let cut-diffs = cuts.map(diff)
#let crisis-diffs = cuts.filter(crisis).map(diff)
#let calm-diffs = cuts.filter(e => not crisis(e)).map(diff)
#let crisis-sd = sd(crisis-diffs)
#let calm-sd = sd(calm-diffs)
#let rest-sd = sd(rest)
#let worst-ssd-share = {
  let d = diff(worst) - mean(cut-diffs)
  d * d / ssd(cut-diffs)
}
#let crisis-bank-sd = sd(cuts.filter(crisis).map(e => e.bank.d0_4))
#let calm-bank-sd = sd(cuts.filter(e => not crisis(e)).map(e => e.bank.d0_4))
#let crisis-life-sd = sd(cuts.filter(crisis).map(e => e.life.d0_4))
#let calm-life-sd = sd(cuts.filter(e => not crisis(e)).map(e => e.life.d0_4))
#let timed = ev.filter(e => not e.assumed).len()
#let unscheduled = ev.filter(e => e.session != "定期")
#let names = (
  "2886": "Mega", "2892": "First", "2880": "Hua Nan", "2884": "E.SUN", "2890": "SinoPac", "2887": "Taishin",
  "5880": "Taiwan Cooperative", "2882": "Cathay", "2881": "Fubon", "2888": "Shin Kong",
)
#let life-ids = r.meta.life
#let bank-ids = r.meta.bank
#let mildest-life = calc.max(..life-ids.map(i => PS.cut.at(i).mean))
#let bank-like-life = bank-ids.filter(i => PS.cut.at(i).mean <= mildest-life)
#let yr(e) = e.day0.slice(0, 4)
#let years = ev.map(yr)
#let pw(d, e) = PW.at(d).at.at(e)
#let z = r.meta.rel_days.position(d => d == 0)
#let win04(p) = (1 + p.last()) / (1 + p.at(z - 1)) - 1
#let sk04 = win04(worst.stock_paths.at("2888"))
#let mk04 = win04(worst.market_path)

// the prose below says these things; stop the build if the results ever disagree
#assert(worst.id == "2002-06-28" and sk04 < mk04 and sk04 < -0.05)
#assert(r.meta.n_events == 42 and r.meta.n_hike == 27 and r.meta.n_cut == 15)
#assert(C.life.d0_4.mean < 0 and C.diff.d0_4.mean < 0 and C.bank.d0_4.mean < 0)
#assert(calc.abs(C.bank.d0_4.mean) < calc.abs(C.life.d0_4.mean) and C.bank.d0_4.p > 0.05 and C.bank.placebo_p > 0.05)
#assert(C.diff.d0_4.p > 0.05 and C.diff.placebo_p < 0.05 and not sig(C.diff))
#assert(C.life.d0_4.p > 0.05 and C.life.placebo_p < 0.05 and not sig(C.life))
#assert(("bank", "life", "diff").all(g => not sig(H.at(g)) and H.at(g).d0_4.p > 0.05 and H.at(g).placebo_p > 0.05))
#assert(("bank", "life", "diff").all(g => ("pre", "d0", "d0_2", "d0_4").all(w => C.at(g).at(w).p > 0.05 and H.at(g).at(w).p > 0.05)))
#assert(C.diff.d0.mean < 0 and C.diff.d0_2.mean < C.diff.d0.mean and C.diff.d0_4.mean < C.diff.d0_2.mean)
#assert(n-crisis-cuts * 2 >= cuts.len() - 1)
#assert(worst.id == r.meta.price_index_events.first() and rest-mean < 0 and rest-mean > C.diff.d0_4.mean)
#assert(X.cut.diff.d0_4.mean < 0 and X.cut.diff.d0_4.p > 0.05 and X.hike.diff.d0_4.p > 0.05)
#assert(not crisis(worst) and calm-rest-mean < 0 and calm-rest-mean > crisis-mean and crisis-mean > X.cut.diff.d0_4.mean)
#assert(calm-rest.len() == X.cut.diff.d0_4.n - 1)
#assert(life-ids.all(i => PS.cut.at(i).mean < 0) and bank-like-life.len() == 2)
#assert(PW.cut.mde > calc.abs(C.diff.d0_4.mean) and PW.hike.mde < PW.cut.mde and pw("cut", "0.03") > 0.8)
#assert(pw("cut", "0.01") < 0.5 and pw("cut", "0.02") < 0.5 and pw("hike", "0.02") > 0.8)
#assert(2 * PW.cut.mde > 3 * calc.abs(C.diff.d0_4.mean) and 2 * PW.cut.mde < 5 * calc.abs(C.diff.d0_4.mean))  // "about twice"
#assert(PW.hike.sd < PW.cut.sd)
#assert(timed + ev.filter(e => e.assumed).len() == ev.len())
#assert(years.first() == "2002" and years.last() == "2024")
#assert(("2008-09-26", "2008-10-09", "2008-10-30", "2008-11-10").all(d => cuts.map(e => e.day0).contains(d)))  // the overlapping pairs named in Limitations
#assert(crisis-bank-sd > calm-bank-sd and crisis-life-sd > calm-life-sd)
#assert(crisis-sd < calm-sd and worst-ssd-share > 0.5 and rest-sd < PW.cut.sd)

#metadata((cut_diff_sig: sig(C.diff), cut_diff_negative: C.diff.d0_4.mean < 0)) <headline>

// ---------- layout ----------
#set document(title: "Rate Decisions and Taiwan's Financial Holding Companies: Banks versus Life Insurers", author: "Droppey")
#set page(paper: "a4", margin: (x: 2.6cm, y: 2.7cm), numbering: "1")
#set text(font: "New Computer Modern", size: 11pt, lang: "en")
#set par(justify: true, first-line-indent: 1.4em, leading: 0.62em, spacing: 0.62em)
#set heading(numbering: (..nums) => nums.pos().map(str).join("."))
#show heading.where(level: 1): it => block(above: 1.5em, below: 0.8em, text(size: 11.5pt, it))
#show heading.where(level: 2): it => block(above: 1.2em, below: 0.7em, text(size: 11pt, style: "italic", weight: "regular", it))
#set footnote.entry(separator: line(length: 4cm, stroke: 0.5pt))
#show figure.caption: set text(size: 9.5pt)
#show figure.caption: set align(left)
#show figure.where(kind: table): set figure.caption(position: top)
#set figure(placement: auto, gap: 0.9em)
#set table(stroke: none, inset: (x: 5pt, y: 3.5pt))
#show table: set text(size: 9.5pt)
#let rule(w) = table.hline(stroke: w)
#let note(body) = block(width: 100%, above: 0.7em, {
  set align(left)
  set par(justify: true, first-line-indent: 0em)
  text(size: 8.5pt, body)
})
#let panel(n, body) = table.cell(colspan: n, align: left, inset: (top: 6pt, bottom: 3pt), emph(body))

#align(center)[
  #text(size: 15pt, weight: "bold")[Rate Decisions and Taiwan's Financial Holding Companies: \ Banks versus Life Insurers]
  #v(0.9em)
  Droppey#footnote[The accompanying code (#link("https://github.com/droppey/cbc-rates-financial-stocks")[github.com/droppey/cbc-rates-financial-stocks]) downloads the raw data, rebuilds every number, table and figure in this paper, and compiles it with one command. Data run to #r.data_through. A companion website in Chinese (#link("https://droppey.github.io/cbc-rates-financial-stocks/")[droppey.github.io/cbc-rates-financial-stocks]) shows the same results.]
  #v(0.3em)
  #text(size: 10pt)[December 2026]
]
#v(0.8em)
#pad(x: 2.2em)[
  #set text(size: 9.8pt)
  #set par(first-line-indent: 0em)
  *Abstract.* Taiwan's central bank changed its discount rate #r.meta.n_events times between #years.first() and #years.last(). I compare how the stocks of bank-centred and life-insurance-centred financial holding companies moved against the market around those decisions. In the five trading days after the #nw(r.meta.n_cut) cuts, the life-insurance group fell #pc(calc.abs(C.life.d0_4.mean)) behind the market and #pp(calc.abs(C.diff.d0_4.mean)) behind the bank group. The direction fits the view that lower rates hurt life insurers more, but the difference is not significant under the rule fixed in advance, which requires both a _t_-test and a placebo test to reject (_t_-test _p_ #pe(C.diff.d0_4.p)). Around the #r.meta.n_hike increases the two groups do not differ. With #nw(r.meta.n_cut) cuts the test has an 80 percent chance of detecting a difference only if it is at least #pp(PW.cut.mde, d: 1), so a difference of the size observed could easily have been missed.
  #v(0.4em)
  *JEL:* E52, G21, G22, G14. #h(1em) *Keywords:* monetary policy, event study, banks, life insurance, Taiwan.
]

= Introduction

Interest rates reach banks and life insurers through different channels. A bank earns a spread between loan and deposit rates and holds assets that reprice at different speeds from its funding; how its stock price responds to interest rate changes depends on that maturity mismatch and funding structure—with unexpected rate increases lowering bank equity values on average, though unequally across banks @flannery1984 @english2018. A life insurer carries long liabilities, many with guaranteed rates, and invests premiums in bonds; lower rates raise the value of those liabilities and lower the yield on new investments. Earlier studies of US life insurers found their stocks sensitive to interest rates, mostly falling when rates rose @brewer2007 @carson2008; since the 2008 crisis, with rates low and guarantees large, US insurer stocks have instead fallen when rates fall @berends2013. If the two businesses respond differently, a rate cut should leave a mark on the relative price of banks and life insurers.

Taiwan offers a clean comparison because most of its large listed financial companies are financial holding companies that are dominated either by a bank or by a life insurer. This paper takes the #r.meta.n_events changes in the discount rate of the Central Bank of the Republic of China (Taiwan) from #years.first() to #years.last(), #r.meta.n_hike increases and #r.meta.n_cut cuts, and asks how the two groups moved relative to the market in the days around each decision.

The design, the groups, the windows and both tests were committed to the project's version history before any return was computed (commit e03cd60). The plan in the same commit states the reading rule: a result counts as significant only if the _t_-test and the placebo test both give _p_ below 0.05.

After the cuts, the life-insurance group falls behind the market by #pc(calc.abs(C.life.d0_4.mean)) over days 0 to 4 and behind the bank group by #pp(calc.abs(C.diff.d0_4.mean)). The placebo test rejects (_p_ #pe(C.diff.placebo_p)); the _t_-test does not (_p_ #pe(C.diff.d0_4.p)). By the rule, the difference is not significant. Around increases nothing stands out. A power calculation, added after the main results and labelled as such, shows why the cut result is hard to read: fifteen events leave the test able to detect only differences of about #pp(PW.cut.mde, d: 1) or more with conventional reliability.

= Data

*Rate decisions.* The central bank's discount-rate table lists #r.meta.n_events changes from #years.first() to #years.last(). Each was matched to the bank's press release. Day 0 is the first trading day on which the market could react: the next trading day if the decision was announced after the close, the same day otherwise. The announcement time could be confirmed, or did not matter because the announcement came on a day the market was closed, for #nw(timed) decisions; the other #(ev.len() - timed) are assumed to have come after the close. Of all the decisions, #nw(unscheduled.len()) came from unscheduled meetings. Every decision carries the same weight, whatever its size.

*Groups.* The bank-type group holds #bank-ids.len() holding companies whose main business is banking: #bank-ids.map(i => names.at(i) + " (" + i + ")").join(", ", last: " and "). The life-insurance group holds the #life-ids.len() holding companies built around a large life insurer: #life-ids.map(i => names.at(i) + " (" + i + ")").join(", ", last: " and "). Holding companies whose business mix changed sharply during the period, or that are built around securities or bills firms, are left out. Shin Kong was delisted in 2025, after the last decision studied. First (2892) listed in 2003 and Taiwan Cooperative (5880) in December 2011, so the bank group holds fewer stocks for the decisions before each listing.

*Returns.* Daily prices and ex-dividend reference prices come from FinMind. Returns include dividends: on an ex-date the return is measured from the reference price. A day whose price change cannot be matched to a recorded dividend is treated as missing rather than guessed. The market return is the TAIEX total-return index, which starts in 2003; for the two #years.first() decisions the price index stands in. That choice does not affect the difference between the groups, since the market return cancels.

= Method

The abnormal return of a stock is its return minus the market return. For each decision and each group I average the abnormal returns of the stocks with data for the whole window from day −5 to day 4, with equal weights, and sum them over four windows: before (−5 to −1), day 0, days 0 to 2 and days 0 to 4. The difference between the groups, life minus bank, is computed decision by decision. Each decision is one observation. Stocks react to the same decision together, so treating stocks as separate observations would overstate significance @kolari2010; working with decision means avoids that. The market adjustment is the simplest of the standard event-study benchmarks and works well with daily data @brown1985.

The _t_-test asks whether the mean across decisions is zero; with #nw(r.meta.n_cut) cuts and a left-skewed spread distribution, its normal-theory reference distribution is an approximation. The placebo test asks how unusual the mean is against ordinary days. It draws as many random days as there are decisions in the direction tested, keeping every draw more than ten trading days from any decision, computes the same days 0 to 4 statistic on them, and repeats this 1,000 times. Its two-sided _p_-value counts the draws at least as far from zero as the actual mean, adds one for the actual mean itself, and divides by 1,001. Because it measures distance from zero rather than recentering on the ordinary-day pool mean, any baseline drift in non-event days stays in the null, and because it compares unstudentized means, it does not rescale for higher event-window dispersion. The placebo test is run for the days 0 to 4 window, the main one.

Two robustness checks were planned: dropping the decisions of 2008 and 2009, when cuts coincided with the global financial crisis, and looking at each stock separately to see whether one stock drives a group. A market-model benchmark was listed as optional and was not run.

The power calculation was not planned. For the days 0 to 4 difference, I take the observed standard deviation across decisions as given and compute the power of the two-sided 5 percent _t_-test alone (not the joint _t_-and-placebo rule) at differences of one, two and three percentage points, and the minimum detectable effect, the difference found 80 percent of the time. Because this post-hoc calculation plugs in the sample standard deviation, it inherits any outlier inflation in that estimate. I do not report power at the observed difference, which only restates the _p_-value.

= Results

@fig-paths shows the mean CAR of both groups from day −5. Around cuts the life-insurance group falls steadily from day 0 while the bank group dips and recovers; around increases the two lines stay close together. @tab-main gives the numbers.

#figure(
  image("fig1_paths.svg", width: 100%),
  caption: [Mean cumulative abnormal return of the bank-type and life-insurance-type groups from day −5, around rate cuts and rate increases. Day 0 is the first trading day on which the market could react to the announcement.],
) <fig-paths>

#let row(name, g) = (name, ..("pre", "d0", "d0_2", "d0_4").map(w => [#spc(g.at(w).mean) \ #text(size: 8pt)[(#fmt(g.at(w).p, d: 3))]]), fmt(g.placebo_p, d: 3))
#figure(
  block(width: 100%)[#table(
    columns: (auto, 1fr, 1fr, 1fr, 1fr, auto),
    align: (left, right, right, right, right, right),
    rule(0.8pt),
    table.header([], [Before \ −5 to −1], [Day 0], [Days \ 0 to 2], [Days \ 0 to 4], [Placebo _p_ \ days 0 to 4]),
    rule(0.5pt),
    panel(6)[Rate cuts (n = #r.meta.n_cut)],
    ..row("Bank type", C.bank), ..row("Life type", C.life), ..row("Life minus bank", C.diff),
    panel(6)[Rate increases (n = #r.meta.n_hike)],
    ..row("Bank type", H.bank), ..row("Life type", H.life), ..row("Life minus bank", H.diff),
    rule(0.8pt),
  )
  #note[Each observation is one decision: the equal-weighted mean CAR of the group's stocks, or the life-minus-bank difference. Placebo _p_-values come from 1,000 draws of random days away from all decisions. A result counts as significant only if both the days 0 to 4 _t_-test and the placebo test give _p_ below 0.05.]],
  caption: [Mean CAR by window, with _t_-test _p_-values in parentheses.],
) <tab-main>

The cut result builds over the week: the difference is #pp(C.diff.d0.mean) on day 0, #pp(C.diff.d0_2.mean) by day 2 and #pp(C.diff.d0_4.mean) by day 4. No _t_-test in the table has _p_ below 0.05. For the life group and for the difference, the placebo test does reject (_p_ #pe(C.diff.placebo_p)). The disagreement reflects two distinct gaps between the cuts' own dispersion and the ordinary-day placebo distribution. First, #nw(n-crisis-cuts) of the #nw(r.meta.n_cut) cuts fell in 2008–2009, when bank and life stocks individually swung far more than on ordinary days, widening each group's _t_-test denominator relative to a calmer placebo null. Second, for the primary life-minus-bank difference, the two groups moved together during the crisis, so the #nw(n-crisis-cuts) crisis cuts actually had lower spread dispersion (SD #pp(crisis-sd)) than the #nw(calm-diffs.len()) non-crisis cuts (SD #pp(calm-sd)). Instead, the spread's dispersion is dominated by a single outlier—the June 2002 cut during Shin Kong's aborted merger (#pp(diff(worst)), accounting for more than half, #pc(worst-ssd-share, d: 0), of the sum of squared deviations across all #nw(r.meta.n_cut) cuts). That observation pulls the unstudentized sample mean further from zero without inflating the ordinary-day placebo null, while widening the _t_-test denominator (SD #pp(PW.cut.sd), versus #pp(rest-sd) without it). I read the cut result as a direction, not as evidence.

@fig-events shows the decisions one by one. The largest single difference is the first cut, on #worst.day0, when the life group fell #pp(calc.abs(diff(worst))) more than the bank group. It also falls in the period when the market return is the price index, though that does not affect the difference. Without it the mean difference after cuts is #pp(rest-mean), still negative; this is a description, not a planned check.

#figure(
  image("fig2_events.svg", width: 100%),
  caption: [Life minus bank CAR over days 0 to 4 for each decision, by date.],
) <fig-events>

= Robustness and power

Dropping 2008 and 2009 leaves #X.cut.diff.d0_4.n cuts, with a mean difference of #pp(X.cut.diff.d0_4.mean) (_p_ #pe(X.cut.diff.d0_4.p)), and #X.hike.diff.d0_4.n increases, with #pp(X.hike.diff.d0_4.mean) (_p_ #pe(X.hike.diff.d0_4.p)). The remaining sample still contains the June 2002 cut. Without it as well, the other #nw(calm-rest.len()) cuts outside the crisis average #pp(calm-rest-mean), against #pp(crisis-mean) for the #nw(n-crisis-cuts) crisis cuts. So outside the crisis the negative direction rests largely on that single event; this split was not planned.

Stock by stock, all three life-type stocks lost against the market after cuts, from #pc(calc.min(..life-ids.map(i => PS.cut.at(i).mean))) to #pc(mildest-life) over days 0 to 4. But #bank-like-life.map(i => names.at(i)).join(" and ") in the bank group did as badly as the mildest life-type stock, so the split between the groups is not clean.

The power calculation shows what fifteen cuts can detect under the _t_-test alone. At the observed dispersion (SD #pp(PW.cut.sd)), a true difference of one percentage point would be found #pc(pw("cut", "0.01"), d: 0) of the time, two points #pc(pw("cut", "0.02"), d: 0) and three points #pc(pw("cut", "0.03"), d: 0). The minimum detectable effect is #pp(PW.cut.mde, d: 1), about twice the observed #pp(calc.abs(C.diff.d0_4.mean)). Two caveats apply: first, the observed cut SD is inflated by the June 2002 outlier (dropping it reduces the SD to #pp(rest-sd)), and because the MDE scales linearly with the assumed SD at fixed _n_, the #pp(PW.cut.mde, d: 1) benchmark reflects that outlier-widened dispersion; second, the calculation evaluates the _t_-test alone rather than the joint _t_-and-placebo rule (though for cuts the _t_-test is the binding hurdle). For the #r.meta.n_hike increases, which are calmer, the MDE is #pp(PW.hike.mde, d: 1): a two-point difference would have been found #pc(pw("hike", "0.02"), d: 0) of the time, so for increases the absence of a difference is more informative.

= Limitations

The decisions are few and clustered: nearly half the cuts fall in 2008–2009, and a handful of large moves can drive a mean. Two pairs of 2008 cuts came only eight and seven trading days apart (26 September and 9 October; 30 October and 10 November), so the "before" window of the second cut in each pair covers the days after the first. The study does not separate expected from surprising decisions. In the United States, market interest rates respond mainly to the unexpected part of a policy change @kuttner2001, and so do stock prices @bernanke2005; and identifying that part requires market expectations this study does not have; "no reaction" may mean "already priced". Other news on the same days, especially during the 2008–2009 crisis and the sell-off before the March 2020 cut, is not removed by subtracting the market. Market-adjusted returns also assume unit market beta for every stock and hence equal market exposure ($beta_"life" = beta_"bank"$) across the two groups; because a market model was not estimated, if $beta_"life" != beta_"bank"$ then large TAIEX moves during rate cuts do not cancel cleanly in the life-minus-bank difference. The business mix of the holding companies changed over two decades, so the two groups are approximate. Daily closes cannot show the moment of announcement, and #(ev.len() - timed) of the #r.meta.n_events announcement times are assumed. The most negative cut, in June 2002, coincided with news about one life-type company. Shin Kong (2888) agreed on 25 June 2002 to merge with Taishin, then disclosed a reserve charge of nearly NT\$20 billion at Shin Kong Life, and the merger was called off within days; over days 0 to 4 of that cut Shin Kong returned #pc(sk04), against #pc(mk04) for the market. Part of that event's gap is therefore company news rather than the rate cut. Finally, a difference in returns around a decision describes what happened; it is not by itself an estimate of the effect of policy @rigobon2004.

= Conclusion

Over #years.first()–#years.last(), life-insurance-centred holding companies fell behind bank-centred ones after Taiwan's rate cuts, by #pp(calc.abs(C.diff.d0_4.mean)) over five trading days. The direction matches the exposure of life insurers to falling rates, but the difference does not pass the rule set in advance, rests on #nw(r.meta.n_cut) cuts, nearly half of them in a crisis, and is about half the size the test could reliably detect. Around rate increases the groups move together, and there the test would have caught a difference of two points. A stronger test would need the surprise component of each decision, or intraday prices around the announcement.

// hayagriva prints "Policy?." and "98 : 80" (no issue number) in this style; drop the stray period and space
#show bibliography: it => { show "?.": "?"; show regex("\d : \d"): m => m.text.replace(" : ", ": "); it }
#bibliography("refs.bib", title: "References", style: "chicago-author-date")

#pagebreak()
#set heading(numbering: none)
= Appendix: every decision

#{
  set text(size: 8.5pt)
  table(
    columns: (auto, auto, auto, auto, 1fr, 1fr, 1fr),
    align: (left, left, right, right, right, right, right),
    inset: (x: 5pt, y: 2.2pt),
    rule(0.8pt),
    table.header([Announced], [Day 0], [Change (pp)], [New rate (%)], [Bank CAR], [Life CAR], [Life − bank]),
    rule(0.5pt),
    ..ev.map(e => (e.announce_date + if e.assumed { "*" } else { "" }, e.day0,
      (if e.change_pp > 0 { "+" } else { "−" }) + str(calc.abs(e.change_pp)), rate(e.new_rate),
      spc(e.bank.d0_4), spc(e.life.d0_4), spc(diff(e)))).flatten(),
    rule(0.8pt),
  )
}
#note[CARs over days 0 to 4. \* Announcement time not confirmed; assumed after the close. Changes and rates are as published by the central bank.]
