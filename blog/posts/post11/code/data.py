"""Optional rebuild from FRED table pages. The snapshot is supplied."""
from pathlib import Path
from urllib.request import urlopen
import re, sys
import pandas as pd
root = Path(__file__).resolve().parents[1]
series = {}
for name in ['INDPRO','CPIAUCSL','DGS2','SP500','NASDAQ100']:
    html = ((Path(sys.argv[1])/name).read_text() if len(sys.argv)>1 else
            urlopen('https://fred.stlouisfed.org/data/'+name).read().decode())
    plain = re.sub('<[^>]*>', ' ',html)
    pairs = re.findall(r'(\d{4}-\d\d-\d\d)\s*\|?\s+([0-9.]+)',plain.replace('|',' '))
    valid = {d:float(v) for d,v in pairs if v!='.' and '2016-12'<=d[:7]<='2025-09'}
    print(name,len(valid))
    series[name] = pd.Series({d[:7]:valid[d] for d in sorted(valid)})
data = pd.DataFrame(series).sort_index()
assert list(data.index)==list(pd.period_range('2016-12','2025-09',freq='M').astype(str))
assert not data.isna().any().any()
data.to_csv(root/'data/monthly.csv',index_label='month')
