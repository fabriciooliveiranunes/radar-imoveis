import os,json,urllib.request,datetime,pathlib
token=os.environ['APIFY_TOKEN']
if not token: raise SystemExit('APIFY_TOKEN ausente')
cities="Arujá|Barueri|Biritiba Mirim|Caieiras|Cajamar|Carapicuíba|Cotia|Diadema|Embu das Artes|Embu-Guaçu|Ferraz de Vasconcelos|Francisco Morato|Franco da Rocha|Guararema|Guarulhos|Itapecerica da Serra|Itapevi|Itaquaquecetuba|Jandira|Juquitiba|Mairiporã|Mauá|Mogi das Cruzes|Osasco|Pirapora do Bom Jesus|Poá|Ribeirão Pires|Rio Grande da Serra|Salesópolis|Santa Isabel|Santana de Parnaíba|Santo André|São Bernardo do Campo|São Caetano do Sul|São Lourenço da Serra|São Paulo|Suzano|Taboão da Serra|Vargem Grande Paulista".split('|')
payload=dict(states=['SP'],cities=cities,saleTypes=['extrajudicial'],maxPrice=700000,maxResults=10,includeDetails=True)
req=urllib.request.Request('https://api.apify.com/v2/acts/steadyscrape~brazil-property-auctions-scraper/run-sync-get-dataset-items?timeout=300&maxTotalChargeUsd=0.10',data=json.dumps(payload).encode(),headers={'Authorization':'Bearer '+token,'Content-Type':'application/json'})
with urllib.request.urlopen(req,timeout=330) as r: rows=json.load(r)
if not isinstance(rows,list): raise ValueError('Resposta inválida')
out=[]
import re,unicodedata
for x in rows:
 if x.get('rowType')!='auction': continue
 d=str(x.get('description') or '')
 n=unicodedata.normalize('NFD',d.lower())
 n=''.join(c for c in n if not unicodedata.combining(c))
 finance=bool(re.search(r'(?:aceita|permite|possibilidade de|pagamento por meio de)\s+(?:o\s+)?financiamento',n)) and not re.search(r'nao\s+(?:aceita|permite)|sem financiamento|exclusivamente a vista',n)
 out.append(dict(id=str(x.get('platform'))+'|'+str(x.get('lotId')),banco=x.get('seller') or 'Não informado',cidade=x.get('city'),uf=x.get('state'),bairro=x.get('neighborhood'),endereco=x.get('fullAddress') or x.get('address'),tipo=x.get('propertyType'),preco=x.get('minimumBid'),avaliacao=x.get('appraisalValue'),quartos=x.get('bedrooms'),garagem=(x.get('parkingSpaces') or 0)>0,financiamento=finance,descricao=d,link=x.get('url'),foto=x.get('imageUrl')))
pathlib.Path('data').mkdir(exist_ok=True)
pathlib.Path('data/multibancos.json').write_text(json.dumps(dict(updated=datetime.datetime.now(datetime.timezone.utc).isoformat(),imoveis=out,status=[x.get('status') for x in rows if x.get('rowType')=='status']),ensure_ascii=False))
print('Registros:',len(out),'Financiamento confirmado:',sum(x['financiamento'] for x in out))
