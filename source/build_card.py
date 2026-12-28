import importlib.metadata as metadata
import json
import re
import shutil
import sys
from dataclasses import dataclass
from html import escape
from pathlib import Path
from string import Template


class EnvironmentReport:
    def installed(self):
        return sorted(
            "%s==%s" % (d.metadata["Name"], d.version) for d in metadata.distributions()
        )

    def show(self):
        print("python:", sys.version.split()[0])
        print("packages:", self.installed())


PAGE = Template("""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#ffffff">
<meta property="og:title" content="$title">
<meta property="og:description" content="$tagline">
<title>$title</title>
<style>
:root{
  color-scheme:light;
  --ink:#1a1a2e;--body:#2b2d42;--muted:#5b5f77;
  --gb:#4285f4;--gr:#db4437;--gy:#f4b400;--gg:#0f9d58;
}
*{box-sizing:border-box}
html,body{margin:0}
body{
  min-height:100vh;min-height:100dvh;
  display:flex;align-items:center;justify-content:center;
  padding:28px 16px;
  background:
    radial-gradient(circle at 20% 82%,rgba(118,75,162,.16) 0%,transparent 50%),
    radial-gradient(circle at 80% 18%,rgba(240,147,251,.26) 0%,transparent 50%),
    radial-gradient(circle at 40% 40%,rgba(79,172,254,.16) 0%,transparent 50%),
    #ffffff;
  color:var(--ink);
  font-family:Inter,ui-rounded,"SF Pro Rounded","Segoe UI Variable Text","Segoe UI",system-ui,-apple-system,"Noto Sans",Roboto,sans-serif;
  -webkit-font-smoothing:antialiased;
}
.card{
  width:100%;max-width:380px;padding:30px 22px 26px;border-radius:28px;text-align:center;
  background:rgba(255,255,255,.58);
  -webkit-backdrop-filter:blur(22px);backdrop-filter:blur(22px);
  border:1px solid rgba(255,255,255,.95);
  box-shadow:0 30px 60px rgba(102,126,234,.20),0 0 0 1px rgba(26,26,46,.06),inset 0 1px 0 rgba(255,255,255,.9);
}
.ring{
  width:132px;height:132px;margin:0 auto 18px;padding:4px;border-radius:50%;
  background:conic-gradient(from 270deg,var(--gb) 0 25%,var(--gr) 0 50%,var(--gg) 0 75%,var(--gy) 0);
  box-shadow:0 12px 32px rgba(66,133,244,.28);
}
.photo{display:block;width:100%;height:100%;border-radius:50%;object-fit:cover;border:4px solid rgba(255,255,255,.95);background:#fff}
.mono{display:flex;align-items:center;justify-content:center;font-size:42px;font-weight:800;letter-spacing:.02em;background:linear-gradient(140deg,#f5f7fb,#ffffff)}
.g0{color:var(--gb)}.g1{color:var(--gr)}.g2{color:var(--gy)}.g3{color:var(--gg)}
h1{margin:0;font-size:25px;line-height:1.2;font-weight:800;letter-spacing:-.01em;color:var(--ink)}
.tagline{margin:6px 0 0;color:var(--muted);font-size:15px;line-height:1.4;text-wrap:balance}
.role{margin:14px 0 0;font-size:14.5px;line-height:1.5;color:var(--body);text-wrap:balance}
.facts{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;margin:16px 0 0;padding:0;list-style:none}
.facts li{padding:6px 14px;border-radius:999px;font-size:13.5px;color:var(--body);background:rgba(255,255,255,.72);border:1px solid rgba(26,26,46,.12)}
.words{display:flex;justify-content:center;gap:12px;margin:18px 0 6px}
.word{
  padding:8px 18px;border-radius:999px;font-size:15px;font-weight:700;
  color:var(--ink);text-decoration:none;
  background:rgba(118,75,162,.08);border:1px solid rgba(118,75,162,.55);
  box-shadow:0 0 14px rgba(118,75,162,.30);
  transition:box-shadow .2s,background .2s;
}
.word:hover,.word:focus-visible,.word:active{background:rgba(118,75,162,.16);box-shadow:0 0 26px rgba(118,75,162,.6)}
.stack{display:flex;flex-direction:column;align-items:stretch;margin-top:12px}
.flow{align-self:center;width:2px;height:16px;border-radius:2px;background:linear-gradient(rgb(var(--from)),rgb(var(--to)));opacity:.85}
.btn{
  position:relative;display:flex;flex-direction:column;align-items:center;gap:2px;
  padding:14px 16px;border-radius:18px;text-decoration:none;color:var(--ink);
  background:linear-gradient(135deg,rgba(var(--rgb),.14),rgba(var(--rgb2),.14));
  border:1.5px solid rgba(var(--rgb),.75);
  box-shadow:0 0 14px rgba(var(--rgb),.35),inset 0 1px 0 rgba(255,255,255,.8);
  transition:box-shadow .2s,background .2s,transform .2s;
}
.btn::before{
  content:"";position:absolute;inset:-1px;border-radius:inherit;pointer-events:none;
  box-shadow:0 0 24px 2px rgba(var(--rgb),.7);opacity:.22;
  animation:pulse 3.4s ease-in-out infinite;
}
.btn:hover,.btn:focus-visible,.btn:active{
  background:linear-gradient(135deg,rgba(var(--rgb),.26),rgba(var(--rgb2),.26));
  transform:translateY(-1px);
  box-shadow:0 0 28px rgba(var(--rgb),.7),inset 0 1px 0 rgba(255,255,255,.8);
}
.word:focus-visible,.btn:focus-visible{outline:2px solid var(--ink);outline-offset:3px}
.label{font-size:17px;font-weight:800}
.caption{font-size:13px;color:var(--muted)}
@keyframes pulse{0%,100%{opacity:.16}50%{opacity:.6}}
@media (prefers-reduced-motion:reduce){
  .btn::before{animation:none;opacity:.35}
  .btn,.word{transition:none}
}
</style>
</head>
<body>
<main class="card">
  <div class="ring">$avatar</div>
  <h1>$name</h1>
  <p class="tagline">$tagline</p>
  <p class="role">$role</p>
  <ul class="facts">
    <li>$gender</li>
    <li>$location</li>
  </ul>
  <div class="words">
    <a class="word" href="mailto:$mail">Mail</a>
    <a class="word" href="tel:$phone">Contact</a>
  </div>
  <nav class="stack" aria-label="Profiles">
$links
  </nav>
</main>
</body>
</html>
""")


def hex_to_triplet(value):
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", value):
        raise ValueError("colour must look like #aabbcc: %r" % value)
    digits = value.lstrip("#")
    return ",".join(str(int(digits[i:i + 2], 16)) for i in (0, 2, 4))


@dataclass(frozen=True)
class LinkItem:
    label: str
    caption: str
    url: str
    accent: str
    accent2: str

    def __post_init__(self):
        hex_to_triplet(self.accent)
        hex_to_triplet(self.accent2)
        if not self.url.startswith("https://"):
            raise ValueError("link must start with https://: %r" % self.url)

    def primary(self):
        return hex_to_triplet(self.accent)

    def style(self):
        return "--rgb:%s;--rgb2:%s" % (self.primary(), hex_to_triplet(self.accent2))


@dataclass(frozen=True)
class CardData:
    name: str
    tagline: str
    role: str
    gender: str
    location: str
    monogram: str
    mail: str
    phone: str
    photo: str
    links: tuple

    def __post_init__(self):
        if "@" not in self.mail:
            raise ValueError("mail looks invalid: %r" % self.mail)
        if not re.fullmatch(r"\+[0-9]{8,15}", self.phone):
            raise ValueError("phone must look like +919999999999: %r" % self.phone)

    @classmethod
    def load(cls, path):
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
        links = tuple(LinkItem(**item) for item in raw.pop("links"))
        return cls(links=links, **raw)


class CardRenderer:
    def __init__(self, data, has_photo):
        self.data = data
        self.has_photo = has_photo

    def avatar(self):
        if self.has_photo:
            return '<img class="photo" src="%s" alt="%s">' % (
                escape(Path(self.data.photo).name, quote=True),
                escape(self.data.name, quote=True),
            )
        letters = "".join(
            '<span class="g%d">%s</span>' % (index % 4, escape(char))
            for index, char in enumerate(self.data.monogram)
        )
        return '<div class="photo mono" aria-hidden="true">%s</div>' % letters

    def links(self):
        parts = []
        for index, item in enumerate(self.data.links):
            if index:
                previous = self.data.links[index - 1]
                parts.append(
                    '    <span class="flow" style="--from:%s;--to:%s" aria-hidden="true"></span>'
                    % (previous.primary(), item.primary())
                )
            parts.append(
                '    <a class="btn" style="%s" href="%s" target="_blank" rel="noopener noreferrer">'
                '<span class="label">%s</span><span class="caption">%s</span></a>'
                % (
                    item.style(),
                    escape(item.url, quote=True),
                    escape(item.label),
                    escape(item.caption),
                )
            )
        return "\n".join(parts)

    def render(self):
        d = self.data
        return PAGE.substitute(
            title=escape(d.name),
            tagline=escape(d.tagline),
            name=escape(d.name),
            role=escape(d.role),
            gender=escape(d.gender),
            location=escape(d.location),
            mail=escape(d.mail, quote=True),
            phone=escape(d.phone, quote=True),
            avatar=self.avatar(),
            links=self.links(),
        )


class SiteBuilder:
    def __init__(self, base_dir, config_name="card_data.json", out_name="site"):
        self.base = Path(base_dir)
        self.config = self.base / config_name
        self.out = self.base / out_name

    def build(self):
        data = CardData.load(self.config)
        self.out.mkdir(exist_ok=True)
        photo_src = self.base / data.photo
        has_photo = photo_src.is_file()
        if has_photo:
            shutil.copy2(photo_src, self.out / photo_src.name)
        target = self.out / "index.html"
        target.write_text(CardRenderer(data, has_photo).render(), encoding="utf-8")
        return target, has_photo


if __name__ == "__main__":
    EnvironmentReport().show()
    built, with_photo = SiteBuilder(Path(__file__).resolve().parent).build()
    print("built:", built, "| photo:", with_photo)
