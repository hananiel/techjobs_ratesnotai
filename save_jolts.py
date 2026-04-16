import json

all_data = []
for fn in ['/tmp/jolts_a.json', '/tmp/jolts_b.json', '/tmp/jolts_c.json']:
    with open(fn) as f:
        d = json.load(f)
    if d.get('status') == 'REQUEST_SUCCEEDED':
        for x in d['Results']['series'][0]['data']:
            if x['period'] != 'M13':
                all_data.append(x)

all_data.sort(key=lambda x: x['year'] + x['period'])

with open('/mnt/c/Users/hanan/jolts_information_openings.csv', 'w') as f:
    f.write('date,openings_thousands\n')
    for x in all_data:
        m = x['period'][1:]
        f.write(x['year'] + '-' + m + '-01,' + x['value'] + '\n')

print('Saved ' + str(len(all_data)) + ' rows to jolts_information_openings.csv')
