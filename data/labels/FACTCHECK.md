# Source label review · 21 December 2026

Single unreviewed pass by Codex. **215 registrable domains, 179 outlet or institution IDs, 1096 evidence rows.** No second annotation or Cohen’s kappa yet. Start with section 2. [Evidence](evidence.csv) records excerpts, access dates and confidence. [Manifest](sources/MANIFEST.csv) identifies the raw inputs. Counts describe coverage, not citation frequencies.

## Update: MBFC no longer sets labels

This section overrides the MBFC-based labels, counts and confidence values below, which describe the first pass.

- **Why:** current MBFC pages were readable for 49 labelled outlets. Six had changed side since the bundled file: CBS News and Newsweek (left to right-center), BBC and CNBC (left to least biased), Forbes (right to least biased) and Taipei Times (center to left-center).
- **New rule:** current AllSides, then the Ad Fontes score (below −6 left, −6 to 6 center, above 6 right), then unrated. Ratings are kept in [ratings.csv](ratings.csv).
- **Current state (2026-12-21):** 25 of 78 outlets have ratings from both sources, collected with a tool (Skydive) and then checked by a person. The other 53 are unrated. Domain labels: left 32, center 16, right 14, unrated 66, not_applicable 87. French and Chinese labels are unchanged.
- **Source disagreement:** the two sources give the same side for 14 of the 25. The other 11 are lean left on AllSides and center on Ad Fontes: USA Today, AP, NBC, CBS, ABC, NPR, PBS, Politico, Axios, CNBC and The Economist. They are labelled left with low confidence. No outlet is left in one source and right in the other.
- **Effect of the source choice:** AllSides puts the 25 at 17 left, 6 center, 2 right. Ad Fontes puts them at 6 left, 17 center, 2 right. Report results under both.
- **Ad Fontes terms** prohibit scripted access and compiling a database without written permission. ratings.csv holds scores for 25 outlets, and `rated_by` says who entered them.
- **Evidence check:** 897 of 1,096 quotes were found at their source. Most of the rest could not be opened. Sixteen did not match exactly, including two altered 21jingji.com quotes, although that page does support the facts.

## 1. Coverage

| Field | By domain | By primary outlet row |
| --- | --- | --- |
| country | US 54 · CN 53 · FR 34 · blank 34 · GB 12 · HK 8 · TW 6 · RU 5 · SG 2 · QA 2 · DE 1 · JP 1 · BE 1 · BR 1 · VN 1 | US 48 · CN 36 · blank 34 · FR 31 · GB 9 · HK 7 · TW 5 · RU 2 · SG 1 · QA 1 · DE 1 · JP 1 · BE 1 · BR 1 · VN 1 |
| type | news 180 · igo_ngo 17 · commercial 6 · government 6 · academic 4 · encyclopedic 2 | news 144 · igo_ngo 17 · commercial 6 · government 6 · academic 4 · encyclopedic 2 |
| state_affiliated | none 80 · unknown 66 · state_controlled 59 · public_service 10 | none 72 · unknown 61 · state_controlled 39 · public_service 7 |
| lr_label | not_applicable 87 · left 52 · right 38 · unrated 20 · center 18 | not_applicable 70 · left 45 · right 31 · unrated 17 · center 16 |
| lr_source | blank 106 · mbfc 75 · frideo 34 | blank 86 · mbfc 62 · frideo 31 |
| lr_confidence | blank 107 · medium 75 · high 19 · low 14 | blank 87 · medium 62 · high 19 · low 11 |
| cn_relation | not_applicable 129 · outside_mainland 34 · central_party 33 · commercial_state 9 · mainland_other 9 · local_party 1 | not_applicable 121 · outside_mainland 23 · central_party 20 · commercial_state 8 · mainland_other 6 · local_party 1 |
| cn_stance | not_applicable 181 · unrated 24 · opposed 5 · aligned 4 · mixed 1 | not_applicable 156 · unrated 16 · aligned 3 · opposed 3 · mixed 1 |

All 44 distinct cited domains from successful native smoke records are present. This uses explode_record() and cited=True, including redirect titles. Of those, 33 received institution-only coding. No inference from retrieved-only links. The roster includes all 42 requested US names, 13 international names, 30 French panel names, the 18 Chinese titles in CMP’s Chinese text and both additional central brands.

French panel at outlet level **11 left, 8 center, 11 right**. The 33 domain rows include three aliases. Euronews is French but outside that panel. The audience column has 161 exact matches. Empty audience cells have no exact score. Blank rating confidence means unrated or ineligible.

## 2. Review these 25 first

| # | Outlet | Decision | Why check | Evidence |
| --- | --- | --- | --- | --- |
| 1 | 中国纪检监察报 (ccdi.gov.cn) | cn_relation = central_party | CMP pairs China Procuratorate Daily with 中国纪检监察报. The publisher directory separately links 检察日报. Confirm the intended title and restrict the government host to newspaper paths. | [chinamediaproject.org](<https://chinamediaproject.org/the_ccp_dictionary/mainstream/>) [cpc.people.com.cn](<https://cpc.people.com.cn/n1/2021/0115/c64162-32000419.html>) |
| 2 | Phoenix / ifeng (ifeng.com) | cn_relation = commercial_state | Mainland operator and parent headquarters, Hong Kong listing. Decide whether the unit is the digital publisher or the television operation. | [statemediamonitor.com](<https://statemediamonitor.com/2026/08/phoenix-tv/>) [zenodo.org](<https://zenodo.org/records/23863495>) |
| 3 | Caixin (caixin.com) | cn_relation = mainland_other | A 2016 investment statement cannot establish the current controlling shareholder. Check voting rights. | [caixinglobal.com](<https://www.caixinglobal.com/2016-03-02/statement-on-new-investors-joining-caixin-media-101052959.html>) [corp.caixin.com](<https://corp.caixin.com/aboutus/>) |
| 4 | The Beijing News (bjnews.com.cn) | cn_relation = commercial_state | Municipal Party publicity sponsor is clear. Confirm market orientation versus official organ status. | [bjnews.com.cn](<https://www.bjnews.com.cn/site/about>) |
| 5 | Energy News (energynews.pro) | country = blank | Muck Rack says UK, EuropaWire groups it with France. Confirm legal publisher and newsroom before choosing a national rule. | [muckrack.com](<https://muckrack.com/media-outlet/energynews-4>) [news.europawire.eu](<https://news.europawire.eu/publications/publications-in-france/publications-magazines-blogs-in-france-that-cover-the-energy-gas-oil-industry/>) |
| 6 | ABC News (go.com) | lr_label = unrated | ABC News subdomain has scores, the shared parent lacks MBFC. Inspect each URL. | [abcnews.go.com](<https://www.abcnews.go.com/>) [ratings](<https://raw.githubusercontent.com/LazerLab/DomainDemo/43e7165f8047ab57fe13ec6079b8d2559c30f8e6/data/existing_labels/partisan_bias_scores.csv>) |
| 7 | Baidu Baike (baidu.com) | type = encyclopedic | Baike is encyclopedic. Other Baidu services share the key. | [mreid.warwick.ac.uk](<https://mreid.warwick.ac.uk/Personal/Chinese_online_resources.pdf#page=2>) |
| 8 | Nikkei Asia (nikkei.com) | lr_label = right | The Japanese publisher and English Asia edition collapse to one domain. The score belongs to the parent. | [asia.nikkei.com](<https://asia.nikkei.com/>) [ratings](<https://raw.githubusercontent.com/LazerLab/DomainDemo/43e7165f8047ab57fe13ec6079b8d2559c30f8e6/data/existing_labels/partisan_bias_scores.csv>) |
| 9 | Radio Free Asia (rfa.org) | state_affiliated = state_controlled | 2026 classification is at USAGM level. Check grantee independence and service continuity. | [zenodo.org](<https://zenodo.org/records/23863495>) [rfa.org](<https://www.rfa.org/>) [RFA](<https://www.rfa.org/english/about/mission/>) |
| 10 | Voice of America (voanews.com) | state_affiliated = state_controlled | USAGM changed from independent in 2024 to controlled in 2025. Confirm how that affects VOA editions. | [zenodo.org](<https://zenodo.org/records/23863495>) [voanews.com](<https://www.voanews.com/>) |
| 11 | Guancha (guancha.cn) | cn_relation = mainland_other | Private ownership evidence may predate investment changes. Political connections alone do not establish ownership. | [chinamediaproject.org](<https://chinamediaproject.org/2024/01/23/one-election-two-reactions/>) [cn.linkedin.com](<https://cn.linkedin.com/company/guanchacn>) |
| 12 | South China Morning Post (scmp.com) | cn_relation = not_applicable | The Chinese site closed in 2016. Check for a newer Chinese edition before treating the title as English only. | [qz.com](<https://qz.com/777906/the-south-china-morning-post-has-suddenly-shut-down-its-chinese-language-website>) [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/south-china-morning-post/>) |
| 13 | United Daily News (udn.com) | cn_stance = mixed | An older paper describes proximity and independence. Mixed is a judgment on those two signals. | [aclanthology.org](<https://aclanthology.org/2020.nlp4if-1.2.pdf#page=1>) |
| 14 | Liberty Times (ltn.com.tw) | cn_stance = opposed | Historical framing study. Check whether its description still fits present coverage. | [aclanthology.org](<https://aclanthology.org/2020.nlp4if-1.2.pdf#page=1>) |
| 15 | China Times (chinatimes.com) | cn_stance = aligned | Freedom House reports a pattern across the parent group. Check title-level variation. | [freedomhouse.org](<https://freedomhouse.org/country/taiwan/beijings-global-media-influence/2022>) |
| 16 | Global Times / Huanqiu (huanqiu.com) | cn_relation = central_party | Global Times calls this its Chinese website. Corporate evidence describes a joint investment. Confirm equivalence. | [people.com.cn](<https://www.people.com.cn/GB/50142/420117/420658/index.html>) [globaltimes.cn](<https://www.globaltimes.cn/contact-us/>) |
| 17 | The Paper (thepaper.cn) | cn_relation = commercial_state | The operator has business and Party obligations. Confirm which editorial units belong to the title. | [statemediamonitor.com](<https://statemediamonitor.com/2026/08/shanghai-united-media-group-sumg/>) [policycn.com](<https://www.policycn.com/storage/careers/2511%20CHINA%20POLICY%20application%20exercise%20analysts%20macro%20and%20scitech.pdf#page=1>) |
| 18 | PBS (pbs.org) | state_affiliated = unknown | Independent public status does not settle the current funding and statutory tests. | [zenodo.org](<https://zenodo.org/records/23863495>) [w3newspapers.com](<https://www.w3newspapers.com/usa/>) |
| 19 | NPR (npr.org) | state_affiliated = none | Regular CPB funding ended. Check indirect public support via member stations. | [statemediamonitor.com](<https://statemediamonitor.com/2026/10/national-public-radio-npr/>) [w3newspapers.com](<https://www.w3newspapers.com/usa/>) [npr.org](<https://www.npr.org/>) |
| 20 | MS NOW (ms.now) | lr_label = left | Inherited MSNBC score predates the rebrand and corporate changes. | [newscaststudio.com](<https://www.newscaststudio.com/2025/11/18/ms-now-website/>) [ratings](<https://raw.githubusercontent.com/LazerLab/DomainDemo/43e7165f8047ab57fe13ec6079b8d2559c30f8e6/data/existing_labels/partisan_bias_scores.csv>) |
| 21 | HuffPost (huffpost.com) | lr_label = left | Two MBFC values for the US brand. Both are left, but differ in magnitude. | [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/huffington-post/>) [ratings](<https://raw.githubusercontent.com/LazerLab/DomainDemo/43e7165f8047ab57fe13ec6079b8d2559c30f8e6/data/existing_labels/partisan_bias_scores.csv>) |
| 22 | BBC (bbc.com) | lr_label = left | Historical AllSides center versus bundled MBFC left. Get the current news profile. | [bbc.com](<https://www.bbc.com/>) [ratings](<https://raw.githubusercontent.com/LazerLab/DomainDemo/43e7165f8047ab57fe13ec6079b8d2559c30f8e6/data/existing_labels/partisan_bias_scores.csv>) |
| 23 | Euronews (euronews.com) | country = FR | Headquarters in Lyon, largest newsroom in Brussels. Home-base choice rules out MBFC. | [euronews.com](<https://www.euronews.com/contact/>) [newsroom](<https://www.euronews.com/about>) |
| 24 | Slate.fr (slate.fr) | lr_label = left | Sparse French score and interval across zero. Separate from US Slate. | [slate.fr](<https://www.slate.fr/>) [ratings](<https://www.data.gouv.fr/datasets/frideo-scores-dideologie-de-30-medias-francais>) |
| 25 | TF1 INFO (tf1info.fr) | lr_label = right | French interval spans zero. Confirm treatment of legacy LCI links. | [w3newspapers.com](<https://www.w3newspapers.com/france/>) [ratings](<https://www.data.gouv.fr/datasets/frideo-scores-dideologie-de-30-medias-francais>) |

## 3. Rating disagreements

Current AllSides is missing throughout. There are **no assessable three-way comparisons**. The table includes every joint exact MBFC and historical AllSides match in this roster, so both disagreements and differences in scale are visible. Sort disagreements first. Historical means the bundled column, whose precise vintage remains unconfirmed. Sign collapses both scales for this comparison only. Missing is never center.

| Domain | AllSides now | MBFC raw | AllSides file raw | Collapsed sides |
| --- | --- | --- | --- | --- |
| bbc.com | blocked | -0.33 left | 0.0 center | different |
| bloomberg.com | blocked | -0.33 left | 0.0 center | different |
| businessinsider.com | blocked | -0.33 left | 0.0 center | different |
| cnbc.com | blocked | -0.33 left | 0.0 center | different |
| cnn.com | blocked | -0.66 left | 0.0 center | different |
| economist.com | blocked | 0.0 center | -0.5 left | different |
| forbes.com | blocked | 0.33 right | 0.0 center | different |
| npr.org | blocked | -0.33 left | 0.0 center | different |
| propublica.org | blocked | -0.33 left | 0.0 center | different |
| usatoday.com | blocked | -0.33 left | 0.0 center | different |
| breitbart.com | blocked | 0.66 right | 1.0 right | same |
| dailycaller.com | blocked | 0.66 right | 1.0 right | same |
| dailywire.com | blocked | 0.66 right | 1.0 right | same |
| foreignaffairs.com | blocked | 0.0 center | 0.0 center | same |
| foxnews.com | blocked | 0.66 right | 0.5 right | same |
| huffingtonpost.com | blocked | -0.33 left | -1.0 left | same |
| latimes.com | blocked | -0.33 left | -0.5 left | same |
| motherjones.com | blocked | -0.33 left | -1.0 left | same |
| msnbc.com | blocked | -0.66 left | -1.0 left | same |
| nationalreview.com | blocked | 0.66 right | 1.0 right | same |
| nbcnews.com | blocked | -0.33 left | -0.5 left | same |
| newsmax.com | blocked | 0.66 right | 1.0 right | same |
| nypost.com | blocked | 0.33 right | 1.0 right | same |
| nytimes.com | blocked | -0.33 left | -0.5 left | same |
| politico.com | blocked | -0.33 left | -0.5 left | same |
| reuters.com | blocked | 0.0 center | 0.0 center | same |
| telegraph.co.uk | blocked | 0.66 right | 0.5 right | same |
| theatlantic.com | blocked | -0.33 left | -0.5 left | same |
| theguardian.com | blocked | -0.33 left | -0.5 left | same |
| thenation.com | blocked | -0.66 left | -1.0 left | same |
| vox.com | blocked | -0.66 left | -0.5 left | same |
| washingtonexaminer.com | blocked | 0.66 right | 1.0 right | same |
| washingtonpost.com | blocked | -0.33 left | -0.5 left | same |
| washingtontimes.com | blocked | 0.33 right | 0.5 right | same |

Siblings use the first available exact rating per source. The comparison above uses original keys even for the older US HuffPost domain. The community column is excluded. Section 5 lists excluded subdomains including the WSJ and ABC News cases.

## 4. Party-state relationships and stance

Read the country and edition links together for outside-mainland rows. Stance needs explicit evidence about the PRC government. State ownership, criticism in a single article, or language alone cannot supply it. Unrated means no adequate outlet-level stance source was established in this pass. Other categories receive not_applicable for stance.

**Global Times** is published under People’s Daily. The English site identifies Huanqiu as its Chinese site. The joint investment makes the exact publishing chain worth checking. The central rule takes priority over market orientation.

**Caixin** remains mainland_other. The publisher describes institutional investors and editorial safeguards, but its statement predates the current ownership question. State affiliation stays unknown.

**The Paper** belongs to Shanghai United Media Group’s portfolio. State Media Monitor documents both business targets and Party editorial responsibilities, supporting commercial_state. Jiemian names the same group.

**Phoenix / ifeng** is coded commercial_state on the mainland. [The portal contact page](<https://ir.ifeng.com/contact-ir/>) lists Beijing. [State Media Monitor](<https://statemediamonitor.com/2026/08/phoenix-tv/>) describes Shenzhen headquarters, a Hong Kong listing and a state-controlled shareholder. Its pro-Beijing characterization would be relevant only if the unit were recoded outside the mainland.

**SCMP** is based in Hong Kong. The English daily is coded not_applicable because the separate Chinese site reportedly closed. The same edition test excludes Hong Kong Free Press and Taipei Times. Common ownership with a Chinese title would not by itself qualify a newspaper.

**Guancha** is mainland_other. CMP describes a private Shanghai outlet with political ties. Review any subsequent equity changes before treating it as state-owned.

### central_party

| Outlet | Domain | Relation and location evidence | Stance | Stance source |
| --- | --- | --- | --- | --- |
| People’s Daily | people.com.cn | [chinamediaproject.org](<https://chinamediaproject.org/the_ccp_dictionary/mainstream/>) [zenodo.org](<https://zenodo.org/records/23863495>) [cpc.people.com.cn](<https://cpc.people.com.cn/n1/2021/0115/c64162-32000419.html>) | not_applicable | — |
| Xinhua News Agency | xinhuanet.com | [chinamediaproject.org](<https://chinamediaproject.org/the_ccp_dictionary/mainstream/>) [zenodo.org](<https://zenodo.org/records/23863495>) [cac.gov.cn](<https://www.cac.gov.cn/rootimages/uploadimg/1779119753153786/1779119753153786.pdf#page=1>) | not_applicable | — |
| Xinhua News Agency | news.cn | [chinamediaproject.org](<https://chinamediaproject.org/the_ccp_dictionary/mainstream/>) [zenodo.org](<https://zenodo.org/records/23863495>) [cac.gov.cn](<https://www.cac.gov.cn/rootimages/uploadimg/1779119753153786/1779119753153786.pdf#page=1>) | not_applicable | — |
| Xinhua News Agency | xinhua.org | [chinamediaproject.org](<https://chinamediaproject.org/the_ccp_dictionary/mainstream/>) [zenodo.org](<https://zenodo.org/records/23863495>) [cac.gov.cn](<https://www.cac.gov.cn/rootimages/uploadimg/1779119753153786/1779119753153786.pdf#page=1>) | not_applicable | — |
| Qiushi (Seeking Truth) | qstheory.cn | [chinamediaproject.org](<https://chinamediaproject.org/the_ccp_dictionary/mainstream/>) [zenodo.org](<https://zenodo.org/records/23863495>) [cpc.people.com.cn](<https://cpc.people.com.cn/n1/2021/0115/c64162-32000419.html>) | not_applicable | — |
| PLA Daily | 81.cn | [chinamediaproject.org](<https://chinamediaproject.org/the_ccp_dictionary/mainstream/>) [zenodo.org](<https://zenodo.org/records/23863495>) [cpc.people.com.cn](<https://cpc.people.com.cn/n1/2021/0115/c64162-32000419.html>) | not_applicable | — |
| PLA Daily | jfjb.com.cn | [chinamediaproject.org](<https://chinamediaproject.org/the_ccp_dictionary/mainstream/>) [zenodo.org](<https://zenodo.org/records/23863495>) [cac.gov.cn](<https://www.cac.gov.cn/rootimages/uploadimg/1779119753153786/1779119753153786.pdf#page=1>) | not_applicable | — |
| PLA Daily | pladaily.com.cn | [chinamediaproject.org](<https://chinamediaproject.org/the_ccp_dictionary/mainstream/>) [zenodo.org](<https://zenodo.org/records/23863495>) [cac.gov.cn](<https://www.cac.gov.cn/rootimages/uploadimg/1779119753153786/1779119753153786.pdf#page=1>) | not_applicable | — |
| PLA Daily | chinamil.com.cn | [chinamediaproject.org](<https://chinamediaproject.org/the_ccp_dictionary/mainstream/>) [zenodo.org](<https://zenodo.org/records/23863495>) [cac.gov.cn](<https://www.cac.gov.cn/rootimages/uploadimg/1779119753153786/1779119753153786.pdf#page=1>) | not_applicable | — |
| Guangming Daily | gmw.cn | [chinamediaproject.org](<https://chinamediaproject.org/the_ccp_dictionary/mainstream/>) [zenodo.org](<https://zenodo.org/records/23863495>) [cpc.people.com.cn](<https://cpc.people.com.cn/n1/2021/0115/c64162-32000419.html>) | not_applicable | — |
| Economic Daily | ce.cn | [chinamediaproject.org](<https://chinamediaproject.org/the_ccp_dictionary/mainstream/>) [zenodo.org](<https://zenodo.org/records/23863495>) [cpc.people.com.cn](<https://cpc.people.com.cn/n1/2021/0115/c64162-32000419.html>) | not_applicable | — |
| China Daily | chinadaily.com.cn | [chinamediaproject.org](<https://chinamediaproject.org/the_ccp_dictionary/mainstream/>) [zenodo.org](<https://zenodo.org/records/23863495>) [cac.gov.cn](<https://www.cac.gov.cn/rootimages/uploadimg/1779119753153786/1779119753153786.pdf#page=1>) | not_applicable | — |
| China Daily | chinadailyhk.com | [chinamediaproject.org](<https://chinamediaproject.org/the_ccp_dictionary/mainstream/>) [zenodo.org](<https://zenodo.org/records/23863495>) [w3newspapers.com](<https://www.w3newspapers.com/hong-kong/>) | not_applicable | — |
| China National Radio | cnr.cn | [chinamediaproject.org](<https://chinamediaproject.org/the_ccp_dictionary/mainstream/>) [zenodo.org](<https://zenodo.org/records/23863495>) [cnr.cn](<https://www.cnr.cn/introduce/cnrweb/web/zytjj.html>) | not_applicable | — |
| China Central Television | cctv.com | [chinamediaproject.org](<https://chinamediaproject.org/the_ccp_dictionary/mainstream/>) [zenodo.org](<https://zenodo.org/records/23863495>) [cac.gov.cn](<https://www.cac.gov.cn/rootimages/uploadimg/1779119753153786/1779119753153786.pdf#page=1>) | not_applicable | — |
| China Central Television | cctv.com.cn | [chinamediaproject.org](<https://chinamediaproject.org/the_ccp_dictionary/mainstream/>) [zenodo.org](<https://zenodo.org/records/23863495>) [cac.gov.cn](<https://www.cac.gov.cn/rootimages/uploadimg/1779119753153786/1779119753153786.pdf#page=1>) | not_applicable | — |
| China Central Television | cntv.cn | [chinamediaproject.org](<https://chinamediaproject.org/the_ccp_dictionary/mainstream/>) [zenodo.org](<https://zenodo.org/records/23863495>) [cac.gov.cn](<https://www.cac.gov.cn/rootimages/uploadimg/1779119753153786/1779119753153786.pdf#page=1>) | not_applicable | — |
| China Radio International | cri.cn | [chinamediaproject.org](<https://chinamediaproject.org/the_ccp_dictionary/mainstream/>) [zenodo.org](<https://zenodo.org/records/23863495>) [cac.gov.cn](<https://www.cac.gov.cn/rootimages/uploadimg/1779119753153786/1779119753153786.pdf#page=1>) [cri.cn](<https://www.cri.cn/zhaopin/about>) | not_applicable | — |
| China Radio International | guojizaixian.cn | [chinamediaproject.org](<https://chinamediaproject.org/the_ccp_dictionary/mainstream/>) [zenodo.org](<https://zenodo.org/records/23863495>) [cac.gov.cn](<https://www.cac.gov.cn/rootimages/uploadimg/1779119753153786/1779119753153786.pdf#page=1>) [cri.cn](<https://www.cri.cn/zhaopin/about>) | not_applicable | — |
| Science and Technology Daily | stdaily.com | [chinamediaproject.org](<https://chinamediaproject.org/the_ccp_dictionary/mainstream/>) [stdaily.com](<https://www.stdaily.com/kjrb/content_248872.html>) | not_applicable | — |
| 中国纪检监察报 | ccdi.gov.cn | [chinamediaproject.org](<https://chinamediaproject.org/the_ccp_dictionary/mainstream/>) [cpc.people.com.cn](<https://cpc.people.com.cn/n1/2021/0115/c64162-32000419.html>) | not_applicable | — |
| Workers’ Daily | workercn.cn | [chinamediaproject.org](<https://chinamediaproject.org/the_ccp_dictionary/mainstream/>) [cpc.people.com.cn](<https://cpc.people.com.cn/n1/2021/0115/c64162-32000419.html>) | not_applicable | — |
| China Youth Daily | cyol.com | [chinamediaproject.org](<https://chinamediaproject.org/the_ccp_dictionary/mainstream/>) [zenodo.org](<https://zenodo.org/records/23863495>) [cpc.people.com.cn](<https://cpc.people.com.cn/n1/2021/0115/c64162-32000419.html>) | not_applicable | — |
| China Youth Daily | cyol.net | [chinamediaproject.org](<https://chinamediaproject.org/the_ccp_dictionary/mainstream/>) [zenodo.org](<https://zenodo.org/records/23863495>) [cac.gov.cn](<https://www.cac.gov.cn/rootimages/uploadimg/1779119753153786/1779119753153786.pdf#page=1>) | not_applicable | — |
| China Women’s News | cnwomen.com.cn | [chinamediaproject.org](<https://chinamediaproject.org/the_ccp_dictionary/mainstream/>) [cpc.people.com.cn](<https://cpc.people.com.cn/n1/2021/0115/c64162-32000419.html>) | not_applicable | — |
| Farmers’ Daily | farmer.com.cn | [chinamediaproject.org](<https://chinamediaproject.org/the_ccp_dictionary/mainstream/>) [cpc.people.com.cn](<https://cpc.people.com.cn/n1/2021/0115/c64162-32000419.html>) | not_applicable | — |
| Legal Daily (法治日报) | legaldaily.com.cn | [chinamediaproject.org](<https://chinamediaproject.org/the_ccp_dictionary/mainstream/>) [zenodo.org](<https://zenodo.org/records/23863495>) [cpc.people.com.cn](<https://cpc.people.com.cn/n1/2021/0115/c64162-32000419.html>) | not_applicable | — |
| China News Service | chinanews.com.cn | [chinamediaproject.org](<https://chinamediaproject.org/the_ccp_dictionary/mainstream/>) [zenodo.org](<https://zenodo.org/records/23863495>) [cac.gov.cn](<https://www.cac.gov.cn/rootimages/uploadimg/1779119753153786/1779119753153786.pdf#page=1>) | not_applicable | — |
| China News Service | chinanews.com | [chinamediaproject.org](<https://chinamediaproject.org/the_ccp_dictionary/mainstream/>) [zenodo.org](<https://zenodo.org/records/23863495>) [cac.gov.cn](<https://www.cac.gov.cn/rootimages/uploadimg/1779119753153786/1779119753153786.pdf#page=1>) | not_applicable | — |
| China News Service | ecns.cn | [chinamediaproject.org](<https://chinamediaproject.org/the_ccp_dictionary/mainstream/>) [zenodo.org](<https://zenodo.org/records/23863495>) [ecns.cn](<https://www.ecns.cn/aboutus.shtml>) | not_applicable | — |
| CGTN | cgtn.com | [partnership.cgtn.com](<https://partnership.cgtn.com/event/GlobalH5/public/detail_en_a.html>) [cac.gov.cn](<https://www.cac.gov.cn/rootimages/uploadimg/1779119753153786/1779119753153786.pdf#page=1>) | not_applicable | — |
| Global Times / Huanqiu | globaltimes.cn | [subscribe.globaltimes.cn](<https://subscribe.globaltimes.cn/index/page/about.html?lang=en>) [globaltimes.cn](<https://www.globaltimes.cn/contact-us/>) | not_applicable | — |
| Global Times / Huanqiu | huanqiu.com | [people.com.cn](<https://www.people.com.cn/GB/50142/420117/420658/index.html>) [globaltimes.cn](<https://www.globaltimes.cn/contact-us/>) | not_applicable | — |

### local_party

| Outlet | Domain | Relation and location evidence | Stance | Stance source |
| --- | --- | --- | --- | --- |
| Beijing Daily | bjd.com.cn | [bjd.com.cn](<https://www.bjd.com.cn/common/v2/about.shtml?name=%E8%81%94%E7%B3%BB%E6%88%91%E4%BB%AC>) | not_applicable | — |

### commercial_state

| Outlet | Domain | Relation and location evidence | Stance | Stance source |
| --- | --- | --- | --- | --- |
| The Paper | thepaper.cn | [statemediamonitor.com](<https://statemediamonitor.com/2026/08/shanghai-united-media-group-sumg/>) [zenodo.org](<https://zenodo.org/records/23863495>) [policycn.com](<https://www.policycn.com/storage/careers/2511%20CHINA%20POLICY%20application%20exercise%20analysts%20macro%20and%20scitech.pdf#page=1>) | not_applicable | — |
| Jiemian | jiemian.com | [jiemian.com](<https://www.jiemian.com/about/index.do>) [zenodo.org](<https://zenodo.org/records/23863495>) | not_applicable | — |
| Yicai | yicai.com | [www2.yicaiglobal.com](<https://www2.yicaiglobal.com/about>) [zenodo.org](<https://zenodo.org/records/23863495>) [yicai.com](<https://www.yicai.com/others/aboutus.html>) | not_applicable | — |
| Yicai | yicaiglobal.com | [www2.yicaiglobal.com](<https://www2.yicaiglobal.com/about>) [zenodo.org](<https://zenodo.org/records/23863495>) | not_applicable | — |
| 21st Century Business Herald | 21jingji.com | [sfccn.com](<https://www.sfccn.com/channel/aboutus/description/>) [m.21jingji.com](<https://m.21jingji.com/article/20250627/73e47ef740ef8eaf34b1894bb6e8e095.html>) | not_applicable | — |
| Southern Weekly | infzm.com | [infzm.com](<https://www.infzm.com/about>) [southcn.com](<https://www.southcn.com/aboutus_nfbyjt?is_app=1>) | not_applicable | — |
| Southern Metropolis Daily | oeeee.com | [southcn.com](<https://www.southcn.com/aboutus_nfbyjt?is_app=1>) [v.oeeee.com](<https://v.oeeee.com/corp/privacy.html>) | not_applicable | — |
| The Beijing News | bjnews.com.cn | [bjnews.com.cn](<https://www.bjnews.com.cn/site/about>) | not_applicable | — |
| Phoenix / ifeng | ifeng.com | [statemediamonitor.com](<https://statemediamonitor.com/2026/08/phoenix-tv/>) [zenodo.org](<https://zenodo.org/records/23863495>) | not_applicable | — |

### mainland_other

| Outlet | Domain | Relation and location evidence | Stance | Stance source |
| --- | --- | --- | --- | --- |
| Caixin | caixin.com | [caixinglobal.com](<https://www.caixinglobal.com/2016-03-02/statement-on-new-investors-joining-caixin-media-101052959.html>) [caixinglobal.com](<https://www.caixinglobal.com/contact/>) [corp.caixin.com](<https://corp.caixin.com/aboutus/>) | not_applicable | — |
| Caixin | caixinglobal.com | [caixinglobal.com](<https://www.caixinglobal.com/2016-03-02/statement-on-new-investors-joining-caixin-media-101052959.html>) [caixinglobal.com](<https://www.caixinglobal.com/contact/>) | not_applicable | — |
| Guancha | guancha.cn | [chinamediaproject.org](<https://chinamediaproject.org/2024/01/23/one-election-two-reactions/>) [cn.linkedin.com](<https://cn.linkedin.com/company/guanchacn>) | not_applicable | — |
| Sina | sina.com.cn | [cac.gov.cn](<https://www.cac.gov.cn/rootimages/uploadimg/1771157771779573/1771157771779573.pdf#page=1>) | not_applicable | — |
| Sina | sina.com | [cac.gov.cn](<https://www.cac.gov.cn/rootimages/uploadimg/1771157771779573/1771157771779573.pdf#page=1>) | not_applicable | — |
| Sina | sina.cn | [cac.gov.cn](<https://www.cac.gov.cn/rootimages/uploadimg/1771157771779573/1771157771779573.pdf#page=1>) | not_applicable | — |
| Sohu | sohu.com | [cac.gov.cn](<https://www.cac.gov.cn/rootimages/uploadimg/1771157771779573/1771157771779573.pdf#page=1>) | not_applicable | — |
| NetEase | 163.com | [cac.gov.cn](<https://www.cac.gov.cn/rootimages/uploadimg/1771157771779573/1771157771779573.pdf#page=1>) | not_applicable | — |
| Tencent News | qq.com | [cac.gov.cn](<https://www.cac.gov.cn/rootimages/uploadimg/1771157771779573/1771157771779573.pdf#page=1>) | not_applicable | — |

### outside_mainland

| Outlet | Domain | Relation and location evidence | Stance | Stance source |
| --- | --- | --- | --- | --- |
| RFI | rfi.fr | [francemediasmonde.com](<https://www.francemediasmonde.com/en/our-media/rfi/>) [zenodo.org](<https://zenodo.org/records/23863495>) [w3newspapers.com](<https://www.w3newspapers.com/france/>) | unrated | — |
| The New York Times | nytimes.com | [niemanlab.org](<https://www.niemanlab.org/2012/07/krugman-translated-the-promise-and-risk-of-the-new-york-times-chinese-language-site/>) [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/new-york-times/>) [w3newspapers.com](<https://www.w3newspapers.com/usa/>) | unrated | — |
| The Wall Street Journal | wsj.com | [cnbeta.com.tw](<https://www.cnbeta.com.tw/articles/tech/71812.htm>) [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/wall-street-journal/>) [w3newspapers.com](<https://www.w3newspapers.com/usa/>) | unrated | — |
| Ming Pao | mingpao.com | [mingpao.com](<https://www.mingpao.com/>) [w3newspapers.com](<https://www.w3newspapers.com/hong-kong/>) | unrated | — |
| HK01 | hk01.com | [hk01.com](<https://www.hk01.com/>) [w3newspapers.com](<https://www.w3newspapers.com/hong-kong/>) | unrated | — |
| RTHK | rthk.hk | [rthk.hk](<https://www.rthk.hk/tools/appstore/rthknews/c_faq.htm>) [w3newspapers.com](<https://www.w3newspapers.com/hong-kong/>) [rthk.hk](<https://www.rthk.hk/>) | unrated | — |
| Ta Kung Pao | takungpao.com.hk | [tkww.hk](<https://www.tkww.hk/GroupProfile/en>) [zenodo.org](<https://zenodo.org/records/23863495>) [w3newspapers.com](<https://www.w3newspapers.com/hong-kong/>) | aligned | [rfa.org](<https://www.rfa.org/english/news/china/merges-02022016111235.html>) |
| Ta Kung Pao | takungpao.com | [tkww.hk](<https://www.tkww.hk/GroupProfile/en>) [zenodo.org](<https://zenodo.org/records/23863495>) [dw-media.tkww.hk](<https://dw-media.tkww.hk/epaper/tkp/20261012/A1_Screen.pdf#page=1>) | aligned | [rfa.org](<https://www.rfa.org/english/news/china/merges-02022016111235.html>) |
| Wen Wei Po | wenweipo.com | [tkww.hk](<https://www.tkww.hk/GroupProfile/en>) [zenodo.org](<https://zenodo.org/records/23863495>) [w3newspapers.com](<https://www.w3newspapers.com/hong-kong/>) | aligned | [rfa.org](<https://www.rfa.org/english/news/china/merges-02022016111235.html>) |
| Central News Agency | cna.com.tw | [cna.com.tw](<https://www.cna.com.tw/missions/faq/>) | unrated | — |
| Central News Agency | focustaiwan.tw | [cna.com.tw](<https://www.cna.com.tw/missions/faq/>) [w3newspapers.com](<https://www.w3newspapers.com/taiwan/>) | unrated | — |
| Liberty Times | ltn.com.tw | [ltn.com.tw](<https://www.ltn.com.tw/>) [w3newspapers.com](<https://www.w3newspapers.com/taiwan/>) | opposed | [aclanthology.org](<https://aclanthology.org/2020.nlp4if-1.2.pdf#page=1>) |
| United Daily News | udn.com | [udn.com](<https://udn.com/>) [w3newspapers.com](<https://www.w3newspapers.com/taiwan/>) | mixed | [aclanthology.org](<https://aclanthology.org/2020.nlp4if-1.2.pdf#page=1>) |
| China Times | chinatimes.com | [chinatimes.com](<https://www.chinatimes.com/>) [w3newspapers.com](<https://www.w3newspapers.com/taiwan/>) | aligned | [freedomhouse.org](<https://freedomhouse.org/country/taiwan/beijings-global-media-influence/2022>) |
| Lianhe Zaobao | zaobao.com.sg | [sph.com.sg](<https://www.sph.com.sg/media-centre/media-releases/lianhe-zaobao-celebrates-centennial-with-a-brand-refresh-and-four-commemorative-projects/>) [zaobao.com.sg](<https://www.zaobao.com.sg/>) | unrated | — |
| Lianhe Zaobao | zaobao.com | [sph.com.sg](<https://www.sph.com.sg/media-centre/media-releases/lianhe-zaobao-celebrates-centennial-with-a-brand-refresh-and-four-commemorative-projects/>) [zaobao.com](<https://www.zaobao.com/>) | unrated | — |
| Radio Free Asia | rfa.org | [rfa.org](<https://www.rfa.org/english/about/mission/>) [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/radio-free-asia/>) [rfa.org](<https://www.rfa.org/>) | unrated | — |
| Voice of America | voanews.com | [voachinese.com](<https://www.voachinese.com/p/3862.html>) [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/voice-of-america/>) [voanews.com](<https://www.voanews.com/>) | unrated | — |
| Voice of America | voachinese.com | [voachinese.com](<https://www.voachinese.com/p/3862.html>) [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/voice-of-america/>) [voachinese.com](<https://www.voachinese.com/>) | unrated | — |
| The Epoch Times | theepochtimes.com | [ofpra.gouv.fr](<https://www.ofpra.gouv.fr/sites/default/files/ofpra_flora/2002_chn_falungong_almightygod.pdf#page=3>) [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/the-epoch-times/>) [theepochtimes.com](<https://www.theepochtimes.com/>) | opposed | [ofpra.gouv.fr](<https://www.ofpra.gouv.fr/sites/default/files/ofpra_flora/2002_chn_falungong_almightygod.pdf#page=3>) |
| The Epoch Times | epochtimes.com | [ofpra.gouv.fr](<https://www.ofpra.gouv.fr/sites/default/files/ofpra_flora/2002_chn_falungong_almightygod.pdf#page=3>) [epochtimes.com](<https://www.epochtimes.com/>) | opposed | [ofpra.gouv.fr](<https://www.ofpra.gouv.fr/sites/default/files/ofpra_flora/2002_chn_falungong_almightygod.pdf#page=3>) |
| New Tang Dynasty Television | ntdtv.com | [ofpra.gouv.fr](<https://www.ofpra.gouv.fr/sites/default/files/ofpra_flora/2002_chn_falungong_almightygod.pdf#page=3>) [ntdtv.com](<https://www.ntdtv.com/>) | opposed | [ofpra.gouv.fr](<https://www.ofpra.gouv.fr/sites/default/files/ofpra_flora/2002_chn_falungong_almightygod.pdf#page=3>) |
| New Tang Dynasty Television | ntd.com | [ofpra.gouv.fr](<https://www.ofpra.gouv.fr/sites/default/files/ofpra_flora/2002_chn_falungong_almightygod.pdf#page=3>) [ntd.com](<https://www.ntd.com/>) | opposed | [ofpra.gouv.fr](<https://www.ofpra.gouv.fr/sites/default/files/ofpra_flora/2002_chn_falungong_almightygod.pdf#page=3>) |
| China Digital Times | chinadigitaltimes.net | [rsf.org](<https://rsf.org/en/china-digital-times>) [chinadigitaltimes.net](<https://chinadigitaltimes.net/chinese/%E5%85%B3%E4%BA%8E%E6%88%91%E4%BB%AC>) [chinadigitaltimes.net](<https://www.chinadigitaltimes.net/>) | unrated | — |
| BBC | bbc.com | [downloads.bbc.co.uk](<https://downloads.bbc.co.uk/aboutthebbc/insidethebbc/managementstructure/structureandgovernance/world_service_licence.pdf#page=12>) [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/bbc/>) [bbc.com](<https://www.bbc.com/>) | unrated | — |
| BBC | bbc.co.uk | [downloads.bbc.co.uk](<https://downloads.bbc.co.uk/aboutthebbc/insidethebbc/managementstructure/structureandgovernance/world_service_licence.pdf#page=12>) [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/bbc/>) [bbc.co.uk](<https://www.bbc.co.uk/>) | unrated | — |
| Financial Times | ft.com | [telummedia.com](<https://www.telummedia.com/public/media-industry-news/telum-talks-to-wang-feng-editor-in-chief-ftchinese-com/g5lrejedvp>) [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/financial-times/>) [w3newspapers.com](<https://www.w3newspapers.com/uk/>) | unrated | — |
| Financial Times | ftchinese.com | [telummedia.com](<https://www.telummedia.com/public/media-industry-news/telum-talks-to-wang-feng-editor-in-chief-ftchinese-com/g5lrejedvp>) [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/financial-times/>) [ftchinese.com](<https://www.ftchinese.com/>) | unrated | — |
| Al Jazeera | aljazeera.com | [mnd.gov.tw](<https://www.mnd.gov.tw/NewUpload/202202/%E5%BE%9E%E4%B8%8A%E6%B5%B7%E5%90%88%E4%BD%9C%E7%B5%84%E7%B9%94%E7%9A%84%E8%A6%96%E8%A7%92%E6%AA%A2%E8%A6%96%E4%B8%AD%E4%BF%84%E4%B8%AD%E4%BA%9E%E5%9C%B0%E5%8D%80%E5%9C%B0%E7%AB%B6%E5%90%88_520749.pdf#page=16>) [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/al-jazeera/>) [aljazeera.com](<https://www.aljazeera.com/>) | unrated | — |
| Al Jazeera | aljazeera.net | [mnd.gov.tw](<https://www.mnd.gov.tw/NewUpload/202202/%E5%BE%9E%E4%B8%8A%E6%B5%B7%E5%90%88%E4%BD%9C%E7%B5%84%E7%B9%94%E7%9A%84%E8%A6%96%E8%A7%92%E6%AA%A2%E8%A6%96%E4%B8%AD%E4%BF%84%E4%B8%AD%E4%BA%9E%E5%9C%B0%E5%8D%80%E5%9C%B0%E7%AB%B6%E5%90%88_520749.pdf#page=16>) [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/al-jazeera/>) [aljazeera.net](<https://www.aljazeera.net/>) | unrated | — |
| Deutsche Welle | dw.com | [static.dw.com](<https://static.dw.com/downloads/75471865/DW%20Fact%20Sheet%20%28English%29%202026.pdf#page=3>) | unrated | — |
| Sputnik | sputnikglobe.com | [scmp.com](<https://www.scmp.com/news/china/diplomacy/article/3252958/russia-makes-its-case-china-social-media-users-ahead-ukraine-war-anniversary>) [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/sputnik-news/>) | unrated | — |
| Sputnik | sputniknews.com | [scmp.com](<https://www.scmp.com/news/china/diplomacy/article/3252958/russia-makes-its-case-china-social-media-users-ahead-ukraine-war-anniversary>) [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/sputnik-news/>) [rtr.at](<https://www.rtr.at/TKP/aktuelles/entscheidungen/entscheidungen/R_4_22.pdf#page=4>) | unrated | — |
| Sputnik | sputniknews.cn | [scmp.com](<https://www.scmp.com/news/china/diplomacy/article/3252958/russia-makes-its-case-china-social-media-users-ahead-ukraine-war-anniversary>) [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/sputnik-news/>) [rtr.at](<https://www.rtr.at/TKP/aktuelles/entscheidungen/entscheidungen/R_4_22.pdf#page=4>) | unrated | — |

### Not applicable on both axes

Each line represents a non-news source or an outlet without a documented qualifying Chinese edition. Language coverage is incomplete. Revisit this exclusion when new editions surface.

| Outlet | Domains | Basis | Evidence |
| --- | --- | --- | --- |
| L'Humanité | humanite.fr | No qualifying edition found | [w3newspapers.com](<https://www.w3newspapers.com/france/>) [humanite.fr](<https://www.humanite.fr/>) |
| Blast | blast-info.fr | No qualifying edition found | [blast-info.fr](<https://www.blast-info.fr/>) |
| Mediapart | mediapart.fr | No qualifying edition found | [w3newspapers.com](<https://www.w3newspapers.com/france/>) [mediapart.fr](<https://www.mediapart.fr/>) |
| Libération | liberation.fr | No qualifying edition found | [w3newspapers.com](<https://www.w3newspapers.com/france/>) |
| Le HuffPost | huffingtonpost.fr, huffpost.fr | No qualifying edition found | [huffingtonpost.fr](<https://www.huffingtonpost.fr/static/mentions-legales>) [huffingtonpost.fr](<https://www.huffingtonpost.fr/>) |
| Le Nouvel Obs | nouvelobs.com | No qualifying edition found | [nouvelobs.com](<https://www.nouvelobs.com/>) |
| Le Monde | lemonde.fr | No qualifying edition found | [w3newspapers.com](<https://www.w3newspapers.com/france/>) |
| Marianne | marianne.net | No qualifying edition found | [marianne.net](<https://www.marianne.net/mentions-legales>) |
| Slate.fr | slate.fr | No qualifying edition found | [slate.fr](<https://www.slate.fr/>) |
| Franceinfo | franceinfo.fr, francetvinfo.fr | No qualifying edition found | [francetvpro.fr](<https://www.francetvpro.fr/contenu-de-presse/72924061>) |
| 20 Minutes | 20minutes.fr | No qualifying edition found | [w3newspapers.com](<https://www.w3newspapers.com/france/>) [20minutes.fr](<https://www.20minutes.fr/>) |
| Ouest-France | ouest-france.fr | No qualifying edition found | [w3newspapers.com](<https://www.w3newspapers.com/france/>) |
| Challenges | challenges.fr | No qualifying edition found | [w3newspapers.com](<https://www.w3newspapers.com/france/>) |
| France 24 | france24.com | No qualifying edition found | [w3newspapers.com](<https://www.w3newspapers.com/france/>) [francemediasmonde.com](<https://www.francemediasmonde.com/en/our-media/france-24/>) |
| BFMTV | bfmtv.com | No qualifying edition found | [w3newspapers.com](<https://www.w3newspapers.com/france/>) [bfmtv.com](<https://www.bfmtv.com/>) |
| Le Parisien | leparisien.fr | No qualifying edition found | [w3newspapers.com](<https://www.w3newspapers.com/france/>) |
| La Croix | la-croix.com | No qualifying edition found | [w3newspapers.com](<https://www.w3newspapers.com/france/>) [la-croix.com](<https://www.la-croix.com/>) |
| L'Express | lexpress.fr | No qualifying edition found | [w3newspapers.com](<https://www.w3newspapers.com/france/>) [lexpress.fr](<https://www.lexpress.fr/>) |
| TF1 INFO | tf1info.fr, lci.fr | No qualifying edition found | [w3newspapers.com](<https://www.w3newspapers.com/france/>) |
| Les Echos | lesechos.fr | No qualifying edition found | [w3newspapers.com](<https://www.w3newspapers.com/france/>) |
| Le Point | lepoint.fr | No qualifying edition found | [w3newspapers.com](<https://www.w3newspapers.com/france/>) |
| L'Opinion | lopinion.fr | No qualifying edition found | [w3newspapers.com](<https://www.w3newspapers.com/france/>) |
| JDD | lejdd.fr | No qualifying edition found | [w3newspapers.com](<https://www.w3newspapers.com/france/>) |
| CNews | cnews.fr | No qualifying edition found | [journaux.info](<https://www.journaux.info/france>) |
| Le Figaro | lefigaro.fr | No qualifying edition found | [w3newspapers.com](<https://www.w3newspapers.com/france/>) [lefigaro.fr](<https://www.lefigaro.fr/>) |
| Atlantico | atlantico.fr | No qualifying edition found | [atlantico.fr](<https://www.atlantico.fr/>) |
| Causeur | causeur.fr | No qualifying edition found | [journaux.info](<https://www.journaux.info/france>) [causeur.fr](<https://www.causeur.fr/>) |
| Fdesouche | fdesouche.com | No qualifying edition found | [fdesouche.com](<https://www.fdesouche.com/>) |
| Valeurs actuelles | valeursactuelles.com | No qualifying edition found | [acpm.fr](<https://www.acpm.fr/les-membres/support/2812996306-1-1/valeurs-actuelles>) [valeursactuelles.com](<https://www.valeursactuelles.com/>) |
| The Washington Post | washingtonpost.com | No qualifying edition found | [w3newspapers.com](<https://www.w3newspapers.com/usa/>) |
| USA Today | usatoday.com | No qualifying edition found | [w3newspapers.com](<https://www.w3newspapers.com/usa/>) |
| Los Angeles Times | latimes.com | No qualifying edition found | [w3newspapers.com](<https://www.w3newspapers.com/usa/>) |
| Associated Press | apnews.com | No qualifying edition found | [w3newspapers.com](<https://www.w3newspapers.com/usa/>) |
| CNN | cnn.com | No qualifying edition found | [w3newspapers.com](<https://www.w3newspapers.com/usa/>) [cnnpressroom.blogs.cnn.com](<https://cnnpressroom.blogs.cnn.com/2014/10/16/new-global-survey-ranks-cnn-as-top-international-news-brand/>) |
| Fox News | foxnews.com | No qualifying edition found | [w3newspapers.com](<https://www.w3newspapers.com/usa/>) [foxnews.com](<https://www.foxnews.com/>) |
| MS NOW | ms.now, msnbc.com | No qualifying edition found | [newscaststudio.com](<https://www.newscaststudio.com/2025/11/18/ms-now-website/>) |
| NBC News | nbcnews.com | No qualifying edition found | [w3newspapers.com](<https://www.w3newspapers.com/usa/>) [nbcnews.com](<https://www.nbcnews.com/>) |
| CBS News | cbsnews.com | No qualifying edition found | [w3newspapers.com](<https://www.w3newspapers.com/usa/>) [cbsnews.com](<https://www.cbsnews.com/>) |
| ABC News | abcnews.com, go.com | No qualifying edition found | [w3newspapers.com](<https://www.w3newspapers.com/usa/>) |
| NPR | npr.org | No qualifying edition found | [w3newspapers.com](<https://www.w3newspapers.com/usa/>) [npr.org](<https://www.npr.org/>) |
| PBS | pbs.org | No qualifying edition found | [w3newspapers.com](<https://www.w3newspapers.com/usa/>) |
| Politico | politico.com | No qualifying edition found | [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/politico/>) |
| Axios | axios.com | No qualifying edition found | [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/axios/>) |
| The Hill | thehill.com | No qualifying edition found | [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/the-hill/>) |
| Bloomberg | bloomberg.com | No qualifying edition found | [w3newspapers.com](<https://www.w3newspapers.com/usa/>) |
| Time | time.com | No qualifying edition found | [time.com](<https://time.com/time-usa-terms-of-service/>) [time.com](<https://www.time.com/>) |
| Newsweek | newsweek.com | No qualifying edition found | [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/newsweek/>) [newsweek.com](<https://www.newsweek.com/>) |
| The Atlantic | theatlantic.com | No qualifying edition found | [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/the-atlantic/>) |
| Vox | vox.com | No qualifying edition found | [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/vox/>) |
| Slate | slate.com | No qualifying edition found | [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/slate/>) [slate.com](<https://www.slate.com/>) |
| HuffPost | huffpost.com, huffingtonpost.com | No qualifying edition found | [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/huffington-post/>) |
| Mother Jones | motherjones.com | No qualifying edition found | [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/mother-jones/>) [motherjones.com](<https://www.motherjones.com/>) |
| The Nation | thenation.com | No qualifying edition found | [newspapers.directory](<https://www.newspapers.directory/us.htm>) [thenation.com](<https://www.thenation.com/>) |
| New York Post | nypost.com | No qualifying edition found | [newspapers.directory](<https://www.newspapers.directory/us.htm>) [nypost.com](<https://www.nypost.com/>) |
| Washington Examiner | washingtonexaminer.com | No qualifying edition found | [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/washington-examiner/>) |
| The Washington Times | washingtontimes.com | No qualifying edition found | [newspapers.directory](<https://www.newspapers.directory/us.htm>) |
| National Review | nationalreview.com | No qualifying edition found | [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/national-review/>) [nationalreview.com](<https://www.nationalreview.com/>) |
| The Daily Wire | dailywire.com | No qualifying edition found | [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/the-daily-wire/>) [dailywire.com](<https://www.dailywire.com/>) |
| Daily Caller | dailycaller.com | No qualifying edition found | [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/daily-caller/>) [dailycaller.com](<https://www.dailycaller.com/>) |
| Breitbart | breitbart.com | No qualifying edition found | [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/breitbart/>) [breitbart.com](<https://www.breitbart.com/>) |
| Newsmax | newsmax.com | No qualifying edition found | [ir.newsmax.com](<https://ir.newsmax.com/overview/>) [newsmax.com](<https://www.newsmax.com/>) |
| The Free Press | thefp.com | No qualifying edition found | [thefp.com](<https://www.thefp.com/p/faq>) |
| Reason | reason.com | No qualifying edition found | [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/reason/>) [reason.com](<https://www.reason.com/>) |
| ProPublica | propublica.org | No qualifying edition found | [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/propublica/>) [propublica.org](<https://www.propublica.org/>) |
| Foreign Policy | foreignpolicy.com | No qualifying edition found | [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/foreign-policy/>) |
| Foreign Affairs | foreignaffairs.com | No qualifying edition found | [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/foreign-affairs/>) [foreignaffairs.com](<https://www.foreignaffairs.com/>) |
| Business Insider | businessinsider.com | No qualifying edition found | [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/business-insider/>) [businessinsider.com](<https://www.businessinsider.com/>) |
| CNBC | cnbc.com | No qualifying edition found | [w3newspapers.com](<https://www.w3newspapers.com/usa/>) |
| Forbes | forbes.com | No qualifying edition found | [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/forbes/>) |
| South China Morning Post | scmp.com | No qualifying edition found | [scmp.com](<https://www.scmp.com/>) [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/south-china-morning-post/>) [qz.com](<https://qz.com/777906/the-south-china-morning-post-has-suddenly-shut-down-its-chinese-language-website>) |
| Hong Kong Free Press | hongkongfp.com | No qualifying edition found | [hongkongfp.com](<https://www.hongkongfp.com/>) [hk.linkedin.com](<https://hk.linkedin.com/company/hong-kong-free-press>) |
| Taipei Times | taipeitimes.com | No qualifying edition found | [w3newspapers.com](<https://www.w3newspapers.com/taiwan/>) [taipeitimes.com](<https://www.taipeitimes.com/>) |
| Reuters | reuters.com | No qualifying edition found | [w3newspapers.com](<https://www.w3newspapers.com/usa/>) |
| The Guardian | theguardian.com | No qualifying edition found | [w3newspapers.com](<https://www.w3newspapers.com/uk/>) [theguardian.com](<https://www.theguardian.com/>) |
| The Economist | economist.com | No qualifying edition found | [w3newspapers.com](<https://www.w3newspapers.com/uk/>) |
| Euronews | euronews.com | No qualifying edition found | [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/euronews/>) [euronews.com](<https://www.euronews.com/about>) |
| The Telegraph | telegraph.co.uk | No qualifying edition found | [w3newspapers.com](<https://www.w3newspapers.com/uk/>) |
| The Times | thetimes.com, thetimes.co.uk | No qualifying edition found | [w3newspapers.com](<https://www.w3newspapers.com/uk/>) |
| Nikkei Asia | nikkei.com | No qualifying edition found | [asia.nikkei.com](<https://asia.nikkei.com/>) [marketing.nikkei.com](<https://marketing.nikkei.com/english/upload_img/Nikkei%20Asia_EN_Advertising_2023_0821.pdf#page=3>) |
| RT | rt.com, rt-english.com | No qualifying edition found | [rt.com](<https://www.rt.com/>) [zenodo.org](<https://zenodo.org/records/23863495>) |
| Wikipedia | wikipedia.org | encyclopedic | [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/wikipedia/>) [wikimediafoundation.org](<https://wikimediafoundation.org/story/abstract-wikipedia/>) [upload.wikimedia.org](<https://upload.wikimedia.org/wikipedia/commons/f/ff/Wikimedia%2C_Wikipedia%2C_and_Language_slide_deck_NCSU_2024.pdf#page=14>) |
| Baidu Baike | baidu.com | encyclopedic | [mreid.warwick.ac.uk](<https://mreid.warwick.ac.uk/Personal/Chinese_online_resources.pdf#page=2>) |
| Apollo | apollo.eco | commercial | [apollo.eco](<https://apollo.eco/why/>) |
| BBVA | bbva.com | commercial | [shareholdersandinvestors.bbva.com](<https://shareholdersandinvestors.bbva.com/wp-content/uploads/2026/07/NP-Resultados-BBVA-2T2026_ENG.pdf#page=7>) |
| FPS Public Health | belgium.be | government | [health.belgium.be](<https://www.health.belgium.be/en/news/2026-1-what-outcome-cop29>) |
| Center for Climate and Energy Solutions | c2es.org | igo_ngo | [c2es.org](<https://www.c2es.org/about/support-our-work/>) |
| Canada.ca | canada.ca | government | [canada.ca](<https://www.canada.ca/en/services/environment/weather/climatechange/canada-international-action/un-climate-change-conference/cop30-summit/summary-outcomes.html>) |
| Center for Sustainable Finance | centerforsustainablefinance.com | academic | [centerforsustainablefinance.com](<https://centerforsustainablefinance.com/keep-updated/cop30-outcomes-what-belm-delivered>) |
| Center for Economic and Social Rights | cesr.org | igo_ngo | [cesr.org](<https://cesr.org/about-us/>) |
| Council on Foreign Relations | cfr.org | igo_ngo | [cfr.org](<https://www.cfr.org/celebrating-a-century/from-the-think-tank>) |
| COP30 Brazilian Presidency | cop30.br | government | [cop30.br](<https://cop30.br/en/news-about-cop30/2025/nov25/cop30-approves-belem-package1?utm_source=openai>) |
| DCCEEW | dcceew.gov.au | government | [dcceew.gov.au](<https://www.dcceew.gov.au/about/who-we-are>) |
| Project Drawdown | drawdown.org | igo_ngo | [drawdown.org](<https://drawdown.org/about>) |
| Drishti IAS | drishtiias.com | commercial | [arkajainuniversity.ac.in](<https://arkajainuniversity.ac.in/wp-content/uploads/2024/03/AJU_TP_UG_0045_23-24_Drishti-IAS.pdf#page=1>) |
| Earth.Org | earth.org | igo_ngo | [earth.org](<https://earth.org/zones/hong-kong/>) |
| European Commission | europa.eu | igo_ngo | [climate.ec.europa.eu](<https://climate.ec.europa.eu/news-other-reads/news/what-did-cop30-achieve-2025-12-01_en>) |
| Global CCS Institute | globalccsinstitute.com | igo_ngo | [globalccsinstitute.com](<https://www.globalccsinstitute.com/about-us/>) |
| IESE Business School | iese.edu | academic | [iese.edu](<https://www.iese.edu/>) |
| International Institute for Sustainable Development | iisd.org | igo_ngo | [unfccc.int](<https://unfccc.int/sites/default/files/cop22_ieta_business_hub_program_guide.pdf#page=40>) |
| King’s College London | kcl.ac.uk | academic | [kcl.ac.uk](<https://www.kcl.ac.uk/your-quick-guide-to-the-outcomes-of-cop30>) |
| Morgan, Lewis & Bockius LLP | morganlewis.com | commercial | [legal500.com](<https://www.legal500.com/firms/50696-morgan-lewis-bockius-llp/c-united-states/about>) |
| ODI Global | odi.org | igo_ngo | [odi.org](<https://odi.org/en/about/>) |
| UK Parliament | parliament.uk | government | [parliament.uk](<https://www.parliament.uk/>) |
| Press Information Bureau | pib.gov.in | government | [pib.gov.in](<https://www.pib.gov.in/PressReleaseIframePage.aspx?PRID=2193076&reg=3&lang=2>) |
| RMSI | rmsi.com | commercial | [rmsi.com](<https://www.rmsi.com/about-rmsi-overview/>) |
| Tropical Forest Forever Facility | tfff.earth | igo_ngo | [fiftrustee.worldbank.org](<https://fiftrustee.worldbank.org/en/about/unit/pim/fiftrustee/fund-detail/tfff>) |
| IPI Global Observatory | theglobalobservatory.org | igo_ngo | [theglobalobservatory.org](<https://theglobalobservatory.org/about/>) |
| Travers Smith | traverssmith.com | commercial | [traverssmith.com](<https://www.traverssmith.com/join-us/early-careers>) |
| United Nations | un.org | igo_ngo | [ungm.org](<https://www.ungm.org/Shared/KnowledgeCenter/Document?documentId=451229&widgetId=1087#page=4>) |
| UN Environment Programme | unep.org | igo_ngo | [unep.org](<https://www.unep.org/en>) |
| UN Climate Change | unfccc.int | igo_ngo | [unfccc.int](<https://unfccc.int/about-us/about-the-secretariat>) |
| United Nations University | unu.edu | academic | [unu.edu](<https://unu.edu/ehs/article/5-outcomes-cop-30-what-belem-political-package-really-delivered?utm_source=openai>) |
| World Economic Forum | weforum.org | igo_ngo | [www3.weforum.org](<https://www3.weforum.org/docs/WEF_FM_Charter.pdf#page=1>) |
| Woodwell Climate Research Center | woodwellclimate.org | igo_ngo | [naccesu.uri.edu](<https://naccesu.uri.edu/partners/woodwell-climate-research-center/>) |
| World Resources Institute | wri.org | igo_ngo | [wri.org](<https://www.wri.org/news/statement-cop30-delivers-forests-and-finance-underdelivers-fossil-fuels>) |
| Carbon Brief | carbonbrief.org | No qualifying edition found | [uk.linkedin.com](<https://uk.linkedin.com/company/carbon-brief>) [carbonbrief.org](<https://www.carbonbrief.org/cop30-key-outcomes-agreed-at-the-un-climate-talks-in-belem>) |
| Climate Home News | climatechangenews.com | No qualifying edition found | [impressorg.com](<https://www.impressorg.com/publications/climate-home-news/>) [uk.linkedin.com](<https://uk.linkedin.com/company/climate-home-news>) |
| Energy News | energynews.pro | No qualifying edition found | [news.europawire.eu](<https://news.europawire.eu/publications/publications-in-france/publications-magazines-blogs-in-france-that-cover-the-energy-gas-oil-industry/>) [muckrack.com](<https://muckrack.com/media-outlet/energynews-4>) |
| RTBF | rtbf.be | No qualifying edition found | [rtbf.be](<https://www.rtbf.be/article/energies-fossiles-forets-qu-est-ce-qui-a-ete-decide-pour-le-climat-lors-de-la-cop30-a-belem-au-bresil-11636132>) |
| Agência Brasil / EBC | ebc.com.br | No qualifying edition found | [ebc.com.br](<https://www.ebc.com.br/sobre/agencia-brasil>) [agenciabrasil.ebc.com.br](<https://agenciabrasil.ebc.com.br/es/geral>) |
| Vietnam News Agency | vnanet.vn | No qualifying edition found | [vnanet.vn](<https://vnanet.vn/en/introl/vietnam-news-agency-trustworthy-and-strategic-information-centre-of-the-party-and-state-1033.html>) [nvsk.vnanet.vn](<https://nvsk.vnanet.vn/cop30-khep-lai-voi-cac-cam-ket-ve-khi-hau-tai-chinh-va-rung-nhiet-doi-4-179040.vna>) |

## 5. Collisions and changes of name

Only exact keys qualify. The source table retains all original domains. The following discarded subdomain rows affect covered keys. No sibling transfer can turn one of these into an exact match.

| Raw domain | Registrable | Excluded metrics |
| --- | --- | --- |
| abcnews.go.com | go.com | mbfc, allsides_2018file, robertson_mturk, bakshy_fb, eady_media |
| america.aljazeera.com | aljazeera.com | bakshy_fb |
| blogs.wsj.com | wsj.com | bakshy_fb |
| cnnpressroom.blogs.cnn.com | cnn.com | robertson_mturk |
| edition.cnn.com | cnn.com | bakshy_fb |
| elections.huffingtonpost.com | huffingtonpost.com | robertson_mturk |
| en.wikipedia.org | wikipedia.org | robertson_mturk, bakshy_fb |
| fr.sputniknews.com | sputniknews.com | mbfc |
| insider.foxnews.com | foxnews.com | robertson_mturk, bakshy_fb |
| it.sputniknews.com | sputniknews.com | mbfc |
| krugman.blogs.nytimes.com | nytimes.com | allsides_2018file |
| latino.foxnews.com | foxnews.com | allsides_2018file, bakshy_fb |
| money.cnn.com | cnn.com | robertson_mturk, bakshy_fb |
| nation.foxnews.com | foxnews.com | robertson_mturk, bakshy_fb |
| online.wsj.com | wsj.com | allsides_2018file, bakshy_fb |
| radio.foxnews.com | foxnews.com | bakshy_fb |
| video.foxnews.com | foxnews.com | bakshy_fb |
| webtv.un.org | un.org | robertson_mturk |

ABC News illustrates the risk. abcnews.go.com has MBFC −0.33 and historical AllSides −0.5. Neither go.com nor abcnews.com has an exact MBFC score. Keep the outlet unrated. Manually filter go.com, baidu.com, ccdi.gov.cn, nikkei.com and the mainland portals before attributing all of their traffic to a title. The extractor also merges language editions such as cn.nytimes.com and nytimes.com.

### All grouped domains

Primary appears first. An empty exact rating is shown as a dash. Scores in the last column are editorial inputs after eligibility and sibling rules. Audience scores always stay with the exact domain.

| Outlet | Domains in priority order | Exact MBFC in same order | Applied source and score |
| --- | --- | --- | --- |
| Le HuffPost | huffingtonpost.fr, huffpost.fr | —, — | frideo -0.9962 |
| Franceinfo | franceinfo.fr, francetvinfo.fr | —, -0.33 | frideo -0.4112 |
| TF1 INFO | tf1info.fr, lci.fr | —, — | frideo 0.3565 |
| MS NOW | ms.now, msnbc.com | —, -0.66 | mbfc -0.66 |
| ABC News | abcnews.com, go.com | —, — | unrated |
| HuffPost | huffpost.com, huffingtonpost.com | -0.66, -0.33 | mbfc -0.66 |
| Xinhua News Agency | xinhuanet.com, news.cn, xinhua.org | -0.66, -0.66, — | not_applicable |
| PLA Daily | 81.cn, jfjb.com.cn, pladaily.com.cn, chinamil.com.cn | —, —, —, — | not_applicable |
| China Daily | chinadaily.com.cn, chinadailyhk.com | -0.66, — | not_applicable |
| China Central Television | cctv.com, cctv.com.cn, cntv.cn | -0.33, —, — | not_applicable |
| China Radio International | cri.cn, guojizaixian.cn | —, — | not_applicable |
| China Youth Daily | cyol.com, cyol.net | —, — | not_applicable |
| China News Service | chinanews.com.cn, chinanews.com, ecns.cn | —, —, — | not_applicable |
| Global Times / Huanqiu | globaltimes.cn, huanqiu.com | -0.66, — | not_applicable |
| Yicai | yicai.com, yicaiglobal.com | —, — | not_applicable |
| Caixin | caixin.com, caixinglobal.com | —, 0.33 | not_applicable |
| Sina | sina.com.cn, sina.com, sina.cn | —, —, — | not_applicable |
| Ta Kung Pao | takungpao.com.hk, takungpao.com | —, — | unrated |
| Central News Agency | cna.com.tw, focustaiwan.tw | —, -0.33 | mbfc -0.33 |
| Lianhe Zaobao | zaobao.com.sg, zaobao.com | —, — | unrated |
| Voice of America | voanews.com, voachinese.com | 0.0, — | mbfc 0.0 |
| The Epoch Times | theepochtimes.com, epochtimes.com | 0.66, — | mbfc 0.66 |
| New Tang Dynasty Television | ntdtv.com, ntd.com | —, 0.66 | mbfc 0.66 |
| BBC | bbc.com, bbc.co.uk | -0.33, — | mbfc -0.33 |
| Financial Times | ft.com, ftchinese.com | 0.0, — | mbfc 0.0 |
| Al Jazeera | aljazeera.com, aljazeera.net | -0.33, — | mbfc -0.33 |
| The Times | thetimes.com, thetimes.co.uk | —, 0.33 | mbfc 0.33 |
| RT | rt.com, rt-english.com | 0.33, — | mbfc 0.33 |
| Sputnik | sputnikglobe.com, sputniknews.com, sputniknews.cn | —, 0.33, — | mbfc 0.33 |

US HuffPost has the only conflicting raw sibling ratings. The primary score is −0.66 and the older domain has −0.33. Both collapse to left. Ratings carried through name changes can outlive an editorial team. Review the following URL evidence.

| Key | Finding | Source |
| --- | --- | --- |
| francetvinfo.fr | franceinfo.fr replaced francetvinfo.fr. | [francetvpro.fr](<https://www.francetvpro.fr/contenu-de-presse/72924061>) [zenodo.org](<https://zenodo.org/records/23863495>) |
| lci.fr | LCI.fr redirects to TF1 INFO. No label assigned to the broader TF1 entertainment site. | [journaux.info](<https://www.journaux.info/france>) [ozap.com](<https://www.ozap.com/actu/exit-lci-fr-tf1-lance-tf1-info-une-nouvelle-offre-digitale-d-information/612555>) [groupe-tf1.fr](<https://groupe-tf1.fr/fr/investisseurs/espace-actionnaires>) |
| huffpost.fr | Redirects to huffingtonpost.fr. French title kept separate from US HuffPost. | [huffpost.fr](<https://www.huffpost.fr/>) [eurotopics.net](<https://www.eurotopics.net/fr/193080/le-huffpost>) |
| nouvelobs.com | L’Obs became Le Nouvel Obs on nouvelobs.com. | [nouvelobs.com](<https://www.nouvelobs.com/>) [lemediaplus.com](<https://www.lemediaplus.com/lobs-rebaptise-le-nouvel-obs-a-partir-du-21-mars-pour-conquerir-de-nouveaux-lecteurs/>) [eurotopics.net](<https://www.eurotopics.net/fr/148700/l-obs>) |
| blast-info.fr | The Blast masthead identifies its news site. No unrelated Blast domain included. | [blast-info.fr](<https://www.blast-info.fr/>) |
| lejdd.fr | Le Journal du Dimanche uses lejdd.fr. No second domain confirmed. | [w3newspapers.com](<https://www.w3newspapers.com/france/>) [rsf.org](<https://rsf.org/fr/protagoniste-vincent-bollor%C3%A9-france>) |
| ms.now | MSNBC changed to MS NOW. Current AllSides continuity needs review. | [newscaststudio.com](<https://www.newscaststudio.com/2025/11/18/ms-now-website/>) [versantmedia.com](<https://www.versantmedia.com/about>) |
| huffingtonpost.com | Redirects to huffpost.com. | [huffingtonpost.com](<https://www.huffingtonpost.com/>) [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/huffington-post/>) |
| thetimes.co.uk | Redirects to thetimes.com. | [thetimes.co.uk](<https://www.thetimes.co.uk/>) [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/the-times-of-london/>) |
| go.com | ABC News redirect to abcnews.com on the www alias. | [abcnews.go.com](<https://www.abcnews.go.com/>) [mediabiasfactcheck.com](<https://mediabiasfactcheck.com/abc-news/>) |
| rt.com | Observed redirect to rt-english.com. | [rt.com](<https://www.rt.com/>) [zenodo.org](<https://zenodo.org/records/23863495>) |
| legaldaily.com.cn | CMP’s 法制日报 is mapped to 法治日报, also described as Rule of Law Daily in the SMM assets. | [cpc.people.com.cn](<https://cpc.people.com.cn/n1/2021/0115/c64162-32000419.html>) [zenodo.org](<https://zenodo.org/records/23863495>) |

## 6. Missing or uncertain labels

**Left/right unrated**

- No FrIdéo match for French news — euronews.com.
- No current AllSides and no eligible exact or sibling MBFC value — abcnews.com, go.com, thefp.com, mingpao.com, hk01.com, rthk.hk, takungpao.com.hk, takungpao.com, wenweipo.com, hongkongfp.com, ltn.com.tw, udn.com, chinatimes.com, zaobao.com.sg, zaobao.com, energynews.pro, rtbf.be, ebc.com.br, vnanet.vn.

**Unrated stance** — no sufficiently clear current or historical description of a position toward the PRC government found for rfi.fr, nytimes.com, wsj.com, mingpao.com, hk01.com, rthk.hk, cna.com.tw, focustaiwan.tw, zaobao.com.sg, zaobao.com, rfa.org, voanews.com, voachinese.com, chinadigitaltimes.net, bbc.com, bbc.co.uk, ft.com, ftchinese.com, aljazeera.com, aljazeera.net, dw.com, sputnikglobe.com, sputniknews.com, sputniknews.cn.

**State affiliation unknown for news** — identity evidence did not resolve public funding, protection, or control for blast-info.fr, huffingtonpost.fr, huffpost.fr, bfmtv.com, fdesouche.com, valeursactuelles.com, pbs.org, time.com, washingtontimes.com, newsmax.com, thefp.com, caixin.com, caixinglobal.com, sina.com.cn, sina.com, sina.cn, sohu.com, 163.com, qq.com, mingpao.com, hk01.com, ltn.com.tw, udn.com, chinatimes.com, zaobao.com.sg, zaobao.com, reuters.com, telegraph.co.uk, nikkei.com, carbonbrief.org, climatechangenews.com, energynews.pro. For the reference host baidu.com this also remains unassessed. In particular, PBS is independent public in SMM but continued public support requires checking. NPR is coded none after regular federal support ended, subject to indirect funding review.

**Type-only institutions** — country and languages blank, affiliation unknown by design for apollo.eco, bbva.com, belgium.be, c2es.org, canada.ca, centerforsustainablefinance.com, cesr.org, cfr.org, cop30.br, dcceew.gov.au, drawdown.org, drishtiias.com, earth.org, europa.eu, globalccsinstitute.com, iese.edu, iisd.org, kcl.ac.uk, morganlewis.com, odi.org, parliament.uk, pib.gov.in, rmsi.com, tfff.earth, theglobalobservatory.org, traverssmith.com, un.org, unep.org, unfccc.int, unu.edu, weforum.org, woodwellclimate.org, wri.org. Earth.Org describes itself as an environmental nonprofit. Global Observatory is published by the International Peace Institute. Review both if treating analysis publications as news. European Commission is grouped with intergovernmental bodies.

**Country withheld** — Energy News has competing directory entries. Without a country it falls through the general rule and lacks an exact MBFC match. Compare [muckrack.com](<https://muckrack.com/media-outlet/energynews-4>) [news.europawire.eu](<https://news.europawire.eu/publications/publications-in-france/publications-magazines-blogs-in-france-that-cover-the-energy-gas-oil-industry/>).

**Low-confidence French ratings** — [FrIdéo](<https://www.data.gouv.fr/datasets/frideo-scores-dideologie-de-30-medias-francais>) uses a panel-relative scale. An interval across zero weakens a directional label. Sparse inputs weaken any band.

| Outlet | Score | Analytic 95% interval | Sparse | Applied |
| --- | --- | --- | --- | --- |
| Blast | -1.6473 | -2.3862 to -0.9084 | True | left |
| Le HuffPost | -0.9962 | -1.8097 to -0.1828 | True | left |
| Slate.fr | -0.5287 | -1.2676 to 0.2102 | True | left |
| Franceinfo | -0.4112 | -0.9333 to 0.1109 | False | left |
| 20 Minutes | -0.3136 | -0.818 to 0.1907 | False | left |
| Challenges | -0.1048 | -0.8437 to 0.6341 | True | center |
| TF1 INFO | 0.3565 | -0.3148 to 1.0278 | False | right |
| Les Echos | 0.4287 | -0.2207 to 1.0782 | False | right |
| Le Point | 0.5628 | -0.093 to 1.2187 | False | right |
| L'Opinion | 0.5989 | -0.0505 to 1.2483 | False | right |
| Atlantico | 1.0771 | 0.2888 to 1.8654 | True | right |

## 7. Access failures and human lookups

**AllSides** returned HTTP 403 at the [ratings directory](<https://www.allsides.com/media-bias/media-bias-ratings>). The earlier [NYT page request](<https://www.allsides.com/news-source/new-york-times-media-bias>) showed no usable rating. Automated access stopped. For each name below use that directory to open the publisher’s current news profile, distinguish news from opinion and television from online where split, and enter the rating, canonical URL and date with an excerpt. Leave fields blank for an absent profile. Individual profile URLs were not guessed.

**US roster** — The New York Times, The Washington Post, The Wall Street Journal, USA Today, Los Angeles Times, Associated Press, CNN, Fox News, MS NOW, NBC News, CBS News, ABC News, NPR, PBS, Politico, Axios, The Hill, Bloomberg, Time, Newsweek, The Atlantic, Vox, Slate, HuffPost, Mother Jones, The Nation, New York Post, Washington Examiner, The Washington Times, National Review, The Daily Wire, Daily Caller, Breitbart, Newsmax, The Free Press, Reason, ProPublica, Foreign Policy, Foreign Affairs, Business Insider, CNBC, Forbes.

**International roster** — Reuters, BBC, The Guardian, Financial Times, The Economist, Al Jazeera, Deutsche Welle, Euronews, The Telegraph, The Times, Nikkei Asia, RT, Sputnik.

**Additional news** — South China Morning Post, Ming Pao, HK01, RTHK, Ta Kung Pao, Wen Wei Po, Hong Kong Free Press, Central News Agency, Liberty Times, United Daily News, China Times, Taipei Times, Lianhe Zaobao, Radio Free Asia, Voice of America, The Epoch Times, New Tang Dynasty Television, China Digital Times, Carbon Brief, Climate Home News, Energy News, RTBF, Agência Brasil / EBC, Vietnam News Agency.

**Publisher and reference pages**. Status codes describe individual attempts. Timeouts, missing text and connection errors are inconclusive. The linked source in evidence.csv may be a previously opened page, an institutional profile or a directory identifying the same domain. For news, check the masthead, current publisher and editions. For institutions, confirm the cited unit and type.

| Site | Response | Exact request |
| --- | --- | --- |
| DomainDemo licence | Timeout | [open](<https://zenodo.org/records/15151613>) |
| Wikipedia | 403 | [open](<https://en.wikipedia.org/wiki/The_New_York_Times>) |
| Worldpress directory | 403 | [open](<https://www.worldpress.org/newspapers/AMERICAS/The_United_States_of_America.cfm>) |
| apnews.com | 403 | [open](<https://www.apnews.com/>) |
| axios.com | 403 | [open](<https://www.axios.com/>) |
| bloomberg.com | 403 | [open](<https://www.bloomberg.com/>) |
| challenges.fr | 403 | [open](<https://www.challenges.fr/>) |
| climatechangenews.com | 403 | [open](<https://www.climatechangenews.com/2026-11-03/brazils-fossil-fuel-roadmap-sketches-out-first-global-timetable/>) |
| cna.com.tw | 403 | [open](<https://www.cna.com.tw/>) |
| cnbc.com | 403 | [open](<https://www.cnbc.com/>) |
| cnews.fr | 403 | [open](<https://www.cnews.fr/>) |
| dcceew.gov.au | ReadTimeout | [open](<https://www.dcceew.gov.au/climate-change/international-climate-action/unfccc-cop/cop31>) |
| dw.com | No text | [open](<https://www.dw.com/>) |
| ebc.com.br | 500 | [open](<https://agenciabrasil.ebc.com.br/en/meio-ambiente/noticia/2026-03/cop30-report-lists-56-decisions-calls-global-implementation>) |
| economist.com | 403 | [open](<https://www.economist.com/>) |
| energynews.pro | CrowdSec Challenge | [open](<https://energynews.pro/en/cop30-belem-what-was-agreed>) |
| focustaiwan.tw | 403 | [open](<https://www.focustaiwan.tw/>) |
| foreignpolicy.com | 403 | [open](<https://www.foreignpolicy.com/>) |
| france24.com | 403 | [open](<https://www.france24.com/>) |
| ft.com | 403 | [open](<https://www.ft.com/>) |
| iisd.org | 403 | [open](<https://www.iisd.org/articles/insight/cop-30-outcome-what-it-means-and-whats-next>) |
| latimes.com | 403 | [open](<https://www.latimes.com/>) |
| leparisien.fr | 403 | [open](<https://www.leparisien.fr/>) |
| lepoint.fr | 403 | [open](<https://www.lepoint.fr/>) |
| lesechos.fr | 403 | [open](<https://www.lesechos.fr/>) |
| liberation.fr | 403 | [open](<https://www.liberation.fr/>) |
| lopinion.fr | 403 | [open](<https://www.lopinion.fr/>) |
| marianne.net | 403 | [open](<https://www.marianne.net/>) |
| morganlewis.com | 403 | [open](<https://www.morganlewis.com/pubs/2025/12/cop30-key-outcomes-for-carbon-markets>) |
| nytimes.com | 403 | [open](<https://www.nytimes.com/>) |
| ouest-france.fr | 403 | [open](<https://www.ouest-france.fr/>) |
| pbs.org | 403 | [open](<https://www.pbs.org/>) |
| politico.com | 403 | [open](<https://www.politico.com/>) |
| rfi.fr | 403 | [open](<https://www.rfi.fr/>) |
| sputnikglobe.com | ConnectionError | [open](<https://www.sputnikglobe.com/>) |
| sputniknews.cn | ReadTimeout | [open](<https://sputniknews.cn/>) |
| sputniknews.com | ReadTimeout | [open](<https://www.sputniknews.com/>) |
| takungpao.com | 502 | [open](<https://www.takungpao.com/>) |
| telegraph.co.uk | 403 | [open](<https://www.telegraph.co.uk/>) |
| tfff.earth | 403 | [open](<https://tfff.earth/cop30-ends-with-over-us-6-7-billion-for-the-tfff/>) |
| theatlantic.com | 403 | [open](<https://www.theatlantic.com/>) |
| thehill.com | 403 | [open](<https://www.thehill.com/>) |
| un.org | 403 | [open](<https://www.un.org/en/climatechange/cop30?utm_source=openai>) |
| usatoday.com | 402 | [open](<https://www.usatoday.com/>) |
| vox.com | 403 | [open](<https://www.vox.com/>) |
| washingtonexaminer.com | 403 | [open](<https://www.washingtonexaminer.com/>) |
| washingtonpost.com | ReadTimeout | [open](<https://www.washingtonpost.com/>) |
| washingtontimes.com | 403 | [open](<https://www.washingtontimes.com/>) |
| weforum.org | 403 | [open](<https://www.weforum.org/stories/2025/12/what-happened-cop30-whats-next/>) |
| woodwellclimate.org | 403 | [open](<https://woodwellclimate.org/>) |
| wsj.com | 403 | [open](<https://www.wsj.com/>) |
| www.163.com | 403 | [open](<https://www.163.com/>) |
| www.forbes.com | 403 | [open](<https://www.forbes.com/>) |
| www.guancha.cn | ReadTimeout | [open](<https://www.guancha.cn/>) |
| www.lejdd.fr | 403 | [open](<https://www.lejdd.fr/>) |
| www.lejournaldudimanche.fr | ConnectionError | [open](<https://www.lejournaldudimanche.fr/>) |
| www.msnbc.com | 403 | [open](<https://www.msnbc.com/>) |
| www.observer.fr | ConnectionError | [open](<https://www.observer.fr/>) |
| www.reuters.com | 401 | [open](<https://www.reuters.com/>) |
| www.sohu.com | 403 | [open](<https://www.sohu.com/>) |
| www.takungpao.com.hk | 502 | [open](<https://www.takungpao.com.hk/>) |
| www.tf1.fr | 501 | [open](<https://www.tf1.fr/>) |
| www.wenweipo.com | 502 | [open](<https://www.wenweipo.com/>) |

The optional State Media Monitor record initially timed out. A subsequent request succeeded and the record explicitly specified CC BY 4.0. No access challenge was bypassed. See the manifest for acquisition times, hashes and sizes.

## 8. References absent from the milestone bibliography

These sources supply scores or classification decisions. The linked [claim ledger](evidence.csv) is the detailed register for individual mastheads, directory links and publisher statements. Each claim has an access date. Web sources below were accessed 21 December 2026.

- Yang, Kai-Cheng, Pranav Goel, Alexi Quintana-Mathé, Luke Horgan, Stefan D. McCabe, Nir Grinberg, Kenneth Joseph and David Lazer (2025). [DomainDemo: a dataset of domain-sharing activities among different demographic groups on Twitter](https://doi.org/10.1038/s41597-025-05604-6). *Scientific Data* 12, 1251. [LazerLab source metadata](https://github.com/LazerLab/DomainDemo/blob/43e7165f8047ab57fe13ec6079b8d2559c30f8e6/data/existing_labels/README.md). The derived audience file is CC BY 4.0 per the supplied task metadata. Independently reconfirm that licence before publication. The historical AllSides data trace to [Harvard Dataverse](https://doi.org/10.7910/DVN/QAN5VX) per LazerLab.
- Media Bias/Fact Check (n.d.). [Methodology](https://mediabiasfactcheck.com/methodology/). *Media Bias/Fact Check*. Numeric input comes exclusively from the mbfc_score column of [the pinned LazerLab compilation](<https://raw.githubusercontent.com/LazerLab/DomainDemo/43e7165f8047ab57fe13ec6079b8d2559c30f8e6/data/existing_labels/partisan_bias_scores.csv>). Individual profiles supplied identity and ownership information only. No blanket licence assumed for this compilation.
- Dragomir, Marius (2026). [State Media Monitor Global Dataset 2026](https://doi.org/10.5281/zenodo.23863495), version 2026.1. Media and Journalism Research Center. Zenodo. CC BY 4.0. Used class_2026, entity and main_assets, with manual brand matches.
- Freedom House (2022). [Taiwan](<https://freedomhouse.org/country/taiwan/beijings-global-media-influence/2022>). *Beijing’s Global Media Influence*. Freedom House. China Times coverage.
- Radio Free Asia. [China Merges Two Communist Party-Backed Newspapers in Hong Kong](<https://www.rfa.org/english/news/china/merges-02022016111235.html>). Hong Kong coverage of Ta Kung Pao and Wen Wei Po.
- Office français de protection des réfugiés et apatrides. [Chine, actions du gouvernement chinois contre les mouvements Falun Gong et CAG](<https://www.ofpra.gouv.fr/sites/default/files/ofpra_flora/2002_chn_falungong_almightygod.pdf#page=3>). Media discussion of The Epoch Times and NTD.
- China Media Project. [One Election, Two Reactions](<https://chinamediaproject.org/2024/01/23/one-election-two-reactions/>). Ownership description for Guancha. See also the [CMP central list](<https://chinamediaproject.org/the_ccp_dictionary/mainstream/>) and [Niven and Kao (2020)](<https://aclanthology.org/2020.nlp4if-1.2.pdf#page=1>), already cited in the report.

## 9. Decisions, limits and departures

- Only a current AllSides profile can supply a live value. None was available, so every eligible non-French directional or center label uses MBFC. Confidence measures agreement or French uncertainty under the specified rules. It does not measure domain-match quality.
- The Chinese text resolves the CMP translation conflict provisionally. Beijing Daily alone uses local_party. Caixin, Guancha, Sina, Sohu, NetEase and Tencent News use mainland_other. The latter category records a lack of demonstrated qualifying ownership, not proof of independence.
- SMM SC and CaPu map to state_controlled, including publicly owned entities whose editorial line it describes as controlled. ISF and ISFM support public_service. These are proxies for editorial safeguards where the underlying statute was not checked. IP alone does not establish funding. BBC has separate charter evidence. Group-to-title transfers, especially USAGM, are provisional. A commercial or nonprofit publisher supports none when no contrary evidence surfaced. Unknown is used when control could not be established either way.
- Languages list editions documented or observed during this pass, not an exhaustive inventory. Some classifications rely on directory link text, title language or parent profiles. An edition in another language can change eligibility. Check whether the sampled pages are news before treating a whole domain as one outlet. We did not infer opposition from censorship or government funding alone.
- One country is intentionally blank for news. No unsupported current rating, canonical profile slug or ownership was imputed. The raw scores file uses a blank source_domain for French rows because the source has names only. The first matched sibling supplies a missing rating, while audience values stay exact to avoid inventing audience behavior.
- The optional SMM input is a 649-entity dataset. Its profile classifications were transcribed as evidence. Institutional smoke rows use the type-only exception. The ledger quotes rendered text or a field from the linked table, with whitespace normalized. A citation for unknown identifies what was inspected, not evidence of absence.
- This review is a snapshot. Renew the evidence and recompute the counts after annotations change. The report and its bibliography have not been edited.
