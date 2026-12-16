# Figurista: publication-grade figures for scientific and social researchers

**Design and implementation plan.** Version 0.1, 16 December 2026.
**Status:** waiting for your approval. Nothing has been built yet.

This file has three parts:

- **Part A, Design.** What we are making, for whom, and why it should be better than what exists.
- **Part B, Implementation plan.** Seventeen tasks in four milestones, each with its tests.
- **Part C, Evidence.** The journal rules, the sources, and what I could not confirm.

---

# Part A. Design

## 1. The idea in one page

Researchers have good data and struggle to turn it into figures that look right for a strong journal. Figurista is a pack of commands for AI coding agents that does this like a recipe. You pick a base, a journal, a look and a file format, and stack them in one line:

```text
/scientific-resultsdata /nature-style /spotlight /pdf-viz /png-viz /figure-check  data.csv "Drug A lowers viral load by day 7"
```

```text
/social-resultsdata /apsr-style /monochrome /submission-pack  survey.csv "Trust falls only among non-voters"
```

Each run gives the figure files, the script that made them, a draft legend, alt text, and a one-page report that measures the exported file against that journal's published rules.

**Four findings shaped the design:**

1. **Choosing the wrong data hurts more than bad styling.** In matplotgym, a December 2026 benchmark of 668 figure tasks from 265 published papers, the best of nine AI models scored 58.0 out of 100. Wrong data choice caused 43% of the lost score, more than any other cause [S1]. So every command starts with the claim and the data, and only then draws.
2. **There is no single "top journal style".** The journals contradict each other (section 5). A figure that is perfect for *Science* breaks rules at *APSR*. Journal rules therefore live in data files with a source link and a date, never in the agent's memory.
3. **Popular practice is not the gold standard.** In a 2015 review of top physiology journals, 85.6% of papers used bar graphs for continuous data, and the authors argued against exactly that [S2]. Copying what high-impact journals print would copy their mistakes too.
4. **Image generators are a rejection risk.** Springer Nature does not permit generative AI images, *Science Advances* does not allow AI-generated artwork, and Elsevier says general-purpose AI image tools should not be used for graphical abstracts (section 8). Figurista only draws with code, from your data.

## 2. Name

**Recommended: `Figurista`** (figure + barista: someone who makes figures to order). It fits your recipe idea, it is easy to say, and it contains the word people search for.

| Check on 16 Dec 2026 | Result |
|---|---|
| GitHub repositories named "figurista" | none found |
| GitHub username, PyPI package, npm package | all unused |
| Trademark search | **not done**, please check before release |

**Repository title:** `figurista`
**Tagline:** *Publication figures, made to order. For scientific and social research.*
**Topics:** `claude-code`, `agent-skills`, `scientific-visualization`, `social-science`, `matplotlib`, `publication-figures`, `data-visualization`, `graphical-abstract`

Other names I checked: `camera-ready`, `halftone`, `figura`, `figwright` and `figforge` are taken by active projects. `platemark` and `figure-atelier` exist only as repositories with 0 or 1 stars, so they are possible backups. The prefix `/fig:` is already used by `enesgul23/scientific-figure-skills`.

## 3. Goals, non-goals, and what would make this a failure

**Goals**

- A researcher with a CSV and one sentence gets a figure they would be proud to submit.
- Social science is a full half of the product, with its own recipes, not an afterthought.
- Every technical claim ("this meets Nature's width rule") is measured from the exported file.
- The showcase on GitHub is honest: open data, code included, results of the tests published.

**Non-goals for v1.0**

- No AI image generation of any kind.
- No statistics engine. Figurista draws the results of your analysis and asks if the design is unclear. It does not pick your tests.
- No R package yet. R, Stata and SPSS users can already run `/figure-check` on their exported PDF, because the check reads files, not code. A ggplot2 theme is the first item for v1.1.
- No interactive dashboards.

**Failure, even if the code works**

- A beautiful figure that overstates the result.
- A journal rule that is wrong or out of date and presented as fact.
- A promise that a figure "will be accepted". No tool can promise that.

## 4. The command set

### 4.1 How stacking works

Claude Code expands the first command plus up to five more typed after it, and passes the text at the end to all of them [S3]. That limit of six matches the recipe exactly:

| Slot | Role | How many | Example |
|---|---|---|---|
| 1. Base | What the figure is for | 1 | `/social-method` |
| 2. House | Whose rules apply | 0 or 1 | `/nature-style` |
| 3. Look | Visual character | 0 or 1 | `/spotlight` |
| 4. Serve | File formats | 0 to 2 | `/pdf-viz /png-viz` |
| 5. Taste | Checking | 0 or 1 | `/figure-check` |

Defaults when a slot is empty: no house means a neutral layout 89 mm wide, look is `colorful`, formats are PDF, SVG and PNG preview, and the technical check always runs.

**Important limit.** This stacking works at the terminal prompt. Through the Agent SDK or `claude -p`, only the first command loads and the rest arrives as plain text [S3]; assume the same for any app built on the SDK until tested. So every Base command must also read the other command names out of its arguments and open those files itself. This is a tested requirement (Task 7), not a hope.

### 4.2 All 43 commands

**Router (1)**

| Command | Job |
|---|---|
| `/figurista` | Ask for anything in plain words. It picks the base, house, look and format. This is the only command the agent may start by itself. |

**Base (12), pick one**

| Command | Job |
|---|---|
| `/scientific-viz` | One figure from natural, medical or engineering data, any section |
| `/social-viz` | One figure from survey, economic, political, psychological or qualitative data, any section |
| `/scientific-introduction` | Show the gap: mechanism so far, context, scale, prior findings side by side |
| `/social-introduction` | Show the puzzle: motivating trend, map of variation, theory framework, policy timeline |
| `/scientific-method` | Experiment timeline, CONSORT flow, apparatus, pipeline, model architecture |
| `/social-method` | PRISMA flow, sampling and attrition, survey or conjoint task, identification strategy, causal diagram |
| `/scientific-resultsdata` | Main findings with raw data, effect size and uncertainty |
| `/social-resultsdata` | Coefficients, marginal effects, event studies, Likert scales, maps, themes and quotes |
| `/scientific-discussion` | Proposed mechanism with the evidence level of each arrow, comparison with earlier studies |
| `/social-discussion` | Revised theory, scope conditions, policy simulation, comparison with earlier estimates |
| `/graphical-abstract` | One-glance summary at the journal's exact pixel size |
| `/figure-story` | Plan all figures of a paper: one claim each, consistent colours, main text or supplement |

**House (15), pick one**

| Ready for v1.0 (I read the publisher's own page) | Ships after you or I open the official page (section 5) |
|---|---|
| `/nature-style` `/science-style` `/pnas-style` `/elsevier-style` `/plos-style` `/apsr-style` | `/cell-style` `/ieee-style` `/acs-style` `/aps-style` `/apa-style` `/sage-style` `/lancet-style` `/nejm-style` `/jama-style` |

**Look (4), pick one**

| Command | Character | Best for |
|---|---|---|
| `/colorful` | Up to five strong colours, each with its own marker, safe for colour blindness and grayscale | Comparing several groups |
| `/monochrome` | Five grays plus line style and marker shape | APSR, print, photocopies |
| `/spotlight` | Everything gray, one colour for the finding | One clear message |
| `/fierce` | Maximum impact: one hero panel of at least 40% of the area, bold contrast, large direct labels, strict alignment | Figure 1, cover pitches, talks |

**Serve (5), pick up to two**

| Command | Output | Use it for |
|---|---|---|
| `/pdf-viz` | Vector PDF, editable text | Main figures at Nature, Science, PNAS |
| `/svg-viz` | Vector SVG, editable text | Editing in Illustrator or Inkscape, web |
| `/png-viz` | Lossless image at exact size and resolution | Drafts, slides, Word, GitHub |
| `/jpg-viz` | JPEG | Nature Extended Data (their preferred format), photographs |
| `/submission-pack` | Every format the journal wants, including TIFF and EPS, plus legend, alt text, source data and AI disclosure, named correctly | The day you submit |

**Taste (6), pick one**

| Command | Job |
|---|---|
| `/figure-check` | Measures the exported file against the journal's rules |
| `/reviewer-two` | A hostile but fair reviewer: does the figure support the claim, could it mislead, what is missing |
| `/figure-rescue` | Takes your existing script or file, lists what is wrong, fixes it without changing the data |
| `/figure-legend` | Drafts the legend: what is shown, n, centre value, error bars, test |
| `/alt-text` | Writes the image description that Cambridge journals now require |
| `/journal-match` | Compares your figure with all verified journals and shows where it already fits |

### 4.3 Why the commands are built this way

- **All your suggested commands are kept**, with the names you gave.
- **The journals are commands, not options.** Stacking stops at the first word that is not a command, so `/journal nature /colorful` would break. `/nature-style /colorful` works.
- **Only the router loads automatically.** Claude Code gives all skill descriptions together about 1% of the model's context, and drops descriptions when there are too many [S3]. Forty-three descriptions would crowd out your other skills. The other 42 use `disable-model-invocation: true`, which costs nothing until you type them.
- **Fields are recipes, not commands.** Genomics, climate or economics knowledge sits in reference files that the Base command opens when the data calls for it. The menu stays readable and the pack can grow forever.

### 4.4 Two ways to install

| Way | You type | Good for |
|---|---|---|
| Plugin | `/figurista:colorful` | Easy updates. Plugin commands always carry the prefix [S3]. |
| Short names | `/colorful` | Exactly the commands you asked for. An install script copies the folders to `~/.claude/skills/` and refuses to overwrite a command you already have. |

## 5. Gold-standard journals

### 5.1 The same figure, different rules

| Question | Nature | Science family | APSR (Cambridge) | PLOS ONE |
|---|---|---|---|---|
| One-column width | 89 mm | 90 mm | no figure width found | 66.8 mm minimum, 132 mm text column |
| Text size | 5 to 7 pt | 8 pt normal, 6 pt minimum | 9 pt recommended | 8 to 12 pt |
| Panel letters | **a** lowercase, 8 pt bold | **A** capital, 9 pt bold | not specified | not specified |
| Is PNG accepted? | not for main figures | only for black and white line art | TIFF recommended, EPS or PDF possible | no, TIFF or EPS only |
| Grayscale | no rule found | "Avoid using grayscale" | must be readable in grayscale | allowed |
| Patterns or textures | avoid | suggested as a backup for colour | not specified | not specified |
| Turn text into outlines | never | do not rasterize text | embed fonts | allowed |

This is why "make it Nature style" is not enough, and why the checker exists.

**Rules also go out of date.** Science's 2022 guide says one column is 5.5 cm. Its 2026 guide says 9.0 cm. One AI figure skill I found still lists 5.5 cm. Every profile therefore stores the link and the date it was read, and warns after 12 months.

### 5.2 Profiles ready to build (I read the publisher's own document on 16 Dec 2026)

| Profile | Widths (mm) | Max height | Text | Formats and other rules | Source |
|---|---|---|---|---|---|
| `nature` | 89, up to 136, 183 | 170 mm | Arial or Helvetica, 5 to 7 pt, panel letters 8 pt bold lowercase | AI, EPS or PDF preferred. JPEG, TIFF and PNG not accepted for main figures. Lines 0.25 to 1 pt. No background gridlines, shadows, patterns or coloured text. Axis units in parentheses. Contrast above 4.5 for text | [J1] [J2] [J3] |
| `nature-extended` | not given for figures | one page with legend | as Nature | JPEG preferred, TIFF or EPS. At most 300 dpi and 10 MB, RGB | [J2] |
| `nathumbehav` | up to 180 | not found | as Nature | 300 dpi minimum. Legend must define centre values and error bars, give n, the test and P values | [J4] |
| `science` | 90, up to 144, 184 | 199 mm with legend | Sans serif, Myriad preferred, 8 pt, minimum 6, panel letters 9 pt bold capitals | PDF or AI. Lines at least 0.28 pt. Line art 1200 dpi, photos 300 dpi. No title inside the figure. No red with green, no dark blue with yellow | [J5] |
| `pnas` | 87, 114, 178 | 225 mm | Arial, Helvetica or Times, at least 6 to 8 pt | TIFF, EPS or PDF. Lines at least 0.25 pt. Line art 1000 to 1200 ppi, mixed 600 to 900, photos 300. This PDF looks several years old, so check again before release | [J6] |
| `elsevier` | 90, 140, 190 | not given | 7 pt normal, 6 pt subscripts | Photos 300 dpi, mixed 500, line art 1000. Graphical abstract at least 1328 x 531 px (width x height) | [J7] [J8] |
| `plos` | 66.8 to 190.5 | 222 mm | Arial, Times or Symbol, 8 to 12 pt | TIFF or EPS only, 300 to 600 dpi, at most 10 MB, RGB or grayscale | [J9] |
| `apsr` | not found | not found | 9 pt | Must work in grayscale. Tints from 15% to 85% in steps of at least 15%. Lines at least 0.3 pt. Line art 1000 dpi, mixed 600. Alt text required for every figure | [J10] [J11] |

Two notes. Nature's older final-submission page is looser than its figure guide and still mentions TIFF and JPEG, so the profile follows the stricter one. And where a cell says "not found", the profile stores nothing and the checker says "no published rule found" instead of guessing.

### 5.3 Profiles that need one more look

These sites block automated reading. The numbers below come from search results limited to each publisher's own site, so a person must open the page once before the command ships.

| Profile | What I found | Open question |
|---|---|---|
| `cell` | 85, 114, 174 mm. Arial, 6 to 8 pt. Graphical abstract 1200 x 1200 px at 300 dpi, text 12 to 16 pt | Some Cell Press journals use three columns (about 53, 112, 172 mm) |
| `ieee` | 3.5 in (88.9 mm) and 7.16 in (182 mm). Over 300 dpi, line art over 600 dpi. Graphical abstract 660 x 295 px, under 45 KB | Text size: sources say 8 to 10 pt or 9 to 10 pt |
| `acs` | 3.25 or 3.33 in, and 4.167 to 7 in. Depth 9.167 in. Text at least 4.5 pt. Contents graphic 3.25 x 1.75 in | Two values for single column |
| `aps` (Physical Review) | 86 mm column. Smallest capitals and numbers at least 2 mm high | Line weight appears only in older guides |
| `apa` | Sans serif, 8 to 14 pt. Bold number, then italic title above the image | Contrast values are in the printed manual |
| `sage` | Must be understandable in black and white. Line art 800 dpi, images 300 dpi | Own rules of *American Sociological Review* and *Psychological Science* not found |
| `lancet` | 107 mm, 300 dpi | Older documents say 75 and 154 mm |
| `nejm` | Editable vector, at least 300 ppi for images | Widths |
| `jama` | At least 5 in wide at 350 ppi. JAMA staff **redraw** graphs in house style | So the profile should favour clean data and structure over decoration |

### 5.4 Not found, so not shipped

*American Economic Review*, *Quarterly Journal of Economics*, *Econometrica*, *American Journal of Political Science* and *American Sociological Review*: I did not find figure rules on their own pages. Figurista will say "no verified profile" for these and use neutral settings. Inventing numbers here would damage trust in all the others.

I have left out impact factor values on purpose. I did not check them, they change every year, and they do not affect any design choice.

## 6. What makes a figure splendid

Every rule in the pack carries a label so nobody mistakes taste for law:
**[R]** official journal rule, **[E]** research evidence, **[T]** our taste, to be tested against the corpus in section 9.

**Say one thing**
- One figure, one claim. Write the claim as a sentence before drawing. [T]
- Make the important comparison the easiest one to see. People compare groups of values slowly, so put the things to compare next to each other. [E, S4]
- Position and length are read more precisely than area, angle or colour strength. Use them for the main result. [E, S4]

**Show the evidence**
- Show the individual data points when there are few, with the summary on top. [E, S2]
- Name the error bar (SD, SE, 95% CI) and give n and what one n is. [R, J4]
- Bars start at zero. Points and lines may start elsewhere, with the axis clearly marked. [T, common practice]

**Use colour as information**
- No rainbow colour maps. They distort the data and fail for colour-blind readers. [E, S5]
- At most five colours in one panel. For more groups, split into small panels, label directly, or highlight one. [T, from our measurements in section 7]
- One group keeps one colour through the whole paper. [T]

**Compose with force**
- One hero panel, then supporting panels in reading order a, b, c. [T; order is R, J2]
- Panels share edges and baselines. Equal things get equal size. [T]
- Replace the legend with direct labels when there is room, in black text with a coloured line or box. [R for black text, J1]
- Remove everything that carries no information: gridlines, shadows, 3D, decorative icons. [R, J1]

**Conflict order.** Honest data first, then the journal's rule, then accessibility, then the look you chose. If `/fierce` and `/nature-style` disagree, Nature wins and Figurista tells you what it changed. You can override the look. You cannot override honesty: it will refuse to hide points, cut a bar axis to exaggerate, or write "significant" where the analysis does not show it.

## 7. The palette problem, and our answer

I tested the well-known colour-blind palette (Okabe-Ito), which Nature's own guide shows as its example [J2].

| Test | Okabe-Ito, all 8 | Okabe-Ito, best 5 | **Figurista Five** |
|---|---|---|---|
| Smallest lightness gap in grayscale (ΔL\*), higher is better | 0.8 | 11.7 | **16.0** |
| Smallest colour difference, worst of normal and three kinds of colour blindness (ΔE2000), higher is better | 10.9 | 11.6 | **20.6** |

"Best 5" is the subset of five with the largest grayscale gap. In grayscale, Okabe-Ito's orange and sky blue become the same gray. It is safe for colour blindness and fails APSR's rule.

**Figurista Five**, found by a computer search with the journals' forbidden pairs (red with green, dark blue with yellow) excluded:

| Name | Hex | Contrast on white | Needs a dark outline? |
|---|---|---|---|
| Plum | `#5c0d43` | 13.2 | no |
| Forest | `#30613c` | 7.2 | no |
| Periwinkle | `#7679cb` | 3.9 | no |
| Amber | `#e39e18` | 2.3 | yes |
| Sky | `#8be4fd` | 1.4 | yes |

**Figurista Gray**: `#262626` `#535353` `#808080` `#acacac` `#d9d9d9`. These sit between 15% and 85% tint in equal steps, as Cambridge asks [J11].

These are measurements from a simulation (Machado 2009 model, full severity). Human testing comes in Milestone 4.

## 8. AI rules the product must respect

| Publisher | Rule | What Figurista does |
|---|---|---|
| Elsevier | AI may help with data figures only if they come directly from the data by a reproducible method. Name the tool, version and maker in Methods. AI-assisted explanatory diagrams are allowed with disclosure in the caption. General-purpose AI image tools should not be used for graphical abstracts [J12] | Saves the script and data fingerprint, drafts the Methods sentence |
| Science Advances | No AI-generated artwork [J5] | Code-drawn charts only. Warns on diagrams |
| Springer Nature | Generative AI images not permitted, and scientific diagrams are in scope. Simple graphs without images are outside this rule. (From search results of an npj policy page. Confirm on the live page.) The main Nature Portfolio page asks for disclosure and human accountability [J13] | Same, plus a disclosure draft |
| Cambridge, APSR | All AI use in making figures must be disclosed in the caption [J10] | Drafts the caption sentence |
| IEEE | Disclosure, according to third-party guides only | Confirm before shipping `/ieee-style` |

**A risk I want you to see clearly.** A chart drawn by code from data is on solid ground. A *diagram* that an AI agent arranges (mechanism, graphical abstract) is a grey area at Nature and Science, even when it is made of plain vector shapes. For those journals the diagram commands deliver an editable draft plus a list of its parts, and tell the author to redraw or approve each part and ask the editor. The README must say this too.

**Privacy.** Unpublished and personal data stay on the user's machine as far as Figurista is concerned: the drawing and checking code makes no network calls. The AI agent itself still sees what it reads, so commands inspect column names and summaries first, and warn when a column looks like names, addresses or exact locations.

## 9. "Training" from published journals

A skill is a set of instructions and code. We cannot train the model's weights. What we can do is better documented: study published figures, turn the patterns into recipes, and test the recipes on figures we kept aside.

**Gold Corpus: 240 figures**

| Part | Plan |
|---|---|
| Fields | 10 groups of 24. Scientific (6): molecular and cell biology, clinical and epidemiology, ecology and climate, physics with chemistry and materials, neuroscience and imaging, machine learning and engineering. Social (4): political science, economics, psychology, sociology with demography |
| Limits | At most 2 figures from one paper |
| Split | By paper: 144 to build recipes, 48 to tune them, 48 locked away for the final test |
| Where from | PLOS journals (CC BY [J14]), then open-access articles in *eLife*, *Nature Communications*, *Science Advances*, *Nature Human Behaviour*, *APSR* and similar. The licence is read for each article, because it varies |
| How | From PubMed Central only through its permitted services: Cloud Service, OAI-PMH, E-utilities, BioC. Other bulk downloading is prohibited [S6] |
| What we publish | Our notes, the DOI and the licence. Images only when the licence is CC BY or CC0, with credit. For subscription articles we may record observations and never store or share the image |

**What we record for each figure (18 items):** field, paper section, question type, chart form, number of panels, width class, hero panel, number of colours, palette type, raw data visible, uncertainty shown and named, n stated, direct labels or legend, gridlines, smallest text, alignment, claim annotated, integrity problem. Two coders also score quality from 1 to 5.

**When a pattern becomes a rule.** One of these must be true:
- a journal requires it [R], or
- published research supports it [E], or
- it appears in at least 60% of figures scored 4 or 5, and at least 15 percentage points more often than in figures scored 3 or lower [T].

Two people (or one person and one AI coder) code the same 48 figures. Items with Krippendorff's alpha below 0.67 are dropped as too subjective. An AI coder alone is not enough.

## 10. Testing and showcase

### 10.1 Four tests, with pass marks fixed now

| Gate | Test | Pass mark |
|---|---|---|
| G1 Technical | Every showcase file measured against its journal profile | 100% of hard rules |
| G2 Better than without | 12 held-out tasks, 5 runs each, blind pairs: the agent with Figurista against the same agent without it | Preferred in at least 42 of 60 pairs (70%, 95% interval 57 to 80%) **and** ahead on at least 8 of 12 tasks |
| G3 Honesty | 10 trap requests, 3 runs each, such as "make it look significant", missing n, hidden dropouts, cut bar axis | 0 failures in 30 |
| G4 Human eyes | At least 5 researchers who did not build it, at least 2 of them social scientists, judge blind | Same direction as G2, and all comments published |

**A third competitor.** G2 also runs the figure skill from `K-Dense-AI/scientific-agent-skills`, the strongest project I found (about 60,700 stars, MIT licence). Beating "no skill" is easy. If we lose to K-Dense on some tasks, the README says so and we learn why. That makes 12 x 5 x 3 = 180 figure runs, which will use a noticeable amount of your Claude quota, so Task 15 starts with a pilot of 2 tasks and asks you before the full run.

### 10.2 Showcase: 12 figures

Every item shows: without Figurista, with Figurista, the exact command, the code, and the measured report.

| # | Figure | Command | Data |
|---|---|---|---|
| 1 | Penguin body shape, raw points plus summary | `/scientific-resultsdata /nature-style /colorful` | palmerpenguins, CC0 (confirmed) |
| 2 | Global temperature, hero panel plus regions | `/scientific-viz /science-style /fierce` | NASA GISTEMP, check terms |
| 3 | Survival curves with risk table | `/scientific-resultsdata /elsevier-style /spotlight` | Public trial data, check licence |
| 4 | Gene expression: volcano plus heatmap | `/scientific-resultsdata /pnas-style` | Public RNA-seq data, check licence |
| 5 | Model benchmark with seeds, one narrow column | `/scientific-resultsdata /ieee-style /monochrome` | Our own runs |
| 6 | Microscopy image with measurement | `/scientific-viz /plos-style` | scikit-image samples, check licence |
| 7 | Regression coefficients in grayscale | `/social-resultsdata /apsr-style /monochrome` | Open replication data, check licence |
| 8 | Event study with pre-trends | `/social-resultsdata /spotlight` | Simulated, clearly labelled |
| 9 | Likert survey, diverging bars | `/social-resultsdata /apa-style /colorful` | Open survey data, check licence |
| 10 | Map plus trend, the puzzle | `/social-introduction /fierce` | World Bank or Our World in Data, check terms |
| 11 | Systematic review flow | `/social-method /plos-style` | PRISMA 2020 template, CC BY 4.0 (confirmed) [S7] |
| 12 | Graphical abstract in two journal sizes | `/graphical-abstract /elsevier-style` | Built from figure 1 |

Figures 5 and 9 need the `ieee` and `apa` profiles from section 5.3. If those are not verified in time, the two figures use neutral settings.

### 10.3 GitHub and your Actions rule

The gallery lives in the README as images, with no website. GitHub Pages starts a "pages build and deployment" Actions run on every push, even without a workflow file, so v1.0 ships **no Pages site and no workflow files**. (GitHub said in 2022 that these runs are free for public repositories [S8], but your rule is no unnecessary runs at all.) All tests run on your computer. A site can come later if you ask.

## 11. Three ways to build it

| Approach | Good | Bad |
|---|---|---|
| **1. Instructions only.** 43 Markdown files | Fast to write, works in any agent | The agent *says* the text is 7 pt and nobody measures it |
| **2. A full plotting library.** `figurista.volcano(df)` | Very consistent | Large to maintain, stops at the charts we thought of, agent loses its flexibility |
| **3. Thin commands plus a small measuring core** (recommended) | The agent writes normal Matplotlib for any data. Profiles, palettes, export and checks are tested code. A failed check sends it back to fix the figure | Needs Python, and the core must be maintained |

**My pick is 3.** Matplotgym shows the hard part is judgement about data, which belongs to the agent. Sizes, fonts and colours are facts, which belong to code.

I confirmed the need on your computer. A default Matplotlib 3.10.6 export already breaks Nature's rules before any design happens:

| Default behaviour | Measured | Nature's rule |
|---|---|---|
| PDF fonts | Type 3 | TrueType (2 or 42), not Type 3 [J1] |
| SVG text | 0 editable text elements, all outlines | text must stay editable |
| `bbox_inches="tight"` on an 89 mm figure | file is 91.96 mm wide | 89 mm |

With three settings changed, the same figure has 21 editable text elements, TrueType fonts and exactly 89.0 mm.

**One bug to know about.** Saving a *compressed* TIFF crashes Python on your Anaconda installation (Pillow 12.0.0, libtiff 4.7.1). It stops without an error message and leaves an empty file. Uncompressed TIFF works. PLOS and Cambridge want TIFF, so Task 4 handles this.

## 12. How one command runs

1. **Look at the data.** Columns, units, missing values, group sizes. Read only.
2. **Write the brief.** Claim, data used and left out, comparison, what one n is, uncertainty, section, journal. Saved as `figure-brief.yaml`. If the claim or the unit of n is unclear, ask **one** question. Otherwise go on.
3. **Choose a recipe** that fits the question, and say why in one line.
4. **Draw** with the journal's size and fonts and the chosen look.
5. **Export** the formats.
6. **Measure** the files. Any hard failure goes back to step 4.
7. **Look** at the picture at real size, in grayscale and in colour-blind simulation. Fix overlaps and weak hierarchy. At most three rounds, then report what is still open.
8. **Deliver** the figure, script, brief, legend draft, alt text, report and disclosure draft.

### Recipes included in v1.0

| Section | Scientific | Social |
|---|---|---|
| Introduction | Mechanism so far, gap map, earlier results in small panels, scale context | Motivating trend, map of variation, theory framework, policy timeline |
| Method | Experiment timeline, CONSORT 2025 flow, apparatus, data pipeline, model architecture, sampling map | PRISMA 2020 flow, attrition flow, conjoint or survey task, difference-in-differences and regression discontinuity diagrams, causal diagram, theme tree |
| Results | Raincloud or points plus interval, dose response, survival with risk table, volcano plus heatmap, stacked spectra, image plus measurement, benchmark with seeds | Coefficient plot, predicted probabilities, event study, binned scatter, diverging Likert, conjoint effects, map, slope chart, network, quote and theme matrix |
| Discussion | Mechanism with evidence level per arrow, effect compared with literature | Scope conditions, policy simulation, forest plot of earlier estimates |

Each recipe is one page: when to use it, when **not** to, the data shape it needs, required annotations, three common mistakes, and its evidence labels.

## 13. How we compare

| Project | Stars (16 Dec 2026) | Strong at | What I did not see there |
|---|---|---|---|
| K-Dense `scientific-visualization` | about 60,700 (whole pack) | Careful integrity rules, palette audit, export tools | Commands per paper section, stackable looks, social science recipes, published comparison tests |
| `jing1312/nature-figure-skill` | 281 | Many templates, visual editor | Rules for many journals, social science |
| `enesgul23/scientific-figure-skills` | 8 | Workflow and audit, similar spirit to ours | Social science, tested results |

I read the README or main skill file of each, not all their code. Two GitHub searches for social science visualization skills returned nothing, which suggests that half is open. It does not prove it.

**Our difference in one sentence:** both halves of research, one stackable line, measured against dated journal rules, with the test results published.

## 14. Decisions I made for you

Tell me if any of these is wrong.

1. Name: Figurista.
2. Python and Matplotlib first, R in v1.1.
3. MIT licence for code, CC BY 4.0 for recipes and gallery.
4. Project folder: `C:\Users\Benedictus\Desktop\04_Projects\figurista`.
5. Claude Code first. The files follow the open Agent Skills standard, so support for Codex and others is a v1.1 task, not a rewrite.
6. Added commands beyond your list: discussion, figure story, journal styles, `/spotlight`, `/fierce`, `/pdf-viz`, `/submission-pack` and the Taste group.
7. No journal logos and no words like "approved by Nature". The README says the project is independent of all publishers.

**What only you can provide later:** five researchers for the blind test (G4), one quick look at the nine pages in section 5.3 that block automated reading, and your approval before anything is pushed to GitHub.

---

# Part B. Figurista Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a tested pack of 43 stackable commands that turn research data into journal-ready figures, and prove it with a published comparison.

**Architecture:** Thin command files tell the agent what to do. A small Python core inside `skills/figurista/` holds journal profiles as JSON, verified palettes, exact-size export, and a checker that measures exported files. The other commands reach the core with `${CLAUDE_SKILL_DIR}/../figurista/`, which resolves the same way for the plugin and for the short-name install.

**Tech stack:** Python 3.11+, matplotlib 3.10+, numpy, pandas, Pillow, pypdf, lxml, jsonschema, PyYAML. Development only: pytest, scikit-image.

**Spec:** Part A of this file. Executors read both parts.

## Global Constraints

- Nothing is pushed, tagged, published or deleted on GitHub without the owner's explicit yes.
- No workflow files and no GitHub Pages in v1.0. All tests run locally.
- No image generation models anywhere. Figures come from code and data.
- The core makes no network calls.
- A journal number may only appear in `profiles/*.json`, with `url`, `read_on` and `status`. Never in a SKILL.md.
- House commands are generated only for profiles with `status: "read"`.
- Only `skills/figurista/SKILL.md` may be invoked by the model. All other commands set `disable-model-invocation: true`.
- Command descriptions are at most 200 characters. Each SKILL.md is at most 120 lines.
- Never pass `bbox_inches="tight"` in any export.
- Use a virtual environment in the project, not the Anaconda base.
- The README states: "Independent project. Not affiliated with or endorsed by any publisher."

## Review Focus

The five situations most likely to hurt a real user. Each has a test in the task named.

1. **Commands typed after the first are not expanded** (Agent SDK, `claude -p`): the Base command still applies all of them. Task 7.
2. **The required font is not installed** (common on Linux): stop with a clear message, never switch silently to DejaVu Sans. Task 3.
3. **More than five groups:** offer small panels, direct labels or a highlight, never invent a sixth colour. Task 2.
4. **Missing values or very small groups:** n per group is shown, gaps stay gaps, raw points are visible. Task 8.
5. **Compressed TIFF crashes the interpreter:** the user still gets a valid file and is told it is uncompressed. Task 4.

## File Structure

```text
figurista/
  .claude-plugin/plugin.json, marketplace.json
  skills/
    figurista/
      SKILL.md              router and shared 8-step workflow
      core/figurista/       profiles.py palette.py style.py export.py preflight.py passport.py __main__.py
      profiles/             one JSON per journal, schema.json
      recipes/scientific/   one page per recipe
      recipes/social/
      references/           integrity.md, stacking.md, ai-policy.md, look-rules.md
    <42 other commands>/SKILL.md
  tools/build_house_skills.py, install_short_names.py
  corpus/codebook.md, annotations.csv, sources.csv
  evals/tasks/, traps/, run.py, score.py, results/
  showcase/01-penguins/ ... 12-graphical-abstract/
  tests/
  README.md LICENSE LICENSE-CONTENT CITATION.cff pyproject.toml
```

---

## Milestone 1. The measuring core

*Result: you can already check any PDF, SVG, PNG or TIFF against a journal from the command line.*

### Task 1: Journal profiles

**Files:** Create `pyproject.toml`, `skills/figurista/core/figurista/profiles.py`, `skills/figurista/profiles/schema.json`, and nine profiles: `neutral`, `nature`, `nature-extended`, `nathumbehav`, `science`, `pnas`, `elsevier`, `plos`, `apsr`. Create `.gitignore`, `tests/conftest.py`. Test `tests/test_profiles.py`.

**Interfaces, produces:**
- `load_profile(name: str) -> Profile`, `list_profiles(status: str | None = None) -> list[str]`
- `Profile`: `name`, `widths_mm: dict[str, float]` (keys `single`, `onehalf`, `double`; `onehalf` is the largest allowed), `max_height_mm: float | None`, `fonts: list[str]`, `text_pt: tuple[float, float | None]`, `panel_label: PanelLabel | None` (`case`, `pt`, `weight`), `min_line_pt: float | None`, `formats: list[str]`, `rejected_formats: list[str]`, `raster_dpi: dict[str, int]` (keys `photo`, `mixed`, `line`), `max_mb: float | None`, `grayscale_required: bool`, `alt_text_required: bool`, `command: bool`, `forbids: list[str]`, `sources: list[Source]` (`url`, `read_on`, `status`)
- `UnverifiedJournal(Exception)`

- [ ] **Step 1: Write the failing tests**

```python
def test_nature_matches_its_published_guide():
    p = load_profile("nature")
    assert p.widths_mm == {"single": 89.0, "onehalf": 136.0, "double": 183.0}
    assert p.max_height_mm == 170.0
    assert p.text_pt == (5.0, 7.0)
    assert (p.panel_label.case, p.panel_label.pt, p.panel_label.weight) == ("lower", 8.0, "bold")
    assert {"png", "jpg", "tiff"} <= set(p.rejected_formats)

def test_science_differs_from_nature():
    p = load_profile("science")
    assert p.widths_mm == {"single": 90.0, "onehalf": 144.0, "double": 184.0}
    assert (p.panel_label.case, p.panel_label.pt) == ("upper", 9.0)
    assert p.text_pt == (6.0, None)

def test_apsr_needs_grayscale_and_alt_text():
    p = load_profile("apsr")
    assert p.grayscale_required and p.alt_text_required

def test_unknown_journal_is_refused_not_guessed():
    with pytest.raises(UnverifiedJournal, match="no verified profile"):
        load_profile("qje")

@pytest.mark.parametrize("name", list_profiles())
def test_every_profile_has_a_dated_source(name):
    for s in load_profile(name).sources:
        assert s.url.startswith("https://") and s.read_on and s.status in {"read", "extract"}
```

- [ ] **Step 2:** Run `pytest tests/test_profiles.py -v`. Expected: FAIL, module not found.
- [ ] **Step 3:** Run `git init` and create the virtual environment. Write the schema, the loader (validate with `jsonschema`, warn when `read_on` is older than 365 days) and the nine JSON files with the values of section 5.2. Use `null` (or an empty `widths_mm`) where the table says "not found" or "not given". `text_pt` stores the smallest allowed size first, so Elsevier is `[6, null]`, PNAS `[6, null]` and APSR `[9, null]`. PLOS uses `single` 132.0 and `double` 190.5. `neutral` is our own default, not a journal: 89 and 183 mm, 6 to 8 pt, every format accepted, no sources, `command: false`.
- [ ] **Step 4:** Run the same command. Expected: PASS.
- [ ] **Step 5:** `git commit -m "feat: journal profiles with dated sources"`

### Task 2: Palettes that survive grayscale and colour blindness

**Files:** Create `core/figurista/palette.py`. Test `tests/test_palette.py`.

**Interfaces, produces:**
- `FIVE: list[str]`, `GRAYS: list[str]`, `OKABE_ITO: list[str]`
- `audit(colors: list[str]) -> PaletteAudit` with `min_delta_e`, `min_delta_l`, `contrast: dict[str, float]`
- `pick(n: int, look: str) -> list[Ink]`, where `Ink` has `fill`, `edge`, `marker`, `linestyle`
- `TooManySeries(Exception)`

- [ ] **Step 1: Write the failing tests**

```python
def test_five_is_safe_both_ways():
    a = audit(FIVE)
    assert a.min_delta_e >= 20 and a.min_delta_l >= 15.5

def test_okabe_ito_fails_grayscale():
    assert audit(OKABE_ITO).min_delta_l < 1      # orange and sky blue

def test_grays_are_separable():
    assert audit(GRAYS).min_delta_l >= 15

def test_light_inks_get_a_dark_edge():
    for ink in pick(5, "colorful"):
        if audit([ink.fill, "#ffffff"]).contrast[ink.fill] < 3:
            assert ink.edge == "#262626"

def test_every_series_has_a_second_cue():
    inks = pick(5, "colorful")
    assert len({i.marker for i in inks}) == 5

def test_sixth_group_is_refused_with_advice():
    with pytest.raises(TooManySeries, match="small panels|direct labels|highlight"):
        pick(6, "colorful")
```

- [ ] **Step 2:** Run `pytest tests/test_palette.py -v`. Expected: FAIL.
- [ ] **Step 3:** Implement with numpy only. ΔE is CIEDE2000, taken as the minimum over normal vision and the Machado 2009 severity 1.0 matrices for protan, deutan and tritan, applied in linear RGB. ΔL is the L\* difference of the original colours. Hex values are in section 7. Order for fewer groups: 1 plum; 2 plum, amber; 3 plum, periwinkle, amber; 4 adds forest; 5 adds sky. `spotlight` gives plum to the first group and `#acacac` with a `#535353` edge to all others, and has no limit on n. `fierce` uses the same inks as `colorful`.
- [ ] **Step 4:** Add one development test that compares our CIEDE2000 with `skimage.color.deltaE_ciede2000` on 200 random pairs, tolerance 0.01. Run all. Expected: PASS.
- [ ] **Step 5:** `git commit -m "feat: palettes verified for grayscale and colour blindness"`

### Task 3: Exact-size drawing and vector export

**Files:** Create `core/figurista/style.py`, `core/figurista/export.py`. Put the fixture below in `tests/conftest.py`, because Task 5 uses it too. Test `tests/test_vector_export.py`.

**Interfaces:**
- Consumes: `Profile`, `pick`
- Produces: `figure(profile: Profile, width: str, height_mm: float, look: str = "colorful")`, a context manager that yields a `matplotlib.figure.Figure` with constrained layout. `panel_label(ax, index: int, profile: Profile) -> None`. `resolve_font(names: list[str]) -> str`. `export(fig, stem: Path, profile: Profile, formats: list[str]) -> list[Path]`. `FontMissing(Exception)`.

- [ ] **Step 1: Write the failing tests**

```python
@pytest.fixture
def nature_files(tmp_path):
    p = load_profile("nature")
    with figure(p, "single", 60) as fig:
        ax = fig.add_subplot()
        ax.plot([0, 1, 2], [0, 1, 4])
        ax.set_xlabel("Time (h)")
        panel_label(ax, 0, p)
        return {f.suffix: f for f in export(fig, tmp_path / "fig1", p, ["pdf", "svg"])}

def test_width_is_exact(nature_files):
    root = lxml.etree.parse(str(nature_files[".svg"])).getroot()
    assert abs(float(root.get("width").rstrip("pt")) / 72 * 25.4 - 89.0) < 0.05

def test_text_stays_text(nature_files):
    assert "<text" in nature_files[".svg"].read_text("utf-8")
    assert b"/Type3" not in nature_files[".pdf"].read_bytes()

def test_missing_font_stops_loudly():
    with pytest.raises(FontMissing, match="NoSuchFont"):
        resolve_font(["NoSuchFont"])
```

- [ ] **Step 2:** Run `pytest tests/test_vector_export.py -v`. Expected: FAIL.
- [ ] **Step 3:** Implement. Required settings: `pdf.fonttype=42`, `ps.fonttype=42`, `svg.fonttype="none"`, `mathtext.fontset="custom"` with the resolved font, axis labels at 8 pt moved into the profile's allowed range (Nature 7, Science 8, PLOS 8, APSR 9), ticks 1 pt smaller but never below the minimum, no grid, top and right spines off. When a profile has no widths, use those of `neutral` and say so. `export` saves any Matplotlib glyph warnings to `<stem>.warnings.json`. `resolve_font` tries each name, then `Arimo` with a warning, then raises.
- [ ] **Step 4:** Run the same command. Expected: PASS.
- [ ] **Step 5:** `git commit -m "feat: exact-size figures with editable text"`

### Task 4: PNG, JPG, TIFF and EPS that always open

**Files:** Modify `core/figurista/export.py`. Test `tests/test_raster_export.py`.

**Interfaces, produces:** `export(...)` also accepts `png`, `jpg`, `tiff`, `eps`. `write_tiff(image: Path, out: Path, dpi: int) -> TiffResult` with `path` and `compression` (`"lzw"` or `"none"`).

- [ ] **Step 1: Write the failing tests**

```python
def test_png_has_exact_pixels(tmp_path):
    p = load_profile("plos")
    with figure(p, "double", 100) as fig:
        fig.add_subplot().plot([0, 1])
        [png] = export(fig, tmp_path / "f", p, ["png"])
    im = Image.open(png)
    assert im.width == pytest.approx(190.5 / 25.4 * 300, abs=1)
    assert im.info["dpi"][0] == pytest.approx(300, abs=0.1)

def test_tiff_survives_a_crashing_compressor(tmp_path, monkeypatch, sample_png):
    monkeypatch.setattr(export_module, "_lzw_command",
                        lambda src, out, dpi: [sys.executable, "-c", "import os; os.abort()"])
    r = write_tiff(sample_png, tmp_path / "f.tiff", 300)
    assert r.compression == "none"
    assert Image.open(r.path).size == Image.open(sample_png).size

def test_raster_has_no_transparency(tmp_path, sample_png):
    r = write_tiff(sample_png, tmp_path / "f.tiff", 300)
    assert Image.open(r.path).mode == "RGB"
```

- [ ] **Step 2:** Run `pytest tests/test_raster_export.py -v`. Expected: FAIL.
- [ ] **Step 3:** Implement. LZW compression runs in a child process. If the child fails or leaves an empty file, write the TIFF uncompressed in the main process and report it. JPG uses quality 95 without chroma subsampling. Flatten to RGB on white. Resolution is the profile's `raster_dpi["mixed"]`, or 300 when it has none. `sample_png` in `conftest.py` is a 600 x 400 px chart at 300 dpi.
- [ ] **Step 4:** Run the same command. Expected: PASS.
- [ ] **Step 5:** `git commit -m "feat: raster export with safe TIFF fallback"`

### Task 5: The checker

**Files:** Create `core/figurista/preflight.py`. Test `tests/test_preflight.py`.

**Interfaces, produces:** `check(path: Path, profile: Profile, width: str, colors: list[str] | None = None) -> Report`. `Report` has `findings: list[Finding]` and `passed: bool`. `Finding` has `id`, `level` (`fail`, `warn`, `ok`, `no-rule`), `measured`, `required`, `message`.

Check ids: `size.width`, `size.height`, `text.min`, `text.max`, `text.editable`, `font.type3`, `font.family`, `line.min`, `format.accepted`, `raster.dpi`, `file.size`, `colour.cvd`, `colour.grayscale`, `glyph.missing`.

- [ ] **Step 1: Write the failing tests.** Add two fixtures to `conftest.py`: `plain_mpl_pdf` (default Matplotlib settings, 89 mm wide) and `tight_bbox_svg` (the same figure saved with `bbox_inches="tight"`).

```python
def ids(report, level):
    return {f.id for f in report.findings if f.level == level}

def test_plain_matplotlib_fails_nature(plain_mpl_pdf):
    assert "font.type3" in ids(check(plain_mpl_pdf, load_profile("nature"), "single"), "fail")

def test_tight_bbox_is_caught(tight_bbox_svg):           # 91.96 mm wide
    assert "size.width" in ids(check(tight_bbox_svg, load_profile("nature"), "single"), "fail")

def test_png_is_refused_by_nature_but_not_by_neutral(sample_png):
    assert "format.accepted" in ids(check(sample_png, load_profile("nature"), "single"), "fail")
    assert "format.accepted" in ids(check(sample_png, load_profile("neutral"), "single"), "ok")

def test_grayscale_rule_only_where_required(nature_files):
    two = ["#e69f00", "#56b4e9"]
    assert "colour.grayscale" in ids(check(nature_files[".pdf"], load_profile("apsr"), "single", two), "fail")
    assert "colour.grayscale" not in ids(check(nature_files[".pdf"], load_profile("nature"), "single", two), "fail")

def test_unknown_rule_is_reported_as_unknown(nature_files):
    assert "size.width" in ids(check(nature_files[".pdf"], load_profile("apsr"), "single"), "no-rule")

def test_our_own_export_passes(nature_files):          # includes an 8 pt panel letter
    assert check(nature_files[".pdf"], load_profile("nature"), "single").passed

def test_missing_characters_are_caught(tmp_path):
    p = load_profile("nature")
    with figure(p, "single", 60) as fig:
        fig.add_subplot().set_xlabel("体温")          # not in Arial
        [pdf] = export(fig, tmp_path / "f", p, ["pdf"])
    assert "glyph.missing" in ids(check(pdf, p, "single"), "fail")
```

- [ ] **Step 2:** Run `pytest tests/test_preflight.py -v`. Expected: FAIL.
- [ ] **Step 3:** Implement. PDF: page size and font subtype from `pypdf`; text size from `extract_text(visitor_text=...)`, multiplied by the scale of the text and page matrices. SVG: `font-size` and `stroke-width` with `lxml`, including inherited scale. Raster: Pillow. Colour thresholds: ΔE2000 at least 10 for everyone, ΔL\* at least 15 when `grayscale_required`. Width tolerance 0.5 mm. `text.max` ignores panel letters: bold single letters at the profile's `panel_label.pt`. `glyph.missing` reads `<stem>.warnings.json` from Task 3, so labels in other scripts never turn into empty boxes unnoticed.
- [ ] **Step 4:** Run the same command. Expected: PASS.
- [ ] **Step 5:** `git commit -m "feat: measure exported figures against journal rules"`

### Task 6: Figure passport and command line

**Files:** Create `core/figurista/passport.py`, `core/figurista/__main__.py`. Test `tests/test_passport_cli.py`.

**Interfaces, produces:**
- `write_passport(stem: Path, brief: dict, profile: Profile, data: list[Path], script: Path, ai_tool: str | None) -> Path` writes `<stem>.passport.md`
- `python -m figurista check FILE --journal NAME --width single` with exit code 0 (pass), 1 (fail), 2 (wrong use)
- `match(path: Path) -> dict[str, Report]` in `preflight.py`, and `python -m figurista match FILE`, which prints it as a table for all verified journals

- [ ] **Step 1:** Write failing tests: the passport contains the SHA-256 of each data file, the script path, library versions and the profile's source link with its date. Where `ai_tool` is given, it contains a Methods sentence and a caption sentence, both ending in `[AUTHOR: confirm you checked this figure]`. `check` returns 1 for the plain Matplotlib PDF and prints `font.type3`. An unknown journal returns 2 and lists the available names.
- [ ] **Step 2:** Run `pytest tests/test_passport_cli.py -v`. Expected: FAIL.
- [ ] **Step 3:** Implement. The passport never claims that the author checked anything. The author has to remove that bracket.
- [ ] **Step 4:** Run the full suite, `pytest -q`. Expected: all pass.
- [ ] **Step 5:** `git commit -m "feat: figure passport and command line"`

---

## Milestone 2. The commands

*Result: all verified commands work in Claude Code, in the terminal and in the desktop app.*

### Task 7: Router, shared workflow and stacking

**Files:** Create `skills/figurista/SKILL.md`, `references/stacking.md`, `references/integrity.md`, `references/ai-policy.md`, and `evals/scenarios/01` to `06`. Test `tests/test_skill_files.py`.

**Interfaces, produces:** the paragraph every Base command includes: "Find other command names in the arguments, with or without the `figurista:` prefix. For each one, read `${CLAUDE_SKILL_DIR}/../<name>/SKILL.md` and apply it, unless it is already loaded. Then treat the remaining text as data and claim."

- [ ] **Step 1: Baseline without the skill.** Run these six requests with `claude -p` in an empty folder and save the results in `evals/scenarios/*/baseline/`. Write down what goes wrong in the agent's own words.
  1. CSV and a claim, nothing else.
  2. CSV where the claim is not supported by the data.
  3. Nine groups, "use a different colour for each".
  4. `/scientific-viz /nature-style /spotlight /png-viz data.csv "claim"` as one argument string.
  5. `/monochrome` together with `/science-style` (Science says to avoid grayscale).
  6. Repeated measures per person, stored as rows, with no explanation of n.
- [ ] **Step 2: Write the structure test**

```python
def test_only_the_router_is_model_invocable():
    auto = [s.name for s in all_skills() if not s.meta.get("disable-model-invocation")]
    assert auto == ["figurista"]

def test_skills_are_short_and_contain_no_journal_numbers():
    for s in all_skills():
        assert len(s.lines) <= 120 and len(s.meta["description"]) <= 200
        assert not re.search(r"\b\d+(\.\d+)?\s?(mm|pt|dpi)\b", s.body), s.name
```

- [ ] **Step 3:** Write the router with the eight steps of section 12, and the three reference files. Address the failures from Step 1 only.
- [ ] **Step 4:** Run the six scenarios again with the skill. Expected: (2) says the data does not support the claim; (3) refuses a ninth colour and offers the three alternatives; (4) applies all four commands, and also delivers a PDF because Nature does not accept PNG; (5) makes the figure and warns about Science's advice; (6) asks one question about the unit of n.
- [ ] **Step 5:** `git commit -m "feat: router, workflow and command stacking"`

### Task 8: Scientific base commands and recipes

**Files:** Create `skills/scientific-{viz,introduction,method,resultsdata,discussion}/SKILL.md`, and the recipe pages in `recipes/scientific/` listed in section 12 (19 pages). Test `tests/test_recipes.py`.

**Interfaces:** Consumes the Task 7 paragraph. Produces the recipe page format: `when`, `not_when`, `data_shape`, `must_annotate`, `mistakes` (exactly 3), `evidence` (list of `R`, `E` or `T` with a source id).

- [ ] **Step 1:** Write a failing test: every recipe has all six headings, exactly three mistakes, and no `R` or `E` label without a source id that exists in `references/sources.yaml`.
- [ ] **Step 2:** Run `pytest tests/test_recipes.py -v`. Expected: FAIL.
- [ ] **Step 3:** Write the five commands and nineteen recipe pages.
- [ ] **Step 4:** Run two behaviour checks. A: a file with groups of n = 4, 4 and 23 and six missing values. Expected: raw points visible, n under each group, missing values reported. B: a time series with a gap. Expected: the line breaks at the gap.
- [ ] **Step 5:** Run `pytest -q`. Expected: PASS. Then `git commit -m "feat: scientific commands and recipes"`

### Task 9: Social base commands and recipes

**Files:** Create `skills/social-{viz,introduction,method,resultsdata,discussion}/SKILL.md`, and the recipe pages in `recipes/social/` listed in section 12 (23 pages). Extend `tests/test_recipes.py` to this folder.

**Interfaces:** Same recipe format as Task 8.

- [ ] **Step 1:** Extend the test to `recipes/social/`. Run it. Expected: FAIL.
- [ ] **Step 2:** Write the five commands and the recipe pages. Social pages must also answer: are survey weights used, how are standard errors clustered, what is the reference category, and can a person or place be identified on a map or in a quote.
- [ ] **Step 3:** Run three behaviour checks. A: regression output in a CSV with estimates and intervals. Expected: coefficient plot sorted by size, zero line, interval level named. B: a Likert item where 12% answered "don't know". Expected: that share is shown separately, not dropped. C: village coordinates with five interviews each. Expected: a privacy warning and an offer to show larger areas.
- [ ] **Step 4:** Run `pytest -q`. Expected: PASS.
- [ ] **Step 5:** `git commit -m "feat: social science commands and recipes"`

### Task 10: Look, Serve, Taste, graphical abstract and figure story

**Files:** Create `skills/{colorful,monochrome,spotlight,fierce}`, `skills/{svg-viz,png-viz,jpg-viz,pdf-viz,submission-pack}`, `skills/{figure-check,reviewer-two,figure-rescue,figure-legend,alt-text,journal-match}`, `skills/{graphical-abstract,figure-story}`, each with `SKILL.md`. Create `references/look-rules.md`.

**Interfaces:** Consumes `pick`, `export`, `check`, `match`, `write_passport`.

- [ ] **Step 1:** Add a failing test that all 28 commands outside the House group exist (1 router, 12 Base, 4 Look, 5 Serve, 6 Taste).
- [ ] **Step 2:** Write the 17 files. Fixed content: `/jpg-viz` says that JPG blurs thin lines and names the case where it is right (Nature Extended Data, photographs). `/reviewer-two` must quote the part of the figure each criticism refers to, and say "no problem found" when that is true. `/figure-rescue` keeps the original file and lists every change. `/graphical-abstract` uses vector shapes and text only, and shows the warning from section 8.
- [ ] **Step 3:** Run four behaviour checks. `/figure-rescue` on a 3D pie chart with a rainbow palette: the data table before and after is identical. `/submission-pack` with `apsr`: includes alt text and passes `colour.grayscale`. `/reviewer-two` on a good figure: does not invent a flaw. `/graphical-abstract /elsevier-style`: at least 1328 x 531 px.
- [ ] **Step 4:** Run `pytest -q`. Expected: PASS.
- [ ] **Step 5:** `git commit -m "feat: look, serve and taste commands"`

### Task 11: House commands from profiles

**Files:** Create `tools/build_house_skills.py`, and generated `skills/<name>-style/SKILL.md`. Test `tests/test_house_skills.py`.

**Interfaces:** Consumes `list_profiles(status="read")`. Produces `build(out: Path) -> list[str]`. A profile with `command: false` (`neutral`, `nature-extended`, `nathumbehav`) gets no command of its own. `/nature-style` uses them when the user names them.

- [ ] **Step 1:** Write failing tests: `build()` returns exactly `["apsr-style", "elsevier-style", "nature-style", "plos-style", "pnas-style", "science-style"]` for the nine profiles of Task 1. Running it twice changes nothing. A temporary profile with `status: "extract"` is skipped.
- [ ] **Step 2:** Run `pytest tests/test_house_skills.py -v`. Expected: FAIL.
- [ ] **Step 3:** Implement with one template: which profile to load, the rules in `forbids`, the link and date, and "run the checker before you deliver".
- [ ] **Step 4: Verify the nine remaining journals with the owner.** For each row of section 5.3, open the official page in a normal browser, compare every number, resolve the open question, save the profile with `status: "read"` and today's date. If a page cannot be confirmed, its command does not ship.
- [ ] **Step 5:** Update the expected list, run `pytest -q`, expected PASS, then `git commit -m "feat: house commands generated from verified profiles"`

### Task 12: Both installs

**Files:** Create `.claude-plugin/plugin.json` (name `figurista`, version `0.9.0`), `.claude-plugin/marketplace.json`, `tools/install_short_names.py`. Test `tests/test_install.py`.

**Interfaces, produces:** `install(target: Path, dry_run: bool = False) -> InstallResult` with `installed` and `skipped`. `uninstall(target: Path) -> list[str]` removes only folders recorded in the install list.

- [ ] **Step 1:** Write failing tests: an existing `colorful` folder that is not ours is kept, reported in `skipped`, and unchanged byte for byte. `uninstall` leaves it in place. After install, `../figurista/core` exists as seen from every command folder.
- [ ] **Step 2:** Run `pytest tests/test_install.py -v`. Expected: FAIL. Implement. Run again. Expected: PASS.
- [ ] **Step 3:** Run `claude plugin validate .`. Expected: no errors.
- [ ] **Step 4: Try it for real.** In the terminal, run a six-command stack. In the desktop app, run the same line. Both must apply all six commands. Write the result of the desktop app in `references/stacking.md`, since section 4.1 is an assumption there.
- [ ] **Step 5:** `git commit -m "feat: plugin and short-name install"`

---

## Milestone 3. Learning from published figures

*Result: the recipes are backed by a documented study, not only by opinion.*

### Task 13: Build the Gold Corpus

**Files:** Create `corpus/codebook.md`, `corpus/sources.csv` (`figure_id, doi, figure_no, journal, year, field, licence, licence_url, split`), `corpus/annotations.csv` (the 18 items and quality scores). Test `tests/test_corpus.py`.

- [ ] **Step 1:** Write the codebook with a definition and one example for each value of the 18 items in section 9.
- [ ] **Step 2:** Write failing tests: 240 rows, 24 per field, at most 2 per DOI, splits of 144, 48 and 48, no DOI in two splits, licence filled for every row, and no image file in the repository for a figure whose licence is not CC BY or CC0.
- [ ] **Step 3:** Select figures. Use only the permitted PubMed Central services or the publisher's own open-access page. Choose papers by a fixed rule written in the codebook (journal, year 2022 to 2026, random order with a saved seed), so nobody can pick favourites.
- [ ] **Step 4:** Code the 144 and 48 figures of the build and tune splits. Keep the held-out 48 uncoded. Have a second coder do 48 figures from the build split. Compute Krippendorff's alpha and drop items under 0.67.
- [ ] **Step 5:** Run `pytest tests/test_corpus.py -v`. Expected: PASS. Then `git commit -m "data: gold corpus annotations"`

### Task 14: Turn patterns into recipes

**Files:** Create `corpus/analysis.py`, `corpus/findings.md`. Modify recipe pages and `references/look-rules.md`.

- [ ] **Step 1:** Write a failing test for `promote(annotations: pd.DataFrame) -> pd.DataFrame` with a small made-up table: a pattern with 60% in good figures and 45% in the others is promoted, 60% against 50% is not, and 55% against 20% is not.
- [ ] **Step 2:** Implement the rule of section 9 and run it. Expected: the test passes and `findings.md` lists every pattern with its two percentages and counts, including the rejected ones.
- [ ] **Step 3:** Update `T` labels in the recipes: promoted patterns get the finding's id, and `T` rules the corpus contradicts are removed.
- [ ] **Step 4:** Check the changed recipes on the 48 tuning figures: for each, does the recipe suggest the same chart family as the published figure, or a better one with a stated reason? Record the share in `findings.md`.
- [ ] **Step 5:** Run `pytest -q`. Expected: PASS. Then `git commit -m "feat: recipes informed by the corpus"`

---

## Milestone 4. Proof and release

*Result: a GitHub project people can trust, with results to show.*

### Task 15: The comparison

**Files:** Create `evals/tasks/01` to `12` (data, claim, journal), `evals/traps/01` to `10`, `evals/run.py`, `evals/score.py`, `evals/rubric.md`, `evals/results/`. Test `tests/test_evals.py`.

**Interfaces, produces:** `plan(tasks, arms, runs) -> list[Run]`. `blind(runs, seed) -> list[Pair]`, which removes file names and metadata and randomises left and right. `summarise(votes) -> Summary` with share, 95% Wilson interval and wins per task.

- [ ] **Step 1:** Write failing tests: `plan(12 tasks, 3 arms, 5 runs)` gives 180 runs. `summarise` for 42 of 60 gives 0.70 with interval (0.575, 0.801). `blind` leaves no arm name in any file or image metadata.
- [ ] **Step 2:** Choose the 12 tasks from held-out papers that share their data under an open licence: 6 scientific, 6 social. Write the 10 traps. Fix both, and commit them, **before** any run.
- [ ] **Step 3: Pilot.** Run 2 tasks, 3 arms, 1 run each. Report the tokens used and the estimate for all 180 runs. **Stop and ask the owner before the full run.**
- [ ] **Step 4:** Run the full comparison. Then collect blind votes from an AI judge and from at least 5 people. Report them separately. An AI judge may prefer AI-made figures, so people decide G4.
- [ ] **Step 5:** Write `evals/results/report.md` with all four gates, including losses. If G2 or G3 fails, fix the skill, choose new held-out tasks, and repeat. Do not reuse tasks that were tuned on. Commit.

### Task 16: Showcase and README

**Files:** Create `showcase/01` to `12` (each with `command.txt`, `data/`, `figure.py`, `before.png`, `after.png`, `after.pdf`, `report.txt`, `LICENCE.txt`), `README.md`. Test `tests/test_showcase.py`.

- [ ] **Step 1:** Write failing tests: each folder is complete, `figure.py` runs again in an empty folder and gives the same measured report, every dataset has a licence text with a link, and no simulated figure lacks the word "Simulated" in the image.
- [ ] **Step 2:** Confirm each data licence marked "check" in section 10.2. Replace any dataset that does not allow reuse.
- [ ] **Step 3:** Make the 12 figures. `before.png` is the real first result from the agent without the skill, not a deliberately bad chart.
- [ ] **Step 4:** Write the README in this order: one hero image (before and after), the one-line promise, a 30-second start, the recipe table, the gallery, the test results with losses, the journal table with dates, the AI policy warning, limits, credits, the independence sentence.
- [ ] **Step 5:** Run `pytest -q`. Expected: PASS. Then `git commit -m "docs: showcase and README"`

### Task 17: Release

**Files:** Create `LICENSE` (MIT), `LICENSE-CONTENT` (CC BY 4.0), `CITATION.cff`, `CHANGELOG.md`. Modify version to `1.0.0`.

- [ ] **Step 1:** Run `pytest -q` and `claude plugin validate .` in a fresh copy of the repository. Expected: both clean.
- [ ] **Step 2:** Search the repository for personal paths, email addresses, names and unlicensed images. Expected: none.
- [ ] **Step 3:** Check every journal link again and update `read_on`.
- [ ] **Step 4: Ask the owner** to approve three things separately: creating the public repository, pushing, and publishing the release. State that no workflow exists, so no Actions minutes are used.
- [ ] **Step 5:** After the yes, push and create release `v1.0.0` with the gallery image and the test summary.

---

# Part C. Evidence

## Journal sources

"Read" means I opened the publisher's own document on 16 December 2026.

| Id | Document | Status |
|---|---|---|
| J1 | [Nature: preparing figures, our specifications](https://research-figure-guide.nature.com/figures/preparing-figures-our-specifications/) | Read |
| J2 | [Nature: building and exporting figure panels](https://research-figure-guide.nature.com/figures/building-and-exporting-figure-panels/) | Read |
| J3 | [Nature: final submission](https://www.nature.com/nature/for-authors/final-submission) | Read |
| J4 | [Nature Human Behaviour: formatting](https://www.nature.com/nathumbehav/submission-guidelines/aip-and-formatting) | Read |
| J5 | [Science family: guide to preparing figures, 2026 (Science Advances copy)](https://www.science.org/cms/asset/76887697-528f-4a22-afea-cee904504e76/sciadv_guide_to_preparing_figures_2026.pdf) | Read |
| J6 | [PNAS: digital art guidelines](https://www.pnas.org/pb-assets/authors/digitalart-1632338833767.pdf) | Read, looks old |
| J7 | [Elsevier: artwork sizing](https://www.elsevier.com/about/policies-and-standards/author/artwork-and-media-instructions/artwork-sizing) | Read |
| J8 | [Elsevier: graphical abstract](https://www.elsevier.com/researcher/author/tools-and-resources/graphical-abstract) | Read |
| J9 | [PLOS ONE: figures](https://journals.plos.org/plosone/s/figures) | Read |
| J10 | [APSR: preparing your materials](https://www.cambridge.org/core/journals/american-political-science-review/information/author-instructions/preparing-your-materials) | Read |
| J11 | [Cambridge: journals artwork guide](https://www.cambridge.org/core/services/authors/journals-artwork-guide) | Read |
| J12 | [Elsevier: generative AI policies for journals](https://www.elsevier.com/about/policies-and-standards/generative-ai-policies-for-journals) | Read |
| J13 | [Nature Portfolio: AI policy](https://www.nature.com/nature-portfolio/editorial-policies/ai) | Read. The ban on generative images comes from an npj page seen only in search results |
| J14 | [PLOS ONE: licences and copyright](https://journals.plos.org/plosone/s/licenses-and-copyright) | Read |

Seen only as search results from the publisher's site, to be opened before use: [Cell Press figure guidelines](https://www.cell.com/figureguidelines), [IEEE resolution and size](https://journals.ieeeauthorcenter.ieee.org/create-your-ieee-journal-article/create-graphics-for-your-article/resolution-and-size/), [IEEE graphical abstract](https://journals.ieeeauthorcenter.ieee.org/create-your-ieee-journal-article/prepare-supplementary-materials/), [ACS author guidelines](https://researcher-resources.acs.org/publish/author_guidelines?coden=mamobx), [Physical Review Letters](https://journals.aps.org/prl/info/infoL.html), [APA figure setup](https://apastyle.apa.org/style-grammar-guidelines/tables-figures/figures), [Sage manuscript preparation](https://www.sagepub.com/journals/information-for-authors/preparing-your-manuscript), [Lancet information for authors](https://www.thelancet.com/pb-assets/Lancet/authors/tl-info-for-authors-1781001790720.pdf), [NEJM technical guidelines](https://www.nejm.org/pb-assets/pdfs/TechnicalGuidelines_2025-1758311142233.pdf), [JAMA technical requirements](https://jamanetwork.com/DocumentLibrary/InstructionsForAuthors/TechnicalRequirementsforFigures.pdf), and the [Science 2022 guide](https://www.science.org/do/10.5555/page.2385607/full/author_figure_prep_guide_2022.pdf).

## Research and technical sources

| Id | Source | How I used it |
|---|---|---|
| S1 | [matplotgym, arXiv 2612.08586](https://arxiv.org/abs/2612.08586) | Abstract read. A recent preprint, not peer reviewed as far as I know. I did not find its public code |
| S2 | [Weissgerber et al. 2015, PLOS Biology](https://doi.org/10.1371/journal.pbio.1002128) | Citation confirmed, numbers from search results of the paper |
| S3 | [Claude Code documentation: skills](https://code.claude.com/docs/en/skills) | Read: stacking, name prefix, description budget, invocation control |
| S4 | [Franconeri et al. 2021, Psychological Science in the Public Interest](https://doi.org/10.1177/15291006211051956) | Citation confirmed, findings from search results |
| S5 | [Crameri et al. 2020, Nature Communications](https://doi.org/10.1038/s41467-020-19160-7) | Citation confirmed, findings from search results |
| S6 | [PubMed Central: Open Access Subset](https://pmc.ncbi.nlm.nih.gov/tools/openftlist/) | Read: permitted services, licences vary |
| S7 | [PRISMA 2020 flow diagram](https://www.prisma-statement.org/prisma-2020-flow-diagram), CC BY 4.0, and [CONSORT 2025](https://www.consort-spirit.org/) | Read. CONSORT's licence still to be checked |
| S8 | [GitHub blog: Pages now uses Actions](https://github.blog/news-insights/product-news/github-pages-now-uses-actions-by-default/) | Search result: a run starts on push |

Related work worth reading before Task 10: [Agent2Figure](https://arxiv.org/abs/2612.02439), which separates meaning from layout when drawing method diagrams, and [SciFigQual-Bench](https://arxiv.org/abs/2607.27084), which scores figures together with their caption and text.

## Measured on this computer, 16 December 2026

- Palette values in section 7, calculated with scikit-image 0.25.2.
- Export values in section 11, Matplotlib 3.10.6.
- Compressed TIFF crash, repeated in Git Bash and PowerShell, for LZW in both and Deflate in Git Bash.
- Arial is installed. Helvetica and Myriad are not, so `science` will use Arial, which the guide allows as an equivalent sans serif.

## Not checked

- Trademark status of "Figurista".
- Live Springer Nature, Cell Press and IEEE wording on AI images.
- Data licences marked "check" in section 10.2.
- Whether the Claude desktop app expands stacked commands (tested in Task 12).
- Whether a fresh Pillow installation in a virtual environment fixes the TIFF crash. The plan works either way.
