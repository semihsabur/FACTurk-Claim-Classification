import sys,csv
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root/'Kanit'))
from kanit import evaluate_claim
with (root/'deney.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,delimiter=';')
 w.writerow(['Konu','Biçim','İddia','Beklenen','Çıktı'])
 for topic,values,forms in [
 ('İl', ['81','80','82','83'],["Türkiye {} ilden oluşmaktadır.","Türkiye'de {} il var.","Türkiye'nin il sayısı {}."]),
 ('Başkent',['Ankara','İstanbul','İzmir','Bursa'],["Türkiye'nin başkenti {}.","Türkiye Cumhuriyeti'nin başkenti {}.","{} Türkiye'nin başkentidir."])]:
  for j,form in enumerate(forms,1):
   for i,v in enumerate(values):
    q=form.format(v)
    w.writerow([topic,j,q,'Çelişiyor' if i else 'Destekleniyor',evaluate_claim(q)['status']])
