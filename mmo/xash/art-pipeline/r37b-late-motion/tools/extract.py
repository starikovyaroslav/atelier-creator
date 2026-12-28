from skin import *
for r in roles[2:]:
 m=Model(sys.argv[1],r)
 np.savez('work/'+r+'-base.npz',names=m.names,rest=m.rest,parent=m.parent,inverse=m.inverse,scales=m.scales,idle=m.tracks[0],walk=m.tracks[1])
