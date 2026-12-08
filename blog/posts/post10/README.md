# Blog 10 · Ames house price prediction

## Reproduce the analysis

Use Python 3.12 and run the commands from the project root.

```sh
python -m pip install matplotlib==3.10.8 numpy==2.3.5 pandas==2.2.3 scipy==1.17.0 scikit-learn==1.8.0
python code/analyze.py
```

The source data is the original tab-delimited [AmesHousing.txt](https://jse.amstat.org/v19n3/decock/AmesHousing.txt) from [Dean De Cock (2011)](https://doi.org/10.1080/10691898.2011.11889627). A copy is included in `data/` to support offline replication after dependencies are installed. See the [original data dictionary](https://jse.amstat.org/v19n3/decock/DataDocumentation.txt) for field definitions. The analysis uses every row in the supplied dataset. Sale year is used to split the data and is excluded from the feature matrix.

- `code/analyze.py` fits the models, selects settings with expanding-year validation and scores the 2010 test set.
- `results/` contains the two figures, model scores, grid-search results, individual test predictions and permutation-importance values. Validation MAE is averaged across years. The GridSearchCV output reports negative MAE as its score, so larger scores are better.
- `Blog10.qmd` is the editable article. Run `quarto render Blog10.qmd` from this directory to embed the regenerated figures in an HTML page. You can also use the pre-rendered `Blog10.html`.

## Publish with GitHub Pages

For a standalone Pages repository, place the project contents at the root of your repository and copy `Blog10.html` to `index.html`. In **Settings → Pages**, select the branch and its root as the publishing source. For an existing Quarto course website, add `Blog10.qmd` and the two figures at their relative paths in the post directory, then render through the site’s normal workflow. Submit the published article URL and the GitHub repository URL.
