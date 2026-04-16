import json, sys, urllib.request

url = 'https://api.bls.gov/publicAPI/v2/timeseries/data/JTS510000000000000JOL?startyear=2025&endyear=2026'
resp = urllib.request.urlopen(url)
d = json.loads(resp.read())

data = d['Results']['series'][0]['data']
data.sort(key=lambda r: r['year'] + r['period'])

print('Month        | Openings (K) | Footnotes')
print('-------------|-------------|----------')
for x in data:
    if x['period'] != 'M13':
        fn = ', '.join([f.get('text','') for f in x.get('footnotes',[]) if f.get('text')])
        print(x['year'] + '-' + x['period'][1:] + '      | ' + x['value'].rjust(5) + 'K      | ' + fn)
