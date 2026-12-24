"""Apply the exact source policy allowlist delta to a preserved bundled
fixture without downloading/replacing any native engine WASM. The production
source builds the same policy with esbuild when upstream is available.
"""
import pathlib,sys,hashlib,json
p=pathlib.Path(sys.argv[1]);b=p.read_bytes()
old=b'const weighted = artCast && item.motion === "ual-retarget-v1";'
new=b'const weighted = artCast && ["ual-retarget-v1", "cmu-07-04-retarget-v1", "cmu-07-04-planted-v1"].includes(item.motion);'
assert b.count(old)==1 and b.count(new)==0
patched=b.replace(old,new)
assert patched.replace(new,old)==b
p.write_bytes(patched)
print(json.dumps({'status':'pass','originalSha256':hashlib.sha256(b).hexdigest(),'bundleSha256':hashlib.sha256(patched).hexdigest(),'delta':'Only compiled weighted cast allowlist'}))
