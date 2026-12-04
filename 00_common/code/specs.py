import re

INTEL = re.compile(r'\b(i[3579])[\s-]?(\d{4,5})([a-z]\d|[a-z]{0,2}?)(?=cpu\b|[^a-z0-9]|$)', re.I)
BARE_LOW = re.compile(r'\b([jn]\d{4}|n[1-3]\d{2}|[ewlx]\d{4}|[ewx]\d-\d{4}(?:\s?v\d)?)\b', re.I)
INTEL_OTHER = re.compile(r'\b(celeron|pentium(?: gold| silver)?|core 2 (?:duo|quad)|xeon)\s*(?:processor\s*)?([a-z]{0,2}\d{3,4}[a-z]{0,2}(?:\s?v\d)?)\b', re.I)
XEON_E = re.compile(r'\b(e[357])[\s-]?(\d{4})\s?(v\d)?\b', re.I)
RYZEN = re.compile(r'\bryzen\s?([3579])\s?(pro\s?)?(\d{4})([a-z]{0,2})\b', re.I)
AMD_APU = re.compile(r'\b(a(?:4|6|8|10|12))[\s-](\d{4})([a-z]?)\b', re.I)
AMD_GX = re.compile(r'\b(gx|ge|g)-(\d{3,4})([a-z]{0,2})\b', re.I)
GPU = re.compile(r'\b(gtx|rtx|gt|quadro\s?(?:p|t|k|rtx\s?a?)?|rx|radeon\s?(?:pro\s?)?(?:wx|r[579]|hd)?|nvs|firepro\s?w?)\s?-?(\d{3,4})\s?(ti|super|xt)?\b', re.I)
RAM = re.compile(r'\b(\d{1,3})\s?gb\s?(?:of\s)?(?:ram|ddr\d?l?|memory|mem|sodimm)\b|\b(?:ram|memory)\s?[:\-]?\s?(\d{1,3})\s?gb\b', re.I)
STORE = re.compile(r'\b(\d{1,4}(?:\.\d)?)\s?(gb|tb)\s?(?:m\.?2\s?)?(?:nvme\s?)?(ssd|hdd|nvme|hard drive|emmc|m\.2|sata)\b|\b(ssd|hdd|nvme)\s?[:\-]?\s?(\d{1,4})\s?(gb|tb)\b', re.I)
BARE_GB = re.compile(r'\b(\d{1,2})\s?gb\b(?!\s?(?:m\.?2\s?)?(?:nvme\s?)?(?:ssd|hdd|nvme|hard|emmc|m\.2|sata|storage|flash|drive|sd\b))', re.I)
ACC = re.compile(r'\b(?:palm\s?rest|keyboard|touchpad|bracket|caddy|mount|dock|docking|hub|privacy screen|screen protector|sleeve|bag|case for|laptop case|feet|rubber|screw|shell only|controller|nic|network card|daughter\s?board|riser|fan|heat\s?sink|battery only|charger only|power supply only|psu only|cable|adapter port|enclosure|motherboard|logic board|lcd|hinge|bezel only|cover only|stand only|cib|game disc|vesa|module|speakers?|trackpoint|caps|button|empty|box only|packaging|io card|serial card|wifi card|antenna|webcam|camera|replacement|skin|sticker|decal)\b|\(\s*(?:microsoft|sony|nintendo)[^)]*\d{4}\s*\)', re.I)
MACHINE = re.compile(r'\b(?:laptops?|notebooks?|desktops?|pcs?|computers?|workstations?|servers?|towers?|sff|usff|mini|micro|tiny|thin ?clients?|chromebooks?|chromebox|macbook|mac ?mini|imac|mac ?pro|nuc\w*|veriton|aspire|pavilion|envy|omen|legion|mff|mt|dt|optiplex|thinkcentre|elitedesk|prodesk|elitebook|probook|zbook|precision|latitude|vostro|inspiron|thinkpad|ideapad|ideacentre|thinkstation|poweredge|proliant|primergy|supermicro server|wyse|igel|t6[0-9]0|raspberry ?pi|orange ?pi|rock ?pi|odroid|jetson|beelink|minisforum|gmktec|zotac|acemagic|trigkey|chuwi|geekom|consoles?|playstation|ps[2-5]|xbox|wii|nintendo|switch|steam deck|all[- ]in[- ]one|aio|barebones?|surface (?:pro|laptop|go))\b', re.I)
MODEL = re.compile(r'\b(?:optiplex|thinkcentre|elitedesk|prodesk|elitebook|probook|zbook|precision|latitude|vostro|inspiron|thinkpad|ideapad|ideacentre|thinkstation|poweredge|proliant|primergy|veriton|pavilion|envy|nuc\w*|mac ?mini|imac|macbook|chromebook|wyse|consoles?|playstation|ps[2-5]|xbox|wii|nintendo|beelink|minisforum|acemagic|raspberry ?pi)\b|\b[a-z]\d{2,3}[a-z]{0,2}\b(?=.*\b(?:sff|mff|usff|tiny|mini|tower|dt|mt)\b)', re.I)
CPU_ONLY = re.compile(r'\b(?:cpus?|processors?|sr[0-9a-z]{3})\b', re.I)
COMPAT = re.compile(r'\b(?:for|compatible with|fits|replacement for)\s+(?:the\s+|an?\s+)?(?:dell|hp|lenovo|apple|acer|asus|msi|optiplex|thinkcentre|thinkpad|elitedesk|prodesk|macbook|mac|imac|xbox|ps[2-5]|playstation|nintendo|wii|raspberry|poweredge|proliant|laptops?|desktops?|pcs?|servers?)\b', re.I)
NO_STORE = re.compile(r'\bno\s?(?:hdd|ssd|hard drive|storage|drive|hd)\b|\bwithout (?:hdd|ssd|hard drive|storage)\b|\bbarebones?\b', re.I)
NO_RAM = re.compile(r'\bno\s?(?:ram|memory)\b|\bbarebones?\b', re.I)
PARTS = re.compile(r'\b(?:cpu|processor)\s*(?:only|processor)?\s*(?:\*\w+)?\s*$|\bcpu processor\b|\bserver cpu\b|\bprocessor only\b|\bheatsink\b|\bfor parts\b|\bnot working\b|\bas[\s-]is\b|\bno power\b|\bparts only\b|\bbroken\b|\bmotherboard only\b|\bcase only\b', re.I)
LOT = re.compile(r'\blot of\s?\(?(\d{1,2})\)?|^\s*\(?(\d{1,2})\)?\s?-?\s?lot\b|\blot\s?\(?(\d{1,2})\)?\b(?!\s?gb)|^\s*\(?(\d{1,2})\)?\s?(?:x\b|pcs\b|pieces\b|units\b)|\b(\d{1,2})\s?(?:pcs|pieces|units)\b', re.I)
SOCKETS = re.compile(r'\b(?:2\s?x|dual|two|\(2\)|x2)\s?(?:intel\s?)?(?:xeon\s?)?(?:e5|e7|cpu|processors?|xeon|silver|gold|\d+[\s-]?core)', re.I)
TESTED = re.compile(r'\btested\b|\bpowers? on\b|\bboots? to bios\b|\bposts?\b|\bno (?:hdd|ssd|hard drive|power (?:cord|adapter|supply)|ac adapter|os)\b|\bmissing (?:hard drive|power cord|adapter)', re.I)
LOCKED = re.compile(r'\bbios lock|\bbios password|\bcomputrace|\bmanaged by\b|\bactivation lock', re.I)

FORM = [
    ('Rack server', r'\b(poweredge r\d|proliant dl|supermicro|rack ?mount|\b[124]u\b)'),
    ('Tower server / workstation', r'\b(poweredge t\d|proliant ml|thinkstation|precision t\d|hp z\d{3}|\bz[468][24]0\b)'),
    ('Tiny / Micro', r'\b(m\d{2,3}q|tiny|micro|usff|mini\b|mini\s?pc|\bdm\b|nuc|1l\b|desktop mini|mini desktop)'),
    ('Thin client', r'\b(thin client|wyse|t[56]\d0\b|t[67]40|igel|hp t\d{3}|zbox)'),
    ('SFF', r'\b(sff|small form factor|\bsf\b|slim)'),
    ('Tower', r'\b(tower|\bmt\b|mini tower|midtower|mid tower|\bdt\b|desktop tower|workstation)'),
    ('All-in-one', r'\b(all[\s-]in[\s-]one|aio)\b'),
    ('Laptop', r'\b(laptop|notebook|thinkpad|latitude|elitebook|probook|chromebook)'),
    ('Console', r'\b(wii|ps3|ps4|playstation|xbox|switch|gamecube)'),
    ('Single-board', r'\b(raspberry pi|orange pi|rock pi|odroid|jetson)'),
]
BRANDS = [('Lenovo', r'lenovo|thinkcentre|thinkpad|thinkstation'), ('HP', r'\bhp\b|hewlett|elitedesk|prodesk|elitebook|probook|z2\b'),
          ('Dell', r'\bdell\b|optiplex|latitude|precision|wyse'), ('Apple', r'\bmac ?mini\b|\bimac\b|\bmacbook\b|\bapple\b'),
          ('Intel', r'\bnuc\b'), ('Fujitsu', r'fujitsu|esprimo'), ('Acer', r'\bacer\b|veriton'), ('Asus', r'\basus\b'),
          ('Nintendo', r'nintendo|\bwii\b'), ('Sony', r'playstation|\bps[34]\b'), ('Microsoft', r'xbox|surface'),
          ('Raspberry Pi', r'raspberry pi')]


def cpu_key(text):
    t = text.lower()
    m = INTEL.search(t)
    if m:
        return '%s-%s%s' % (m.group(1), m.group(2), m.group(3))
    m = RYZEN.search(t)
    if m:
        return 'ryzen %s %s%s%s' % (m.group(1), 'pro ' if m.group(2) else '', m.group(3), m.group(4))
    m = XEON_E.search(t)
    if m:
        return '%s-%s%s' % (m.group(1), m.group(2), (' ' + m.group(3)) if m.group(3) else '')
    m = INTEL_OTHER.search(t)
    if m:
        fam = m.group(1).split()[0]
        return '%s %s' % (fam, m.group(2).replace(' ', ''))
    m = AMD_APU.search(t)
    if m:
        return '%s-%s%s' % (m.group(1), m.group(2), m.group(3))
    m = AMD_GX.search(t)
    if m and ('amd' in t or 'gx-' in t):
        return '%s-%s%s' % (m.group(1), m.group(2), m.group(3))
    m = BARE_LOW.search(t)
    if m:
        return m.group(1).replace('  ', ' ')
    return None


def gpu_key(text):
    m = GPU.search(text.lower())
    if not m:
        return None
    fam = re.sub(r'\s+', ' ', m.group(1).strip())
    fam = {'radeon': 'radeon', 'radeon pro': 'radeon pro'}.get(fam, fam)
    return '%s %s%s' % (fam, m.group(2), (' ' + m.group(3)) if m.group(3) else '')


def igpu_name(cpu, title):
    if not cpu:
        return None
    t = title.lower()
    m = re.match(r'i[3579]-(\d{4,5})([a-z]*)', cpu)
    if m:
        d, suffix = m.group(1), m.group(2)
        gen = int(d[0]) if len(d) == 4 else int(d[:2])
        if 'f' in suffix:
            return None
        table = {2: 'intel hd 2000', 3: 'intel hd 2500', 4: 'intel hd 4600', 5: 'intel hd 5500', 6: 'intel hd 530', 7: 'intel hd 630',
                 8: 'intel uhd 630', 9: 'intel uhd 630', 10: 'intel uhd 630', 11: 'intel uhd 750', 12: 'intel uhd 770', 13: 'intel uhd 770', 14: 'intel uhd 770'}
        return table.get(gen)
    if cpu.startswith('ryzen') and re.search(r'\d{4}g', cpu):
        return 'radeon vega 11' if cpu.startswith('ryzen 5') else 'radeon vega 8'
    if cpu.startswith(('celeron', 'pentium')):
        return 'intel uhd 600' if re.search(r'j4|n4|j5|n5', cpu) else 'intel hd 510'
    return None


def igpu_key(name):
    t = name.lower().replace('graphics', '').replace('(r)', '')
    t = re.sub(r'\s+', ' ', t).strip()
    m = re.match(r'intel (u?hd) (\d{3,4})$', t)
    if m:
        return 'intel %s %s' % (m.group(1), m.group(2))
    m = re.match(r'radeon (?:rx )?vega (\d+)$', t)
    if m:
        return 'radeon vega %s' % m.group(1)
    return None


def first(pattern_list, text):
    for name, pat in pattern_list:
        if re.search(pat, text, re.I):
            return name
    return 'Other'


def ram_gb(text):
    if NO_RAM.search(text):
        return 0
    vals = [int(a or b) for a, b in RAM.findall(text)]
    vals = [v for v in vals if 1 <= v <= 256]
    if vals:
        return max(vals)
    bare = [int(x) for x in BARE_GB.findall(text)]
    bare = [v for v in bare if v in (2, 4, 6, 8, 12, 16, 24, 32, 48, 64)]
    return max(bare) if bare else None


def storage(text):
    if NO_STORE.search(text):
        return 0, None
    total, kinds = 0.0, []
    for a, u, k, k2, b, u2 in STORE.findall(text):
        n, unit, kind = (a, u, k) if a else (b, u2, k2)
        gb = float(n) * (1000 if unit.lower() == 'tb' else 1)
        if gb < 8 or gb > 20000:
            continue
        total += gb
        kinds.append('SSD' if kind.lower() in ('ssd', 'nvme', 'm.2', 'emmc') else 'HDD' if kind.lower() in ('hdd', 'hard drive') else kind.upper())
    return (total or None), ('/'.join(sorted(set(kinds))) or None)


def parse(title, extra=''):
    text = title + ' ' + extra
    cpu = cpu_key(text)
    gpu = gpu_key(text)
    gb, kind = storage(text)
    ram = ram_gb(text)
    bare = sorted({int(x) for x in BARE_GB.findall(text)})
    if gb is None and not RAM.search(text) and len(bare) >= 2 and bare[-1] >= 16:
        ram, gb, kind = bare[0], float(bare[-1]), None
    return {'cpu_key': cpu, 'gpu_key': gpu, 'igpu': igpu_name(cpu, text) if not gpu else None, 'ram_gb': ram,
            'storage_gb': gb, 'storage_kind': kind, 'form': first(FORM, text), 'brand': first(BRANDS, text),
            'qty': lot(title), 'sockets': 2 if SOCKETS.search(text) else 1, 'parts': bool(PARTS.search(text)), 'tested': bool(TESTED.search(text)), 'locked': bool(LOCKED.search(text))}


def lot(title):
    m = LOT.search(title)
    if not m:
        return 1
    n = int(next(g for g in m.groups() if g))
    return n if 2 <= n <= 50 else 1
