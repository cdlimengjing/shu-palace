"""Rain-side fill for the market. Camera-local setting, never saved over the original.""" 
for ob in S.objects:
 if ob.type!='LIGHT' or not ob.name.startswith('沿河 · 街光'):continue
 lamp=ob.data
 if '原灯功率' in lamp:
  lamp.energy=lamp['原灯功率']*(.331 if '光云' in ob.name else .336 if '返照' in ob.name else .494)
  if lamp.type=='AREA':lamp.size=min(4.33,lamp.size*1.554)
