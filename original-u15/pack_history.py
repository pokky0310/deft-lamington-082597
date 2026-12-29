"""Decode the actual Stage207 template; retain all source labels and lossless decoded photos."""
import base64, hashlib, io, json, pathlib, re, sys
from html.parser import HTMLParser
from PIL import Image
class Slides(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True); self.depth=0;self.rows=[];self.row=None;self.text=None
    def handle_starttag(self,tag,attrs):
        self.depth+=1
        if self.depth==1:
            source=dict(attrs).get("data-src")
            if not source: raise ValueError("Original slide lacks data-src")
            self.row={"src":source,"labels":[]}
        elif self.depth==2:self.text=[]
    def handle_data(self,data):
        if self.text is not None:self.text.append(data)
    def handle_endtag(self,tag):
        if self.depth==2:
            self.row["labels"].append("".join(self.text));self.text=None
        elif self.depth==1:
            if len(self.row["labels"])!=3:raise ValueError("Original history slide caption mismatch")
            self.rows.append(self.row);self.row=None
        self.depth-=1
        if self.depth<0:raise ValueError("Unexpected history markup")
    def handle_startendtag(self,tag,attrs):
        self.handle_starttag(tag,attrs);self.handle_endtag(tag)
sha=lambda b:hashlib.sha256(b).hexdigest()
root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2])
parser=Slides();parser.feed((root/"history-template.html").read_text())
if parser.depth or not parser.rows:raise ValueError("History template incomplete")
out.mkdir(parents=True,exist_ok=True)
def meta(p):
    guid=hashlib.md5(("world159-u15/"+p.name).encode()).hexdigest()
    pathlib.Path(str(p)+".meta").write_text("fileFormatVersion: 2\nguid: "+guid+"\nTextScriptImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n")
def photo(raw,id,kind,world,title,description):
    with Image.open(io.BytesIO(raw)) as im:
        im.load();image=im.convert("RGBA" if "A" in im.getbands() else "RGB");w,h=image.size
        buf=io.BytesIO();image.save(buf,format="PNG",optimize=True)
    data=buf.getvalue();f=out/(id+".bytes");f.write_bytes(data);meta(f)
    return dict(id=id,world=world,title=title,description=description,sourceKind=kind,sourceSha=sha(raw),pngSha=sha(data),width=w,height=h)
rows=[]
for i,row in enumerate(parser.rows):
    m=re.fullmatch(r"data:image/([a-zA-Z0-9.+-]+);base64,([A-Za-z0-9+/=]+)",row["src"])
    if not m:raise ValueError("History source is not embedded; inspect exact URL instead")
    rows.append(photo(base64.b64decode(m[2],validate=True),f"slide-{i:03}",m[1],*row["labels"]))
script=(root/"history-source.js").read_text()
match=re.search(r"const bootPhotos146=(\[.*?\]);",script,re.S)
if not match:raise ValueError("Original boot photo list absent")
boot=[]
for i,v in enumerate(json.loads(match[1])):
    m=re.fullmatch(r"data:image/([a-zA-Z0-9.+-]+);base64,([A-Za-z0-9+/=]+)",v["src"])
    if not m:raise ValueError("Boot photo source invalid")
    boot.append(photo(base64.b64decode(m[2],validate=True),f"boot-{i:03}",m[1],v["world"],v["title"],""))
if len(boot)!=8:raise ValueError("Original boot photo count mismatch")
manifest={"schema":"W159_U15_HISTORY_1","htmlSha":"0486d478bb8c1bb72651fd2d7c1e74ac0be26cdf7cf2dadb8900c663ec60e86d","slides":rows,"boot":boot}
p=out/"history.json";p.write_text(json.dumps(manifest,ensure_ascii=False,indent=2));meta(p)
print("U15_HISTORY_PACK_PASS",len(rows),"slides",len(boot),"boot photos",sum(p.stat().st_size for p in out.glob("*.bytes")),"PNG bytes")
for r in rows:print("U15_HISTORY_SLIDE",r["id"],r["world"],r["title"],r["width"],r["height"],r["sourceSha"])
