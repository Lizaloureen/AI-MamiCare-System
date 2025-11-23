import json
import urllib.request
import urllib.parse

queries = [
    'maternal mental health community support',
    'perinatal depression family practical help',
    'postpartum support interventions randomized trial'
]

summaries = {}
for query in queries:
    params = urllib.parse.urlencode({'query': query, 'rows': 5})
    url = f'https://api.crossref.org/works?{params}'
    req = urllib.request.Request(url, headers={'User-Agent': 'MamiCareResearchBot/1.0'})
    with urllib.request.urlopen(req, timeout=30) as response:
        data = json.loads(response.read().decode('utf-8'))
    items = []
    for item in data.get('message', {}).get('items', []):
        title = item.get('title', [''])[0]
        year = None
        if 'issued' in item and 'date-parts' in item['issued']:
            parts = item['issued']['date-parts']
            if parts and parts[0]:
                year = parts[0][0]
        doi = item.get('DOI')
        url = item.get('URL')
        venue = (item.get('container-title') or [''])[0]
        if title and doi:
            items.append({'title': title, 'year': year, 'doi': doi, 'url': url, 'venue': venue})
    summaries[query] = items

print(json.dumps(summaries, indent=2))
