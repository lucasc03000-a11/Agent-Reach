#!/usr/bin/env python3
"""Linhas de jogadores que a casa realmente oferece: a linha principal ou uma abaixo
(acima de L-1) / uma acima (abaixo de L+1). Ordena pela frequência na temporada e nos
últimos 10 jogos; a odd das linhas alternativas é estimada a partir da linha principal.

Uso:  python3 linhas_alternativas.py AAAAMMDD PASTA_DAS_ODDS
"""
import sys,glob,os
import analise_dia as AD, modelo_jogadores as MJ
DIA,SP=sys.argv[1],sys.argv[2].rstrip('/')+'/'
CH={"PTS":"pts","REB":"reb","AST":"ast","3PM":"tpm","STL":"stl"}
NM={"pts":"pontos","reb":"rebotes","ast":"assistências","tpm":"bolas de 3","stl":"roubos"}
jj,pj,oj=MJ.carregar();_,coef=MJ.modelo_treinado(jj,pj,oj);est=MJ.estado_atual(jj,pj,oj)
def mu_casa(pa,lin,r):
    lo,hi=0.02,80
    for _ in range(60):
        mid=(lo+hi)/2
        if MJ.nb_acima(mid,r,lin)<pa: lo=mid
        else: hi=mid
    return mid
espn={}
for e in AD.baixar(f"{AD.SITE}/scoreboard?dates={DIA}")["events"]:
    c=e["competitions"][0];t={x["homeAway"]:x["team"] for x in c["competitors"]}
    s=AD.baixar(f"{AD.SITE}/summary?event={e['id']}");pc=(s.get("pickcenter") or [{}])[0]
    fora,duv=set(),set()
    for b in s.get("injuries") or []:
        for i in b.get("injuries",[]):(fora if str(i.get("status")).startswith("Out") else duv).add(MJ.norm(i["athlete"]["displayName"]))
    espn[MJ.norm(t['home']['displayName'])]=dict(h=t['home']['abbreviation'],v=t['away']['abbreviation'],S=pc.get('spread'),fora=fora,duv=duv,hora=e['date'],ap=[MJ.norm(t[x]['displayName']).split()[-1] for x in ('home','away')],st=e['status']['type']['state'])
out=[]
for f in glob.glob(SP+'players_*.txt'):
    slug=os.path.basename(f)[8:-4];nc=MJ.norm(" ".join(slug.split("-")[:-1]))
    g=next((v for k,v in espn.items() if nc.startswith(k) and all(a in slug for a in v['ap'])),None)
    if not g or g['st']!='pre': continue
    for nome,m,lin,oa,ob in AD.props(AD.linhas_txt(f)):
        n=MJ.norm(nome);sk=CH[m]
        if n in g['fora'] or n in g['duv']: continue
        pr=MJ.prever_hoje(est,n,(g['h'],g['v']),g['fora'],g['S'],g['h'])
        if not pr or pr['min']<26: continue
        hist=next(hh for hh in est.jog.values() if hh and MJ.norm(hh[-1]['jogador'])==n)
        pa=(1/oa)/((1/oa)+(1/ob));rd=coef[sk]['r'];mb=mu_casa(pa,lin,rd)
        vals=[x[sk] for x in hist]
        for lado,L in (('acima',lin-1),('acima',lin),('abaixo',lin+1),('abaixo',lin)):
            if L<0.5: continue
            pb=MJ.nb_acima(mb,rd,L);pb=pb if lado=='acima' else 1-pb
            odd=(oa if lado=='acima' else ob) if L==lin else round(1/(pb*1.07),2)
            p,mu=MJ.chance(pr,sk,coef,L,lado)
            ok=[(x>L) if lado=='acima' else (x<L) for x in vals];fr=sum(ok)/len(ok);r10=sum(ok[-10:])
            out.append(dict(hora=g['hora'],jogo=f"{g['v']} @ {g['h']}",nome=nome,s=sk,lado=lado,L=L,principal=lin,odd=odd,est=L!=lin,p=p,pb=pb,fr=fr,n=len(vals),r10=r10,mu=mu,min=pr['min'],med=sum(vals)/len(vals)))
sel=[o for o in out if o['odd']>=1.30 and o['fr']>=0.80 and o['r10']>=8]
sel.sort(key=lambda o:(-o['fr'],-o['r10']))
for o in sel[:40]:
    print(f"{o['hora'][11:16]} {o['jogo']:<11} {o['nome']:<24} {o['lado']} de {o['L']:<5} {NM[o['s']]:<12} (principal {o['principal']}) odd {'~' if o['est'] else ''}{o['odd']:.2f} | modelo {o['p']:.0%} casa {o['pb']:.0%} | temporada {o['fr']:.0%} de {o['n']} | ult10 {o['r10']}/10 | média {o['med']:.1f} prev {o['mu']:.1f} | {o['min']:.0f}min")
