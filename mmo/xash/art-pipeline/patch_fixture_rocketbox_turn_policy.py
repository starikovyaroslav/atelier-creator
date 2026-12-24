"""Apply exact narrow cast-turn policy to a preserved QA-only bundle.
No native engine changes, and bytewise reversal proves the sole delta."""
import pathlib,sys,hashlib,json
p=pathlib.Path(sys.argv[1]);b=p.read_bytes();old=b'  if (weighted && item.turnMotion === "cmu-69-17") {\n';assert b.count(old)==1
err=lambda s:json.dumps(s,ensure_ascii=True).encode()
new=b'  if (weighted && item.turnMotion && !["cmu-69-17", "rocketbox-female-left-90"].includes(item.turnMotion)) throw Error('+err('Неизвестный клип поворота')+b');\n'+b'  if (weighted && item.turnMotion === "rocketbox-female-left-90" && (item.style !== "shift-ration" || item.turnSourceSHA !== "240d68bd4ef3ab65a7307256fb733b16bd66b8e2c0e6a437d412cd157e1096c9")) throw Error('+err('Неверный источник поворота')+b');\n'+b'  if (weighted && ["cmu-69-17", "rocketbox-female-left-90"].includes(item.turnMotion)) {\n'
out=b.replace(old,new);assert out.replace(new,old)==b;p.write_bytes(out);print(json.dumps({'status':'pass','originalSha256':hashlib.sha256(b).hexdigest(),'bundleSha256':hashlib.sha256(out).hexdigest(),'delta':'Only explicit exact recorded female ration turn policy; no native engine change'}))
