#!/usr/bin/env python3
"""Dựng website tĩnh hailux.vn vào thư mục public/. Chạy: python3 build.py"""
import json
from html import escape
from pathlib import Path

from services import SERVICES

ROOT = Path(__file__).parent
OUT = ROOT / "public"
SITE = "https://hailux.vn"
PHONE, PHONE_TEXT = "0866789336", "0866 789 336"
ZALO = "https://zalo.me/52528745233564803"
FACEBOOK = "https://www.facebook.com/profile.php?id=61550296863873"
YOUTUBE = "https://www.youtube.com/channel/UCxi6tXpAM0SePkuvEq2II5A"  # mã kênh, không đổi khi đổi tên
TIKTOK = "https://www.tiktok.com/@hailuxspadohieu"
SOCIAL = " · ".join(f'<a href="{u}" target="_blank" rel="noopener">{n}</a>' for n, u in
                    [("Facebook", FACEBOOK), ("YouTube", YOUTUBE), ("TikTok", TIKTOK)])
STORES = [
    {"id": "xa-dan", "name": "HAILUX Xã Đàn", "street": "110 Xã Đàn", "area": "phường Văn Miếu - Quốc Tử Giám",
     "map": "https://maps.app.goo.gl/wv1NfvFDVtsntLjN8"},
    {"id": "linh-dam", "name": "HAILUX Linh Đàm", "street": "Căn 19DV10 Khu Đô Thị Tây Nam Linh Đàm", "area": None,
     "map": "https://maps.app.goo.gl/mNHW7YS9qyztguGS6"},
]
INDEPENDENT = "HAILUX là đơn vị phục hồi độc lập, không phải trung tâm ủy quyền của các hãng."
WARRANTY = "Bảo hành 6–12 tháng tùy ca phục hồi. Thời hạn cụ thể được báo cùng phương án."
# Dịch vụ không phải phục hồi, không ghi thời hạn bảo hành
NO_WARRANTY = {"ve-sinh-tui-hieu", "dan-seal-khoa-tui", "spa-giay-hieu"}
BY_SLUG = {s["slug"]: s for s in SERVICES}
# Kích thước ảnh: tên -> (rộng nhỏ, rộng lớn, cao lớn)
IMAGES = {
    "ve-sinh-tui-da": (480, 1200, 1800), "phuc-hoi-mau-tui-da": (480, 1200, 1800),
    "van-da-duong-chi": (480, 1200, 1800), "khoa-phu-kien-kim-loai": (480, 1200, 1800),
    "tui-canvas-khoa-kim-loai": (480, 1066, 1600), "kiem-tra-vien-tui": (480, 1066, 1600),
    "kiem-tra-ket-cau-tui": (480, 1014, 1800), "may-may-tui-da": (480, 901, 1600),
    "xuong-phuc-hoi-tui-hailux": (640, 1479, 1077), "cua-hang-hailux": (640, 1200, 800),
}


def address(store):
    return ", ".join(p for p in (store["street"], store["area"], "Hà Nội") if p)


def head(title, desc, path, image="/assets/og-image.jpg"):
    t, d, url = escape(title), escape(desc), SITE + path
    return f"""<title>{t}</title>
<meta name="description" content="{d}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:locale" content="vi_VN">
<meta property="og:site_name" content="HAILUX">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:image" content="{SITE}{image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">"""


def jsonld(*nodes):
    data = json.dumps({"@context": "https://schema.org", "@graph": nodes}, ensure_ascii=False, indent=1)
    return '<script type="application/ld+json">\n' + data.replace("</", "<\\/") + "\n</script>"


ORG = {
    "@type": "Organization", "@id": SITE + "/#org", "name": "HAILUX",
    "alternateName": "Hailux - Spa Đồ Hiệu", "url": SITE + "/", "logo": SITE + "/assets/icon-512.png",
    "image": SITE + "/assets/og-image.jpg", "telephone": "+84" + PHONE[1:], "foundingDate": "2023",
    "founder": {"@type": "Person", "name": "Tống Minh Hải"}, "sameAs": [FACEBOOK, ZALO, YOUTUBE, TIKTOK],
}
WEBSITE = {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": "HAILUX",
           "inLanguage": "vi", "publisher": {"@id": ORG["@id"]}}


def store_node(store):
    postal = {"@type": "PostalAddress", "streetAddress": store["street"], "addressRegion": "Hà Nội", "addressCountry": "VN"}
    if store["area"]:
        postal["addressLocality"] = store["area"]
    return {
        "@type": "LocalBusiness", "@id": f"{SITE}/#{store['id']}", "name": store["name"], "url": SITE + "/lien-he/",
        "image": SITE + "/assets/og-image.jpg", "telephone": ORG["telephone"], "address": postal,
        "hasMap": store["map"], "parentOrganization": {"@id": ORG["@id"]},
        "openingHoursSpecification": {
            "@type": "OpeningHoursSpecification", "opens": "09:00", "closes": "20:00",
            "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]},
    }


def crumbs(trail):
    """trail: [(tên, đường dẫn)], mục cuối là trang hiện tại."""
    links = [f'<a href="{p}">{escape(n)}</a>' for n, p in trail[:-1]] + [escape(trail[-1][0])]
    node = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": n, "item": SITE + p} for i, (n, p) in enumerate(trail, 1)]}
    return '<nav class="wrap crumbs" aria-label="Đường dẫn">' + " / ".join(links) + "</nav>", node


def picture(name, alt):
    small, big, height = IMAGES[name]
    return (f'<img src="/assets/{name}-{big}.webp" srcset="/assets/{name}-{small}.webp {small}w, /assets/{name}-{big}.webp {big}w"'
            f' sizes="(max-width:760px) 90vw, 520px" width="{big}" height="{height}" fetchpriority="high" alt="{escape(alt)}">')


ACTIONS = f"""<div class="acts">
<a class="btn main" href="{ZALO}" target="_blank" rel="noopener">Gửi ảnh qua Zalo</a>
<a class="btn" href="tel:{PHONE}">Gọi {PHONE_TEXT}</a>
</div>"""

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
         '<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600&amp;family=Be+Vietnam+Pro:wght@300;400;500;600&amp;display=swap" rel="stylesheet">')


def page(title, desc, path, body, nodes):
    def nav(href, label):
        current = ' aria-current="page"' if href == path else ""
        return f'<a href="{href}"{current}>{label}</a>'
    stores = "\n".join(f"<p>{escape(address(s))}</p>" for s in STORES)
    return f"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{head(title, desc, path)}
<meta name="theme-color" content="#0F1A2E">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-32.png">
<link rel="icon" type="image/png" sizes="192x192" href="/assets/icon-192.png">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
{FONTS}
<link rel="stylesheet" href="/assets/site.css">
{jsonld(*nodes)}
</head>
<body>
<header class="top"><div class="wrap">
<a class="logo" href="/">HAILUX</a>
<nav aria-label="Điều hướng chính">{nav("/dich-vu/", "Dịch vụ")}{nav("/gioi-thieu/", "Giới thiệu")}{nav("/lien-he/", "Liên hệ")}</nav>
</div></header>
<main>
{body}
</main>
<footer class="foot"><div class="wrap">
<p><strong>HAILUX</strong> · Spa đồ hiệu tại Hà Nội</p>
{stores}
<p><a href="tel:{PHONE}">{PHONE_TEXT}</a> · Mở cửa 9:00–20:00 hằng ngày</p>
<p><a href="/bao-gia/">Cách nhận báo giá</a></p>
<p>{SOCIAL}</p>
<p>{INDEPENDENT}</p>
</div></footer>
</body>
</html>
"""


def service_links(items):
    return "\n".join(f'<li><a href="/{s["slug"]}/"><h3>{escape(s["name"])}</h3><p>{escape(s["signs"][0])}</p></a></li>' for s in items)


def service_page(s):
    path = f"/{s['slug']}/"
    nav, crumb_node = crumbs([("Trang chủ", "/"), ("Dịch vụ", "/dich-vu/"), (s["name"], path)])
    items = lambda key: "".join(f"<li>{escape(x)}</li>" for x in s[key])
    warranty = "" if s["slug"] in NO_WARRANTY else f"<p>{WARRANTY}</p>"
    faq = "\n".join(f"<div><h3>{escape(q)}</h3><p>{escape(a)}</p></div>" for q, a in s["faq"])
    body = f"""{nav}
<div class="wrap lead">
<div><h1>{escape(s["name"])} tại Hà Nội</h1><p>{escape(s["intro"])}</p>{ACTIONS}</div>
{picture(s["img"], s["alt"])}
</div>
<section class="light band"><div class="wrap two">
<div><h2>Khi nào cần làm?</h2><ul>{items("signs")}</ul></div>
<div><h2>HAILUX làm gì?</h2><ol>{items("work")}</ol></div>
</div></section>
<section class="band"><div class="wrap two">
<div><h2>Khi nào chưa nên làm?</h2><p>{escape(s["avoid"])}</p></div>
<div><h2>Chi phí tính thế nào?</h2>
<p>Chi phí tùy hãng, mẫu, chất liệu và mức độ hư hỏng. Bạn gửi 2–4 ảnh gồm toàn thân và cận cảnh chỗ cần xử lý, kỹ thuật viên sẽ báo hạng mục, chi phí và thời gian trước khi nhận làm.</p>{warranty}<p><a href="/bao-gia/">Cách chụp ảnh để nhận báo giá</a></p></div>
</div></section>
<section class="band" style="padding-top:0"><div class="wrap faq"><h2>Câu hỏi thường gặp</h2>
{faq}
</div></section>
<section class="band" style="padding-top:0"><div class="wrap"><h2>Dịch vụ liên quan</h2>
<ul class="list">{service_links([BY_SLUG[r] for r in s["related"]])}</ul></div></section>"""
    node = {"@type": "Service", "@id": SITE + path + "#service", "name": s["name"], "description": s["desc"],
            "url": SITE + path, "provider": {"@id": ORG["@id"]}, "areaServed": {"@type": "City", "name": "Hà Nội"}}
    return path, page(s["title"] + " | HAILUX", s["desc"], path, body, [ORG, node, crumb_node])


def services_index():
    path = "/dich-vu/"
    nav, crumb_node = crumbs([("Trang chủ", "/"), ("Dịch vụ", path)])
    desc = "Các dịch vụ spa và phục hồi đồ hiệu của HAILUX tại Hà Nội: vệ sinh túi, phục hồi màu, mạ khóa, dán seal, sơn viền, dựng form, sửa quai, thay da, dán đế giày."
    body = f"""{nav}
<div class="wrap" style="padding:32px 0 72px"><h1>Dịch vụ spa và phục hồi đồ hiệu</h1>
<p style="max-width:65ch;margin:24px 0 40px">Chọn tình trạng gần nhất với món đồ của bạn. Nếu chưa rõ cần làm gì, bạn cứ gửi ảnh để kỹ thuật viên xem giúp.</p>
<ul class="list">{service_links(SERVICES)}</ul>
<div style="margin-top:40px">{ACTIONS}</div></div>"""
    return path, page("Dịch vụ spa đồ hiệu, sửa túi hiệu tại Hà Nội | HAILUX", desc, path, body, [ORG, crumb_node])


def contact():
    path = "/lien-he/"
    nav, crumb_node = crumbs([("Trang chủ", "/"), ("Liên hệ", path)])
    desc = "HAILUX nhận sửa túi hiệu tại 110 Xã Đàn (Đống Đa) và Khu Đô Thị Tây Nam Linh Đàm, Hà Nội. Mở cửa 9:00–20:00 hằng ngày, hotline 0866 789 336."
    stores = "\n".join(
        f'<div><h2>{escape(s["name"])}</h2><p>{escape(address(s))}</p><p>Mở cửa 9:00–20:00 hằng ngày</p>'
        f'<a class="btn" href="{s["map"]}" target="_blank" rel="noopener">Chỉ đường</a></div>' for s in STORES)
    body = f"""{nav}
<div class="wrap lead">
<div><h1>Liên hệ và gửi túi đến HAILUX</h1><p>Gửi ảnh món đồ qua Zalo hoặc Facebook để được tư vấn, hoặc mang đến cửa hàng. Cửa hàng Xã Đàn ở khu vực Đống Đa, cửa hàng Linh Đàm ở khu vực Hoàng Mai. Bạn không cần đặt lịch trước.</p>
{ACTIONS}<p style="margin:20px 0 0;font-size:16px"><a href="{FACEBOOK}" target="_blank" rel="noopener">Nhắn qua Facebook</a></p></div>
{picture("cua-hang-hailux", "Không gian cửa hàng HAILUX với tranh treo tường và kệ túi")}
</div>
<section class="light band"><div class="wrap two">
{stores}
</div></section>
<section class="band"><div class="wrap faq"><h2>Không tiện đến cửa hàng?</h2>
<div><h3>Bạn ở Hà Nội</h3><p>Nhân viên HAILUX đến lấy đồ và giao lại tận nhà. Phí giao nhận được báo khi hẹn lịch.</p></div>
<div><h3>Bạn ở TP.HCM</h3><p>HAILUX có giao và nhận tại nhà. Bạn gửi ảnh và số điện thoại để nhân viên liên hệ.</p></div>
<div><h3>Bạn ở tỉnh khác</h3><p>Bạn gửi đồ qua chuyển phát hoặc xe khách ra Hà Nội, HAILUX gửi trả khi làm xong. Hãy gửi ảnh để được tư vấn trước khi gửi đồ.</p></div>
</div></section>"""
    return path, page("Liên hệ HAILUX: sửa túi hiệu Xã Đàn, Linh Đàm, Hà Nội", desc, path, body,
                      [ORG, *map(store_node, STORES), crumb_node])


def quote():
    path = "/bao-gia/"
    nav, crumb_node = crumbs([("Trang chủ", "/"), ("Báo giá", path)])
    desc = "Spa túi hiệu giá bao nhiêu? Chi phí tùy mẫu túi, chất liệu và mức hư hỏng. Xem cách chụp 2–4 ảnh gửi HAILUX qua Zalo để nhận báo giá trước khi làm."
    body = f"""{nav}
<div class="wrap lead">
<div><h1>Spa túi hiệu giá bao nhiêu?</h1>
<p>Chi phí tùy từng chiếc túi, nên HAILUX báo giá sau khi xem ảnh hoặc xem túi trực tiếp. Bạn gửi 2–4 ảnh qua Zalo, kỹ thuật viên sẽ báo hạng mục, chi phí và thời gian trước khi nhận làm.</p>{ACTIONS}</div>
{picture("van-da-duong-chi", "Cận cảnh vân da và đường chỉ trên túi da nâu")}
</div>
<section class="light band"><div class="wrap two">
<div><h2>Chụp ảnh thế nào?</h2><ol><li>Một ảnh toàn thân túi, chụp thẳng mặt trước</li><li>Ảnh cận từng chỗ cần xử lý</li><li>Ảnh góc, quai hoặc khóa nếu có hư hỏng</li><li>Chụp ở nơi đủ sáng tự nhiên, không dùng bộ lọc màu</li></ol></div>
<div><h2>Gửi kèm thông tin gì?</h2><ul><li>Hãng và mẫu túi, nếu bạn biết</li><li>Tình trạng và điều bạn muốn làm</li><li>Túi đã từng sửa hoặc sơn lại chưa</li><li>Ngày bạn cần dùng túi, nếu gấp</li></ul></div>
</div></section>
<section class="band"><div class="wrap two">
<div><h2>Điều gì quyết định chi phí?</h2><ul><li>Kích thước và mẫu túi</li><li>Loại da, vải hoặc kim loại</li><li>Mức độ và số chỗ hư hỏng</li><li>Có phải tháo túi hay thay vật liệu không</li></ul></div>
<div><h2>Bảo hành</h2><p>{WARRANTY}</p><h2>Không có ảnh thì sao?</h2><p>Bạn mang túi đến 110 Xã Đàn hoặc cơ sở Tây Nam Linh Đàm, không cần đặt lịch trước. Xem <a href="/lien-he/">địa chỉ và chỉ đường</a>.</p></div>
</div></section>
<section class="band" style="padding-top:0"><div class="wrap"><h2>Chọn dịch vụ</h2><ul class="list">{service_links(SERVICES)}</ul></div></section>"""
    return path, page("Spa túi hiệu giá bao nhiêu? Cách nhận báo giá | HAILUX", desc, path, body, [ORG, crumb_node])


def about():
    path = "/gioi-thieu/"
    nav, crumb_node = crumbs([("Trang chủ", "/"), ("Giới thiệu", path)])
    desc = "HAILUX là xưởng spa và phục hồi đồ hiệu tại Hà Nội, thành lập năm 2023, người sáng lập Tống Minh Hải. Tôn chỉ: giữ trọn giá trị nguyên bản."
    body = f"""{nav}
<div class="wrap lead">
<div><h1>HAILUX, xưởng phục hồi đồ hiệu tại Hà Nội</h1>
<p>HAILUX do ông Tống Minh Hải sáng lập năm 2023, bắt đầu với 3 người và hiện có 15 chuyên gia. Tôn chỉ của xưởng là “Giữ trọn giá trị nguyên bản”.</p>{ACTIONS}</div>
{picture("xuong-phuc-hoi-tui-hailux", "Thợ HAILUX đang phục hồi túi trong xưởng")}
</div>
<section class="light band"><div class="wrap two">
<div><h2>Cách HAILUX làm việc</h2><ul><li>Kỹ thuật viên xem ảnh hoặc xem túi trực tiếp trước khi tư vấn</li><li>Báo hạng mục, chi phí và thời gian trước khi nhận làm</li><li>Chỉ can thiệp trong vùng bị lỗi, giữ nguyên màu chỉ của túi</li><li>Kiểm tra tổng thể trước khi giao lại</li><li>{WARRANTY}</li></ul></div>
<div><h2>Đội ngũ</h2><p>Các nghệ nhân có 5–10 năm kinh nghiệm, phụ trách những phần việc khác nhau: vệ sinh, xử lý bề mặt da, may và kết cấu, kim loại.</p><p>{INDEPENDENT}</p></div>
</div></section>
<section class="band"><div class="wrap"><h2>Dịch vụ</h2><ul class="list">{service_links(SERVICES)}</ul></div></section>"""
    return path, page("Giới thiệu HAILUX, xưởng phục hồi đồ hiệu tại Hà Nội", desc, path, body, [ORG, crumb_node])


def home():
    html = (ROOT / "src/home.html").read_text(encoding="utf-8")
    parts = {
        "{{head}}": head("Spa túi hiệu Hà Nội, phục hồi đồ hiệu | HAILUX",
                         "HAILUX nhận spa, phục hồi và sửa túi hiệu tại Hà Nội: vệ sinh, xử lý trầy xước, phục hồi màu, mạ khóa, dựng form. 110 Xã Đàn và Tây Nam Linh Đàm.", "/"),
        "{{jsonld}}": jsonld(ORG, WEBSITE, *map(store_node, STORES)),
        "{{social}}": SOCIAL,
        "{{services}}": "\n".join(f'<li><a href="/{s["slug"]}/">{escape(s["name"])}<span aria-hidden="true">→</span></a></li>' for s in SERVICES),
    }
    for key, value in parts.items():
        assert html.count(key) == 1, key
        html = html.replace(key, value)
    return "/", html


def not_found():
    body = """<div class="wrap" style="padding:96px 0"><h1>Không tìm thấy trang</h1>
<p style="margin:24px 0">Đường dẫn này không còn hoặc bị gõ sai.</p><a class="btn main" href="/">Về trang chủ</a></div>"""
    html = page("Không tìm thấy trang | HAILUX", "Trang không tồn tại.", "/404.html", body, [ORG])
    return html.replace('<link rel="canonical" href="https://hailux.vn/404.html">', '<meta name="robots" content="noindex">')


def main():
    pages = [home(), services_index(), *map(service_page, SERVICES), quote(), about(), contact()]
    for path, html in pages:
        target = OUT / path.strip("/") / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(html, encoding="utf-8")
    (OUT / "404.html").write_text(not_found(), encoding="utf-8")
    urls = "\n".join(f"  <url><loc>{SITE}{path}</loc></url>" for path, _ in pages)
    (OUT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n', encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
    print(f"Đã dựng {len(pages)} trang vào {OUT}")


if __name__ == "__main__":
    main()
