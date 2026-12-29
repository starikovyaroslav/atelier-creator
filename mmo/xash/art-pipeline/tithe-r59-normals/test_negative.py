"""Exact pin and internal structural marker fail-closed tests (no outputs)."""
import pathlib,struct,json,sys
from normalize_r7_normal_partitions import normalize,parse,PINS
p=pathlib.Path(sys.argv[1]);raw=p.read_bytes();tests=[]
def reject(name,fn):
 try:fn()
 except (ValueError,AssertionError,struct.error):tests.append(name);return
 raise AssertionError('negative unexpectedly accepted '+name)
def repl(b,o,f,x):a=bytearray(b);struct.pack_into(f,a,o,x);return bytes(a)
I=lambda o:struct.unpack_from('<i',raw,o)[0];m=I(I(208)+72);d=I(m+76);cmd=I(d+4);n=I(m+92);ni=I(m+96);np=I(m+100);tex=I(184)
reject('unknown_model',lambda:normalize('unknown.mdl',raw));reject('wrong_donor_SHA',lambda:normalize(p.name,repl(raw,ni,'B',1)));reject('wrong_length',lambda:normalize(p.name,raw[:-1]));wrong=next(name for name in sorted(PINS) if name!=p.name);assert wrong!=p.name and PINS[wrong]!=PINS[p.name];reject('different_exact_donor',lambda:normalize(wrong,raw))
reject('bad_magic',lambda:parse(b'JUNK'+raw[4:],True));reject('bad_version',lambda:parse(repl(raw,4,'<i',11),True));reject('bad_header_length',lambda:parse(repl(raw,72,'<i',len(raw)-1),True));reject('nonroot_bone',lambda:parse(repl(raw,ni,'B',1),True));reject('normal_vector_nan',lambda:parse(repl(raw,np,'<f',float('nan')),True));reject('normal_table_overlap',lambda:parse(repl(raw,m+100,'<i',I(m+88)),True));reject('texture_flags_wrong',lambda:parse(repl(raw,tex+64,'<i',8),True));reject('bad_original_mesh_count',lambda:parse(repl(raw,d+12,'<i',n-1),True));reject('bad_normindex_marker',lambda:parse(repl(raw,d+16,'<i',1),True));reject('bad_triangle_marker',lambda:parse(repl(raw,cmd,'<h',4),True));reject('bad_corner_index',lambda:parse(repl(raw,cmd+4,'<h',n),True));reject('bad_corner_vertex',lambda:parse(repl(raw,cmd+2,'<h',n),True));reject('bad_uv',lambda:parse(repl(raw,cmd+6,'<h',-1),True));reject('bad_terminator',lambda:parse(repl(raw,cmd+I(d)*26,'<h',3),True));
# Force same old normal/vertex from another material in one corner to prove disjoint coverage guard.
c2=I(d+20+4);a=bytearray(raw);v0=struct.unpack_from('<h',raw,cmd+2)[0];struct.pack_into('<2h',a,c2+2,v0,v0);reject('overlapping_material_normal_refs',lambda:parse(bytes(a),True));
out,proof=normalize(p.name,raw);reject('corrected_not_original_pin',lambda:normalize(p.name,out));reject('corrected_wrong_mesh_count',lambda:parse(repl(out,d+12,'<i',n),False));reject('corrected_wrong_normal_partition',lambda:parse(repl(out,cmd+4,'<h',n-1),False));print(json.dumps({'status':'PASS-fail-closed','count':len(tests),'tests':tests},indent=2))
