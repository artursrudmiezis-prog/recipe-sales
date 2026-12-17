"""Klienta adrese -> novads (36 novadi + 7 valstspilsētas, Rīga atsevišķi; vecie novadi pārvērsti uz 2021. g. reformas novadiem; ārvalstu adreses -> "Ārzemes")."""
import re, json, sys
# current municipalities: 36 novadi + 7 valstspilsētas
CUR = ["Aizkraukles","Alūksnes","Augšdaugavas","Ādažu","Balvu","Bauskas","Cēsu","Dienvidkurzemes","Dobeles","Gulbenes","Jelgavas","Jēkabpils","Krāslavas","Kuldīgas","Ķekavas","Limbažu","Līvānu","Ludzas","Madonas","Mārupes","Ogres","Olaines","Preiļu","Rēzeknes","Ropažu","Salaspils","Saldus","Saulkrastu","Siguldas","Smiltenes","Talsu","Tukuma","Valkas","Valmieras","Varakļānu","Ventspils"]
CITIES = ["Rīga","Daugavpils","Jelgava","Jūrmala","Liepāja","Rēzekne","Ventspils"]
# old (pre-2021) novads / pagasts / district stem -> current novads (genitive stem)
OLD = {
 "Vecumnieku":"Bauskas","Iecavas":"Bauskas","Rundāles":"Bauskas","Skaistkalnes":"Bauskas",
 "Burtnieku":"Valmieras","Strenču":"Valmieras","Strencu":"Valmieras","Rūjienas":"Valmieras","Mazsalacas":"Valmieras","Kocēnu":"Valmieras","Beverīnas":"Valmieras","Naukšēnu":"Valmieras",
 "Baldones":"Ķekavas","Babītes":"Mārupes","Amatas":"Cēsu","Vecpiebalgas":"Cēsu","Priekuļu":"Cēsu","Raunas":"Cēsu","Pārgaujas":"Cēsu","Līgatnes":"Cēsu","Jaunpiebalgas":"Cēsu","Cēsis":"Cēsu",
 "Lielvārdes":"Ogres","Ikšķiles":"Ogres","Ķeguma":"Ogres","Birzgales":"Ogres",
 "Viļakas":"Balvu","Baltinavas":"Balvu","Rugāju":"Balvu","Šķilbēnu":"Balvu",
 "Ilūkstes":"Augšdaugavas","Daugavpils novads":"Augšdaugavas",
 "Jaunpils":"Tukuma","Kandavas":"Tukuma","Engures":"Tukuma","Smārdes":"Tukuma",
 "Stopiņu":"Ropažu","Stropiņu":"Ropažu","Garkalnes":"Ropažu",
 "Skrundas":"Kuldīgas","Alsungas":"Kuldīgas",
 "Salacgrīvas":"Limbažu","Alojas":"Limbažu",
 "Viļānu":"Rēzeknes","Maltas":"Rēzeknes","Sakstagala":"Rēzeknes",
 "Brocēnu":"Saldus","Dagdas":"Krāslavas",
 "Grobiņas":"Dienvidkurzemes","Priekules":"Dienvidkurzemes","Pāvilostas":"Dienvidkurzemes","Aizputes":"Dienvidkurzemes","Rucavas":"Dienvidkurzemes","Durbes":"Dienvidkurzemes","Nīcas":"Dienvidkurzemes","Vaiņodes":"Dienvidkurzemes",
 "Viesītes":"Jēkabpils","Krustpils":"Jēkabpils","Aknīstes":"Jēkabpils","Salas":"Jēkabpils",
 "Lubānas":"Madonas","Ērgļu":"Madonas","Cesvaines":"Madonas","Praulienas":"Madonas",
 "Zilupes":"Ludzas","Kārsavas":"Ludzas","Ciblas":"Ludzas",
 "Apes":"Smiltenes","Inčukalna":"Siguldas","Krimuldas":"Siguldas","Mālpils":"Siguldas",
 "Ozolnieku":"Jelgavas","Carnikavas":"Ādažu","Sējas":"Saulkrastu","Rojas":"Talsu","Dundagas":"Talsu","Mērsraga":"Talsu",
 "Riebiņu":"Preiļu","Aglonas":"Preiļu","Vārkavas":"Preiļu",
 "Kokneses":"Aizkraukles","Jaunjelgavas":"Aizkraukles","Neretas":"Aizkraukles","Skrīveru":"Aizkraukles","Pļaviņu":"Aizkraukles","Aizkraules":"Aizkraukles",
 "Auces":"Dobeles","Tērvetes":"Dobeles",
}
# towns / villages (nominative) -> municipality name
TOWN = {
 "Krāslava":"Krāslavas","Alūksne":"Alūksnes","Ludza":"Ludzas","Kuldīga":"Kuldīgas","Malta":"Rēzeknes","Madona":"Madonas","Gulbene":"Gulbenes",
 "Talsi":"Talsu","Ogre":"Ogres","Dobele":"Dobeles","Skaistkalne":"Bauskas","Skrīveri":"Aizkraukles","Varakļāni":"Varakļānu","Prauliena":"Madonas",
 "Salaspils":"Salaspils","Bauska":"Bauskas","BAUSKA":"Bauskas","Ķekava":"Ķekavas","Cēsis":"Cēsu","Valmiera":"Valmieras","Jēkabpils":"Jēkabpils",
 "Tukums":"Tukuma","Sigulda":"Siguldas","Preiļi":"Preiļu","Saldus":"Saldus","Limbaži":"Limbažu","Olaine":"Olaines","Aizkraukle":"Aizkraukles",
 "Mārupe":"Mārupes","Valka":"Valkas","Garkalne":"Ropažu","Ilūkste":"Augšdaugavas","Viesīte":"Jēkabpils","Saulkrasti":"Saulkrastu","Ādaži":"Ādažu",
 "Dagda":"Krāslavas","Baldone":"Ķekavas","Birzgale":"Ogres","Ikšķele":"Ogres","Līvāni":"Līvānu","Lēdmane":"Ogres","Baloži":"Ķekavas","Ulbroka":"Ropažu",
 "Staļģene":"Jelgavas","Rūjiena":"Valmieras","Kārsava":"Ludzas","Riga":"Rīga","Liepaja":"Liepāja","Jurmala":"Jūrmala","Rezekne":"Rēzekne",
}
CITY_SET=set(CITIES)
def label(stem):
    return stem if stem in CITY_SET else stem+" novads"
def find(a):
    a=(a or '').replace('\xa0',' ').replace('˙',' ').replace('\n',' ')
    if 'Varakļān' in a: return 'Varakļānu novads'
    # 1) explicit novads / district
    m=re.search(r"([A-ZĀČĒĢĪĶĻŅŠŪŽ][\wāčēģīķļņšūž]+)\s*(?:nov\b|nov\.|novads|n\.|raj\b|raj\.)",a)
    if m:
        s=m.group(1)
        if s=="Daugavpils": return "Augšdaugavas novads"
        if s=="Rēzeknes": return "Rēzeknes novads"
        if s=="Ventspils": return "Ventspils novads"
        if s=="Jelgavas": return "Jelgavas novads"
        if s in CUR: return label(s)
        if s in OLD: return label(OLD[s])
    # 2) city / town names as separate words
    toks=[t.strip(' .;:"()') for t in re.split(r"[,\s]+",a)]
    STREET=("iela","iel","šoseja","prospekts","gatve","bulvāris","bulv","laukums","ceļš","str","g")
    for i,t in enumerate(toks):
        nxt=toks[i+1].lower() if i+1<len(toks) else ''
        if nxt.rstrip(".") in STREET: continue
        if t in CITY_SET: return t
        if t=="Riga": return "Rīga"
        if t in TOWN: v=TOWN[t]; return v if v in CITY_SET else label(v)
    # 3) pagasts
    for m in re.finditer(r"([\wāčēģīķļņšūžĀČĒĢĪĶĻŅŠŪŽ]+)\s+pag",a):
        s=m.group(1)
        if s in OLD: return label(OLD[s])
        if s in CUR: return label(s)
    for t in toks:
        if t in OLD: return label(OLD[t])
    if re.search(r"Lithuania|Lietuva|\bg\.\s|str\.",a): return "Ārzemes"
    return None
if __name__=="__main__":
    # python3 novads.py data.json  -> adds "nv" (novads / valstspilsēta) to every client, in place
    d=json.load(open(sys.argv[1],encoding='utf-8'))
    miss=[]
    for c in d['clients']:
        c['nv']=find(c.get('a'))
        if not c['nv']: miss.append((c['id'],c.get('a')))
    json.dump(d,open(sys.argv[1],'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
    print('nav novada:',miss)
