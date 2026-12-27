"""Full street pass. Finish the westward step during the five seconds hidden
by the water cut, so it is ten seconds further on at the side bridge."""
run('horse_only')
run('market_ox')
cow=market_ox()
run('market_hens')
def behind_bridge():
 group('59d｜桥头 · 横街行人')
 before=len(castlist)
 # Eastward and westward traffic behind the working party using the side arch.
 for i,(x,y,v,prop,female,coat,hat,look) in enumerate([
  (-.28,-244.168,1.063,'parcel',False,4,'band',.32),
  (3.46,-244.258,.923,'',True,10,'woman',-.21),
  (5.097,-244.148,1.141,'',False,8,'cap',.13),
  (13.75,-243.93,.86,'',False,16,'straw',.184),
  (18.33,-244.22,.969,'parcel',False,6,'bun',-.211),
  (23.5,-246.184,-1.11,'',True,18,'woman',.19),
  (15.4,-246.093,-.972,'satchel',False,8,'band',-.382),
  (12.973,-245.862,-1.006,'',False,20,'cap',.21),
  (6.41,-246.045,-.841,'parcel',False,17,'band',-.074)]):
  who=action('桥畔横街',(x,y),'lane',90.137 if v>0 else -89.763,238,365,abs(v),'pass',prop,female,coat,[22,2,24,6][i%4],7,hat,.939+.023*(i%5),.16+.106*(i%4),0,11060+i,look,1.099)
  castlist[-1].update(id=len(castlist),object=who.name)
 for o in headpool.values():kill(o)
 herd_log['background']=castlist[before:]
behind_bridge()
run('herd_clearance')
if 'edition' in args and 'skip' not in args:
 (root/'records/herd_contacts.json').write_text(json.dumps(herd_log,ensure_ascii=False,indent=1),encoding='utf8')
else:(root/'work/herd-study.json').write_text(json.dumps(herd_log,ensure_ascii=False,indent=1),encoding='utf8')
note('MARKET PERFORMANCES',len(herd_log['background']),len(herd_log['bird']),len(herd_log['marks']))
