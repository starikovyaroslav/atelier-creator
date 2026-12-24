"""Apply the exact source policy allowlist delta to a preserved bundled
fixture without downloading/replacing any native engine WASM. The production
source builds the same policy with esbuild when upstream is available.
"""
import pathlib,sys,hashlib,json
p=pathlib.Path(sys.argv[1]);b=p.read_bytes()
old=b'const weighted = artCast && item.motion === "ual-retarget-v1";'
new=b'const weighted = artCast && ["ual-retarget-v1", "cmu-07-04-retarget-v1", "cmu-07-04-planted-v1"].includes(item.motion);'
assert b.count(old)==1 and b.count(new)==0
header=b'if (v.getInt32(4, true) !== 10 || v.getInt32(72, true) !== bytes3.length) throw Error("'
# Match the entire line in the preserved esbuild output without relying on
# a localized error string. Assert uniqueness before inserting.
lines=[line for line in b.splitlines(keepends=True) if header in line]
assert len(lines)==1,lines
guard=('  if (artCast && !weighted && flags >>> 30 === 3) throw Error('+json.dumps("Неизвестный тип взвешенного персонажа",ensure_ascii=True)+');\n').encode()
assert guard not in b
patched=b.replace(old,new).replace(lines[0],lines[0]+guard)
assert patched.replace(new,old).replace(guard,b'')==b
p.write_bytes(patched)
print(json.dumps({'status':'pass','originalSha256':hashlib.sha256(b).hexdigest(),'bundleSha256':hashlib.sha256(patched).hexdigest(),'delta':'Only compiled weighted cast allowlist and matching under-cap rejection guard'}))
