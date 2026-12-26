# bütün projelerde istenen karoyu arar: list-type=2 prefix ile tek tek (hızlı): x29y542 vb.
import re,sys,urllib.request,urllib.parse
from concurrent.futures import ThreadPoolExecutor
P=['MT_Statewide_Phase2_2020_B20','MT_Statewide_Phase3_2021_B21','MT_Statewide_Phase4_B22','MT_Statewide_Phase5_D23','MT_NRCS_MT_2018_D18','MT_HighlineCompletionWibaux_2021_D21','MT_Lincoln_D24','MT_RavalliGraniteCusterPowder_2019_B19']
def liste(p):
    o=[];tok=''
    while True:
        u=f'https://prd-tnm.s3.amazonaws.com/?list-type=2&prefix=StagedProducts/Elevation/1m/Projects/{p}/TIFF/'+(f'&continuation-token={urllib.parse.quote(tok)}' if tok else '')
        s=urllib.request.urlopen(u,timeout=60).read().decode(); o+=re.findall(r'<Key>([^<]*\.tif)</Key>',s); m=re.search(r'<NextContinuationToken>([^<]*)<',s)
        if not m: return p,o
        tok=m.group(1)
with ThreadPoolExecutor(6) as e:
    for p,L in e.map(liste,P):
        k=[q.split('/')[-1] for q in L if re.search(r'12_x(28|29|30|31)y5(39|40|41|42|43)_',q)]; print(p,len(L),k)
