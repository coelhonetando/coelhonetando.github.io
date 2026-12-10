import os, json, re, html, urllib.request, urllib.parse, urllib.error
from pathlib import Path
from datetime import datetime, timezone, timedelta
root=Path("noticias")
token=os.environ.get("INSTAGRAM_ACCESS_TOKEN")
if not token: raise SystemExit("Configure INSTAGRAM_ACCESS_TOKEN in repository secrets.")
base="https://graph.instagram.com/v25.0/"
def get(url, params=None):
    if params: url += "?"+urllib.parse.urlencode(params)
    req=urllib.request.Request(url,headers={"Authorization":"Bearer "+token})
    try:
        with urllib.request.urlopen(req,timeout=30) as r: return json.load(r)
    except urllib.error.HTTPError as exc:
        # Log only numeric diagnostic fields, never URLs, headers or response text.
        try:
            error = json.loads(exc.read(65536)).get("error", {})
            if not isinstance(error, dict): error = {}
        except (ValueError, OSError, AttributeError):
            error = {}
        def safe_code(value):
            return str(value) if type(value) is int else "unknown"
        raise SystemExit(
            f"Instagram API HTTP {exc.code}; "
            f"Meta code={safe_code(error.get('code'))}; "
            f"subcode={safe_code(error.get('error_subcode'))}"
        ) from None
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise SystemExit(f"Instagram API network failure: {type(exc).__name__}") from None
    except ValueError:
        raise SystemExit("Instagram API returned invalid JSON") from None
me=get(base+"me",{"fields":"user_id,username"})
if me.get("username","").lower()!="coelhonetando": raise SystemExit("Unexpected Instagram account")
uid=str(me.get("user_id") or me.get("id"))
data=json.loads((root/"posts.json").read_text())
def key(url): return url.rstrip("/").split("/")[-1]
posts={key(p["url"]):p for p in data}
params={"fields":"id,caption,permalink,timestamp,media_type","limit":100}
for _ in range(100):
    page=get(base+uid+"/media",params)
    for m in page["data"]:
        url=m.get("permalink","")
        if not re.fullmatch(r"https://www\.instagram\.com/(?:p|reel|tv)/[A-Za-z0-9_-]+/?",url): continue
        k=key(url)
        date=datetime.fromisoformat(m["timestamp"].replace("Z","+00:00")).astimezone(timezone(timedelta(hours=-3))).strftime("%Y%m%d")
        p=posts.setdefault(k,{"sources":[]})
        p.update(date=date,caption=m.get("caption",""),url=url.rstrip("/")+"/",instagram_id=m["id"],timestamp=m["timestamp"])
    paging=page.get("paging",{})
    if not paging.get("next"): break
    params["after"]=paging["cursors"]["after"]
else: raise SystemExit("Pagination limit exceeded")
data=sorted(posts.values(),key=lambda p:(str(p["date"]),p.get("timestamp","")),reverse=True)
esc=lambda x:html.escape(str(x),quote=True)
template=(root/"index.html").read_text()
def card(p):
    url=p["url"]
    if not re.fullmatch(r"https://www\.instagram\.com/(?:p|reel|tv)/[A-Za-z0-9_-]+/?",url): raise SystemExit("Invalid permalink")
    caption=p.get("caption","")
    title=next((l for l in caption.splitlines() if l.strip()),"Publicação do Instagram")
    d=str(p["date"]).replace("-","")
    date=d[6:8]+"/"+d[4:6]+"/"+d[:4]
    refs=""
    if p.get("sources"):
        refs="<h3>Fontes e referências</h3><ul>"+ "".join('<li><a href="'+esc(s["url"])+'" target="_blank" rel="noopener noreferrer">'+esc(s["title"])+"</a></li>" for s in p["sources"] if s["url"].startswith("https://"))+"</ul>"
    elif not p.get("editorialType"):
        refs="<h3>Fontes e referências</h3><p>"+esc(p.get("verificationNote","Fonte específica ainda não cadastrada."))+"</p>"
    return '<article id="'+esc(key(url))+'"><small>'+date+'</small><h2>'+esc(title)+'</h2><details class="media" data-url="'+esc(url.rstrip("/")+"/embed/")+'"><summary>Ver imagem ou vídeo da publicação</summary></details><p class="caption">'+esc(caption)+'</p><a href="'+esc(url)+'" target="_blank" rel="noopener noreferrer">Ver publicação original no Instagram</a>'+refs+'</article>'
n=max(1,(len(data)+9)//10)
for i in range(n):
    nav="<p>"+ " ".join("<strong> "+str(j+1)+" </strong>" if j==i else '<a style="padding:10px" href="'+("./" if j==0 else "pagina-"+str(j+1)+".html")+'">'+str(j+1)+"</a>" for j in range(n))+"</p>"
    out=re.sub(r'<p id="status">.*?</p>',lambda _:f'<p id="status">Página {i+1} de {n} · {len(data)} publicações</p>',template)
    out=re.sub(r'<section id="posts">.*?</section>.*?</main>',lambda _:'<section id="posts">'+''.join(map(card,data[i*10:i*10+10]))+'</section>'+nav+'</main>',out,flags=re.S)
    (root/("index.html" if i==0 else f"pagina-{i+1}.html")).write_text(out)
(root/"posts.json").write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n")
print(f"Synced {len(data)} posts")
