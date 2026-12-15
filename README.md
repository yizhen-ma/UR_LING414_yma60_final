# LING 414 final project — Rhyme duration by reconstructed coda and tone

This project investigates how syllable rhyme duration varies across three speakers. It uses 1,104 annotated productions to examine two questions.

- **Reconstructed coda.** Are rhymes in checked syllables with reconstructed *-t* more than 60 ms shorter on average than those in the pooled *-p/ʔ* group? Is the pooled group’s mean within 30 ms of the mean for open syllables?
- **Tone.** Within each speaker’s checked syllables, how do rhyme durations compare between high (H) and low (L) tones?

[Paper](paper/paper.pdf) · [Presentation slides](paper/final_project_slides.pptx) · [Coda plot](results/figures/duration_by_coda.png) · [Tone plot](results/figures/duration_by_tone.png)

## Data and measurements

The [raw data directory](data/raw/) contains annotated Praat TextGrids. One audio file (`20260805-01.wav`) is included as example.The [syllable table](data/raw/syllable_table.csv) maps each syllable ID to its character, tone, and reconstructed coda. IDs beginning with `z` identify checked syllables, and IDs beginning with `s` identify unchecked syllables. A coda value of `0` indicates an open syllable.

| Dataset | Unit of observation | Duration field |
| --- | --- | --- |
| [rhyme_durations.csv](data/processed/rhyme_durations.csv) | One recorded production (1,104 rows) | `duration` in seconds |
| [syllable_means.csv](data/processed/syllable_means.csv) | One syllable ID per speaker (327 rows) | `mean_duration` in seconds, averaged over `n_tokens` productions |

Both figures show milliseconds. Each jittered point represents one speaker’s mean for one syllable ID, so repeated productions of a syllable contribute a single point. The line inside each box marks the median, and the white diamond marks the group mean.

## Files in `code/`

| File | Purpose |
| --- | --- |
| [preprocessing/annotation_to_tokens.py](code/preprocessing/annotation_to_tokens.py) | Identifies the speaker from the `def-syl` tier and measures the time between the `s` and `e` points on the `rhyme` tier within each syllable interval. It joins the measurements to the syllable table and writes `rhyme_durations.csv`, skipping entries that lack a boundary, tone, or coda. |
| [analysis/analyze_rhyme_durations.Rmd](code/analysis/analyze_rhyme_durations.Rmd) | Counts productions and syllable IDs, calculates means, and runs Welch and equivalence tests for speakers A and B. It also fits mixed-effects models with a random intercept for syllable ID and estimates pairwise contrasts for checked syllables. |
| [analysis/analyze_rhyme_durations.html](code/analysis/analyze_rhyme_durations.html) | A saved analysis report. Download it and open it in a browser to inspect the results without running R. |
| [analysis/analyze_rhyme_durations.tex](code/analysis/analyze_rhyme_durations.tex) | LaTeX source from an earlier PDF render. This copy uses older speaker labels. The R Markdown file contains the current analysis. |
| [visualization/visualization.Rmd](code/visualization/visualization.Rmd) | Reads `syllable_means.csv`, converts durations to milliseconds, and saves the coda and tone plots. It also generates descriptive statistics and reports the two coda tests for all three speakers. |

## Reproduce the results

Run commands from the repository root. For the R steps, open [the RStudio project](UR_LING414_yma60_final.Rproj) and use the R console. Each package installation only needs to run once per environment.

### Redraw the figures from the included data

Start here to regenerate the figures and tables using the existing syllable means. This step only requires the R environment.

```r
install.packages(c("rmarkdown", "knitr", "dplyr", "ggplot2"))
dir.create("results/figures", recursive = TRUE, showWarnings = FALSE)
rmarkdown::render("code/visualization/visualization.Rmd")
```

The notebook saves both PNGs in [results/figures/](results/figures/) and writes the tables to `code/visualization/visualization.html`.

### Rebuild the dataset and analysis

**1. Extract durations from TextGrids.** Run the following in a terminal. The first command installs the Python dependencies declared in [pyproject.toml](pyproject.toml). The script reads annotated timestamps, so it needs no audio files. Skip this step to use the included token measurements.

```sh
python -m pip install .
python code/preprocessing/annotation_to_tokens.py
```

**2. Render the analysis.** Run the following in the R console. This produces the HTML report and keeps the calculated syllable means available for export.

```r
install.packages(c("rmarkdown", "knitr", "dplyr", "ggplot2", "lme4",
                   "lmerTest", "broom.mixed", "emmeans", "kableExtra", "performance"))
rmarkdown::render("code/analysis/analyze_rhyme_durations.Rmd",
                  output_format = "html_document", envir = globalenv())
```

**3. Export the means and redraw the figures.** Run this block in the same R session. The analysis stores `syllable_means` in memory, and the visualization reads it from disk. The export updates the CSV that connects the two notebooks.

```r
write.csv(syllable_means, "data/processed/syllable_means.csv",
          row.names = FALSE, fileEncoding = "UTF-8")
dir.create("results/figures", recursive = TRUE, showWarnings = FALSE)
rmarkdown::render("code/visualization/visualization.Rmd")
```
