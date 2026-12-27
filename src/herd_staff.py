"""An independent pack horse handler, using the same two-contact wardrobe and walk
as the market. No alteration to any of the previous 114 performances or their IDs."""
run('court_tools')
group('59a｜西行驮马与马夫')
def drover():
 global bed,X0,Y0
 definitions('ground',('laneZ','sample_bed'))
 bed=np.fromfile(root/'records/bed.f32',np.float32).reshape(361,1537,3)
 X0,Y0=21.38,-250.11
 castlist.extend([{}]*114)
 man=action('持缰西行',(16.91,-250.592),'lane',-90.,1,369,1.026,'drover','lead',False,3,22,17,'straw',.977,.524,2,11059,-.54,1.156)
 man['所司']='牵马人'
 hand0=next(child for child in man.children if child.get('执缰'))
 note('DROVER',man.name,hand0.name,hand0.get('缰1'),len(contact_log))
 return man,hand0,castlist[-1],contact_log[:]
handler,bracing,driver_track,driver_steps=drover()
