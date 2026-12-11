# Is There a Floor?

**Read the page:** [Is There a Floor? What the S&P 500 Is Worth After a 10% Drop](https://veritas-research.github.io/investment-research/research-notes/sp500-fundamentals-floor/)

This folder holds the source for an interactive page. GitHub shows `index.html` as code; the link above opens it as the page.

It's a market note on the whole S&P 500, written the day the index fell 2.9% and closed 9.9% below its all time high. I went in believing the selloff was sentiment and that fundamentals put a floor under the market, then checked that against lenders, prices, profits and Professor Aswath Damodaran's own December 2026 spreadsheet.

**The model:** [model/sp500_floor_run.py](./model/sp500_floor_run.py) reproduces every computed number on the page. It rebuilds the calculator sheet in Damodaran's ERPDec26.xlsx, checks that it returns his own cells (6,858.5 for the value of the index, 3.974% for the implied premium), and then changes one input at a time. Run it from this folder with `python model/sp500_floor_run.py`.

Prices are as of the December 10, 2026 close of 7,046.57.
