import json

all_data = []
for fn in ['/tmp/jolts_a.json', '/tmp/jolts_b.json', '/tmp/jolts_c.json']:
    with open(fn) as f:
        d = json.load(f)
    if d.get('status') == 'REQUEST_SUCCEEDED':
        for x in d['Results']['series'][0]['data']:
            all_data.append(x)

all_data.sort(key=lambda x: x['year'] + x['period'])

print('Year | Jan Job Openings (thousands)')
print('-----|-----------------------------')
for x in all_data:
    if x['period'] == 'M01':
        print(x['year'] + ' | ' + x['value'] + 'K')

print()
print('Total monthly observations: ' + str(len(all_data)))
print('Range: ' + all_data[0]['year'] + '-' + all_data[0]['period'] + ' to ' + all_data[-1]['year'] + '-' + all_data[-1]['period'])

# Also dump annual averages
print()
print('Year | Annual Avg Job Openings (thousands)')
print('-----|-------------------------------------')
years = sorted(set(x['year'] for x in all_data))
for y in years:
    vals = [int(x['value']) for x in all_data if x['year'] == y and x['period'] != 'M13']
    if vals:
        avg = sum(vals) / len(vals)
        print(y + ' | ' + str(round(avg, 1)) + 'K (' + str(len(vals)) + ' months)')
