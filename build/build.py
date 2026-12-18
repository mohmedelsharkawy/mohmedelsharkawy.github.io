#!/usr/bin/env python3
"""Builds the three pages of the site from the data in this folder.

    python3 build/build.py

Writes index.html, publications/index.html, cv/index.html and the drawn
thumbnails in assets/papers/. Needs only the Python standard library.

To change the site:
  * publication list ........ build/pubs.json
  * papers on the home page . SELECTED below (thumbnail: put a .jpg/.png in
    assets/papers/ and name it in "img")
  * biography, education, experience, awards: the text blocks below
"""
import html
import json
import math
import os
import random
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSS_VERSION = __import__('hashlib').md5(open(os.path.join(ROOT, 'assets', 'css', 'site.css'), 'rb').read()).hexdigest()[:8]
PUBS = json.load(open(os.path.join(ROOT, 'build', 'pubs.json'), encoding='utf8'))

ME = 'Elsharkawy'
NAME = 'Mohamed Elsharkawy'
ROLE = 'PhD Student in Computer Science &amp; Engineering, University of Louisville'
ROLE2 = 'Assistant Lecturer, Information Technology Department, Mansoura University'
EMAIL = 'mohamed.elsharkawy@louisville.edu'
SCHOLAR = 'https://scholar.google.com/citations?user=IknnHU4AAAAJ&amp;hl=en'
LINKEDIN = 'https://www.linkedin.com/in/mohamed-elsharkawy-740b4697/'
GITHUB = 'https://github.com/mohmedelsharkawy'
ORCID = 'https://orcid.org/0000-0001-9242-9709'
RGATE = 'https://www.researchgate.net/profile/Mohamed-Elsharkawy-11'
CV_PDF = '/assets/files/elsharkawycv.pdf'
SITE = 'https://mohmedelsharkawy.github.io'
UPDATED = 'December 2026'

# ------------------------------------------------------- order of the lists
# Publications are listed journal articles first, then conference papers, each
# ordered by the standing of the venue (impact factor and reputation in medical
# imaging; Google Scholar h5-index for the conferences), then newest first.
# Edit these two lists to change the order.
JOURNAL_ORDER = ['Artificial Intelligence Review', 'IEEE Journal of Biomedical and Health Informatics',
                 'Artificial Intelligence in Medicine', 'American Journal of Ophthalmology', 'Medical Physics',
                 'Scientific Reports', 'IEEE Access', 'Sensors', 'Diagnostics', 'Applied Sciences',
                 'Mansoura Engineering Journal']
CONFERENCE_ORDER = ['IEEE International Conference on Acoustics, Speech and Signal Processing (ICASSP)',
                    'IEEE International Conference on Image Processing (ICIP)',
                    'International Conference on Pattern Recognition (ICPR)',
                    'IEEE International Symposium on Biomedical Imaging (ISBI)']
TYPE_ORDER = ['journal', 'conference', 'chapter', 'patent', 'abstract', 'preprint']


def standing(p):
    """Sort key: type, standing of the venue, then newest first."""
    lst = JOURNAL_ORDER if p['type'] == 'journal' else CONFERENCE_ORDER if p['type'] == 'conference' else []
    rank = lst.index(p['venue']) if p['venue'] in lst else len(lst)
    date = p.get('date') or f"{p['year']}-01-01"
    if p['type'] == 'patent':                       # granted patents before applications
        rank = 1 if 'Application' in p['venue'] else 0
    return (TYPE_ORDER.index(p['type']), rank, ''.join(chr(255 - ord(c)) for c in date))


# ---------------------------------------------------------------- home page
# Papers shown on the home page (journal articles first, ordered by standing()). "key" is the DOI (or the URL
# for work without one). "img" is a file in assets/papers/; when "tile" is
# given instead, a simple drawing is generated (see the tile_* functions).
SELECTED = [
    dict(key='10.1007/s10462-024-10883-3', venue='Artificial Intelligence Review 2024',
         tile=dict(kind='review', name='AMD review', sub='Survey · fundus + OCT', seed=8, pal='warm')),
    dict(key='10.1016/j.artmed.2025.103221', venue='Artificial Intelligence in Medicine 2025',
         tile=dict(kind='review', name='DR review', sub='Survey · OCT, OCTA, fundus', seed=40, pal='blue')),
    dict(key='10.1007/978-3-032-31438-3_40', venue='ICPR 2026',
         tile=dict(kind='graph', name='EG-SPXNet', sub='Graph · retinal grading', seed=11)),
    dict(key='10.1109/icassp55912.2026.11462802', venue='ICASSP 2026',
         tile=dict(kind='fundus', name='F2G-AMD', sub='Fundus · AMD', seed=5)),
    dict(key='10.1109/isbi61048.2026.11515452', venue='ISBI 2026',
         tile=dict(kind='oct', name='ProtoStage-NET', sub='OCT · AMD grading', seed=21, pal='warm', drusen=True)),
    dict(key='10.1007/978-3-032-31452-9_20', venue='ICPR 2026',
         tile=dict(kind='graph', name='', sub='OCT supergraph · DR', seed=4, pal='violet')),
    dict(key='10.1109/icip55913.2025.11084526', venue='ICIP 2025',
         tile=dict(kind='oct', name='CrossDR', sub='2D + 3D OCT · DR', seed=7, pal='blue')),
    dict(key='10.1109/access.2025.3609175', venue='IEEE Access 2025',
         tile=dict(kind='oct', name='Fused-AETNet', sub='OCT biomarkers · DR', seed=33, pal='teal')),
    dict(key='10.1109/isbi60581.2025.10980790', venue='ISBI 2025',
         tile=dict(kind='oct', name='OCT-Trans', sub='OCT · transformer', seed=14, pal='violet')),
    dict(key='10.1109/isbi60581.2025.10980677', venue='ISBI 2025',
         tile=dict(kind='oct', name='ISGM-DR', sub='3D OCT · DR diagnosis', seed=9, pal='blue')),
    dict(key='10.1007/978-3-031-78198-8_20', venue='ICPR 2024',
         tile=dict(kind='oct', name='TransNetOCT', sub='3D OCT · segmentation', seed=3, pal='layers')),
    dict(key='10.1109/jbhi.2024.3355329', venue='IEEE Journal of Biomedical and Health Informatics 2024',
         tile=dict(kind='oct', name='', sub='OCT · explainable AMD', seed=18, pal='warm', drusen=True)),
    dict(key='10.3390/diagnostics12020461', venue='Diagnostics 2022', img='diagnostics2022.jpg'),
    dict(key='10.1038/s41598-021-91305-0', venue='Scientific Reports 2021', img='scirep2021_cxr.jpg'),
    dict(key='10.1038/s41598-021-83735-7', venue='Scientific Reports 2021', img='scirep2021_oct.jpg'),
    dict(key='10.1016/j.ajo.2020.01.016', venue='American Journal of Ophthalmology 2020',
         tile=dict(kind='oct', name='', sub='OCT + OCTA · DR', seed=27, pal='teal')),
]

ABOUT = f"""
      <p>
        I’m Mohamed Elsharkawy, a PhD student in Computer Science and Engineering at the
        <a href="https://louisville.edu/" target="_blank" rel="noopener">University of Louisville</a> and an Assistant
        Lecturer in the Information Technology Department at
        <a href="https://www.mans.edu.eg/en" target="_blank" rel="noopener">Mansoura University</a>, Egypt.
        I build reliable and explainable AI for medical imaging, with a focus on the retina.
      </p>
      <p>
        My research turns retinal scans into clinically meaningful decisions. I design transformer, graph-based and
        foundation models that segment the retinal layers in 3D optical coherence tomography (OCT) and grade diabetic
        retinopathy and age-related macular degeneration from OCT, OCT angiography and fundus images, with explanations
        that clinicians can check: a biomarker-based, clinically explainable AMD grading system (IEEE JBHI), 2D–3D
        cross-attention for diabetic retinopathy (ICIP), and interpretable superpixel graph networks (ICPR). Beyond the
        eye, I have worked on lung assessment for COVID-19 from CT and chest X-ray, which led to two granted U.S. patents,
        and on breast and thyroid cancer imaging; a further U.S. patent application, on AMD detection and grading, was
        published in 2026.
      </p>
      <p>
        I have authored or co-authored more than 50 peer-reviewed publications, including articles in
        <em>Artificial Intelligence Review</em>, <em>IEEE Journal of Biomedical and Health Informatics</em>,
        <em>Artificial Intelligence in Medicine</em>, <em>American Journal of Ophthalmology</em>, <em>Medical Physics</em>
        and <em>Scientific Reports</em>, and papers at ICASSP, ICIP, ICPR and ISBI. I also serve as a peer reviewer for
        <em>IEEE Transactions on Medical Imaging</em>, <em>Medical Image Analysis</em> and other journals and conferences.
        My work has been recognized with the University of Louisville Exemplary Research Scholarship Award (2023, 2024),
        two Research!Louisville awards and Mansoura University’s Best Master’s Dissertation Award.
      </p>"""

# Recent news (newest first): (month and year, text). Keep it short.
NEWS = [
    ('Oct 2026', 'U.S. patent application on the detection and grading of age-related macular degeneration published (US&nbsp;2026/0311875&nbsp;A1).'),
    ('Aug 2026', 'Two papers at ICPR 2026: <em>EG-SPXNet</em>, interpretable superpixel graph networks for retinal disease grading, and supergraph attention for multimodal diabetic retinopathy classification from OCT.'),
    ('May 2026', '<em>F2G-AMD</em>, feature-to-graph affinity for AMD grading from fundus images, at ICASSP 2026.'),
    ('Apr 2026', '<em>ProtoStage-NET</em>, a clinically guided foundation model with prototypical learning, and a layer-aware OCT screening model for diabetic retinopathy at ISBI 2026.'),
    ('Apr 2026', 'Review on explainable AI for glaucoma detection and classification in <em>Artificial Intelligence Review</em>.'),
    ('Dec 2025', 'U.S. Patent 12,512,222, <em>Assessment of pulmonary function in coronavirus patients</em>, granted.'),
    ('Oct 2025', 'Review on AI for diagnosing and grading diabetic retinopathy in <em>Artificial Intelligence in Medicine</em>.'),
    ('Sep 2025', '<em>CrossDR</em>, 2D–3D cross-attention for diabetic retinopathy classification, at ICIP 2025.'),
]

EDUCATION = [
    ('Ph.D. in Computer Science and Engineering', 'University of Louisville, USA (2023–Present)',
     ['Research: explainable deep learning for retinal OCT, OCT angiography and fundus imaging']),
    ('M.Sc. in Computer Science', 'University of Louisville, USA, and Mansoura University, Egypt, joint program (2016–2022)',
     ['Thesis: “Role of Machine Learning in Early Detection of Retinal Diseases”',
      'Best Dissertation Award (Master’s), Mansoura University']),
    ('B.Sc. in Information Technology', 'Mansoura University, Egypt (2011–2015)',
     ['Distinction with Degree of Honor (90.2%), ranked 1st of 160 students',
      'Senior project: “Smart Intensive Care Unit”']),
]

EXPERIENCE = [
    ('University of Louisville', 'https://louisville.edu/', [
        ('Doctoral Researcher',
         ['Develop end-to-end deep learning pipelines for retinal disease detection and grading, from preprocessing and training to baseline comparisons, ablation studies, statistical evaluation and visual explanation.',
          'Co-developed a clinically explainable AI system for grading age-related macular degeneration: 90.82% accuracy on 1,285 OCT images (IEEE JBHI 2024).',
          'Developed CrossDR, which combines 2D slice features and 3D context through cross-attention: 94.0% accuracy on 481 volumetric OCT scans (ICIP 2025).',
          'Built OCT-Trans, a transformer that integrates structural and texture biomarkers: 96.68% accuracy and 96.12% F1 in a 541-patient study (ISBI 2025).',
          'Developed TransNetOCT for prior-shape-guided 3D-OCT retinal-layer segmentation (ICPR 2024) and ISGM-DR for slice-guided diagnosis (ISBI 2025), and led the development of Fused-AETNet for diabetic retinopathy classification (IEEE Access 2025).',
          'Mentor graduate and undergraduate researchers in reproducible machine learning, Git, Python and scientific writing.'],
         'January 2023–Present'),
        ('Graduate Teaching Assistant, Department of Bioengineering',
         'Lab and tutorial sessions for Bioengineering Measurements, Biosystems &amp; Signals, and Computer Tools for Medical Image Analysis.',
         'January 2023–Present'),
    ]),
    ('University of Louisville &amp; Mansoura University', None, [
        ('Graduate Researcher, Joint M.Sc. Program',
         ['Designed a 3D-OCT diagnostic framework using higher-order spatial appearance modeling for early detection of diabetic retinopathy (Diagnostics and ISBI 2022).',
          'Co-developed retinal-layer segmentation and chest X-ray feature-analysis methods (Medical Physics and Scientific Reports 2021).'],
         '2019–2022'),
    ]),
    ('Mansoura University', 'https://www.mans.edu.eg/en', [
        ('Assistant Lecturer, Information Technology Department',
         'Lab and tutorial sessions for Logic Circuits, Electronics Fundamentals, Network Programming, Object-Oriented Programming, Mobile Computing, Fundamentals of Programming and Fundamentals of Statistics, for cohorts of 100+ students. Mentored computer vision and machine learning capstone projects and co-supervised joint M.Sc. research with the University of Louisville on retinal disease detection.',
         'March 2015–Present'),
    ]),
]

AWARDS = [
    ('Exemplary Research Scholarship Award', 'University of Louisville', 'April 2024'),
    ('Second Place, Doctoral Engineering Student Awards', 'Research!Louisville', 'October 2023'),
    ('Best Dissertation Award (Master’s)', 'Mansoura University', 'July 2023'),
    ('Exemplary Research Scholarship Award', 'University of Louisville', 'April 2023'),
    ('Finalist, Three Minute Thesis (3MT)', 'University of Louisville', '2023'),
    ('Second Place, Master Engineering Student Awards', 'Research!Louisville', 'September 2021'),
    ('Ranked first with honors in the B.Sc. class', 'Mansoura University', '2015'),
    ('College excellence award in all four undergraduate years', 'Mansoura University', '2011–2015'),
]

REVIEWING = ['IEEE Transactions on Medical Imaging', 'Medical Image Analysis',
             'IEEE Journal of Biomedical and Health Informatics', 'Scientific Reports', 'Artificial Intelligence in Medicine',
             'Artificial Intelligence Review', 'Computers in Biology and Medicine', 'PLOS ONE', 'ISA Transactions',
             'IEEE Access', 'Diagnostics', 'MICCAI', 'ISBI', 'ICPR']

PROFILES = [('Google Scholar', SCHOLAR), ('ORCID', ORCID),
            ('Scopus', 'https://www.scopus.com/authid/detail.uri?authorId=57217217044'),
            ('ResearchGate', RGATE),
            ('Web of Science', 'https://publons.com/researcher/2993425/mohamed-elsharkawy/'),
            ('Loop', 'https://loop.frontiersin.org/people/1018324/overview'),
            ('Mansoura University profile', 'https://mymans.mans.edu.eg/cv/4ce56d50-10b2-11ec-8d2b-a1fabb74302b/2'),
            ('LinkedIn', LINKEDIN), ('GitHub', GITHUB)]

TYPE_LABEL = {'journal': 'Journal', 'conference': 'Conference', 'chapter': 'Book chapter',
              'patent': 'Patent', 'abstract': 'Abstract', 'preprint': 'Preprint'}


# ------------------------------------------------------------------ helpers
def esc(s):
    return html.escape(s.replace('‐', '-'), quote=True)


def authors_html(names, limit=None):
    out = []
    shown = names if not limit or len(names) <= limit else names[:limit]
    for n in shown:
        e = esc(n)
        out.append(f'<strong>{e}</strong>' if ME in n else e)
    s = ', '.join(out)
    if shown is not names:
        s += ', et al.'
    return s


def title_html(p):
    """Title of a list entry, linked when the entry has a URL."""
    if p.get('url'):
        return f'<a class="pub-title" href="{esc(p["url"])}" target="_blank" rel="noopener">{esc(p["title"])}</a>'
    return f'<span class="pub-title">{esc(p["title"])}</span>'


def by_key(key):
    for p in PUBS:
        if p.get('doi') == key or p.get('url') == key:
            return p
    raise KeyError(key)


def venue_line(p):
    """Venue text for the full list."""
    v = f'<em>{esc(p["venue"])}</em>'
    if p['type'] == 'chapter':
        v = 'In: ' + v
    bits = [v]
    if p.get('details'):
        bits.append(esc(p['details']))
    if p['type'] != 'patent':
        bits.append(str(p['year']))
    return ', '.join(bits) + '.'


# ----------------------------------------------------- generated thumbnails
PALETTES = {
    'layers': ['#8ecae6', '#5b9bd5', '#7b8fd4', '#a78bca', '#d98bb0', '#e8a87c', '#e6c86e', '#9fd0a5', '#7fbfb5', '#a3acc2'],
    'blue':   ['#cfe3f7', '#a9cdf0', '#84b5e6', '#629dda', '#4585cb', '#346fb5', '#2b5d9b', '#5d8fd0', '#8fb6e3', '#c0d7f0'],
    'teal':   ['#d3efe9', '#a9dfd4', '#7fcdbf', '#5ab9aa', '#3ea394', '#2f8b7f', '#27756c', '#58ad9f', '#8fcbc0', '#c2e5de'],
    'violet': ['#e3dcf5', '#cbbfec', '#b3a2e2', '#9b87d6', '#846dc8', '#7059b4', '#5f4a9c', '#8d78cc', '#b3a4e0', '#d6cdf0'],
    'warm':   ['#fbe3c4', '#f7cf9c', '#f2b978', '#eba45a', '#e08e43', '#cf7a35', '#b9682c', '#e39a55', '#f0bd88', '#f8dcbc'],
}
FRACTIONS = [0, .11, .22, .31, .40, .49, .66, .74, .82, .90, 1.0]
FONT = "Arial, Helvetica, sans-serif"


def _label(name, sub, w=300):
    out = []
    if name:
        size = min(34, int((w - 32) / (0.6 * len(name))))
        out.append(f'<text x="16" y="42" font-family="{FONT}" font-size="{size}" font-weight="700" fill="#0c3c78">{esc(name)}</text>')
    y = 68 if name else 36
    out.append(f'<text x="16" y="{y}" font-family="{FONT}" font-size="{22 if name else 23}" font-weight="{400 if name else 700}" '
               f'fill="{"#4a5a6c" if name else "#0c3c78"}">{esc(sub)}</text>')
    return '\n'.join(out)


def _svg(body, w=300, h=200):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">\n'
            f'<rect width="{w}" height="{h}" fill="#f6f9fc"/>\n{body}\n</svg>\n')


def tile_oct(name, sub, seed, pal='layers', drusen=False, **_):
    """Stylised retinal layers of an OCT B-scan."""
    rnd = random.Random(seed)
    W, H = 300, 200
    y0 = 88 if name else 56
    pit_x = W * (0.38 + 0.26 * rnd.random())
    depth = 20 + 12 * rnd.random()
    width = 26 + 14 * rnd.random()
    a, ph = 0.8 + rnd.random(), rnd.random() * 6
    tilt = (rnd.random() - 0.5) * 14
    bumps = [(W * (0.15 + 0.7 * rnd.random()), 5 + 7 * rnd.random(), 9 + 8 * rnd.random()) for _ in range(4)] if drusen else []

    def top(x):
        return y0 + 8 + 5 * math.sin(x / W * math.pi * a + ph) + tilt * (x / W - .5) + depth * math.exp(-((x - pit_x) / width) ** 2)

    def bot(x):
        y = H - 22 + 5 * math.sin(x / W * math.pi * 1.1 + ph + 1) + tilt * (x / W - .5)
        return y

    def bump(x):
        return sum(hh * math.exp(-((x - c) / ww) ** 2) for c, hh, ww in bumps)

    xs = [i * W / 60 for i in range(61)]

    def line(k):
        f = FRACTIONS[k]
        pts = []
        for x in xs:
            y = top(x) + (bot(x) - top(x)) * f
            if f > .6:
                y -= bump(x) * (f - .6) / .4
            pts.append((x, y))
        return pts

    cols = PALETTES[pal]
    body = []
    for k in range(10):
        up, lo = line(k), line(k + 1)
        d = 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in up) + ' L' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in reversed(lo)) + ' Z'
        body.append(f'<path d="{d}" fill="{cols[k]}"/>')
    lo = line(10)
    d = 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in lo) + f' L{W},{H} L0,{H} Z'
    body.append(f'<path d="{d}" fill="#dfe5ec"/>')
    body.append(_label(name, sub))
    return _svg('\n'.join(body))


def tile_fundus(name, sub, seed, **_):
    """Stylised colour fundus photograph."""
    rnd = random.Random(seed)
    cx, cy, r = 226, 130, 60
    body = ['<defs><radialGradient id="g" cx="45%" cy="45%" r="60%"><stop offset="0" stop-color="#f7b267"/>'
            '<stop offset=".7" stop-color="#e07a3f"/><stop offset="1" stop-color="#b8502a"/></radialGradient>'
            f'<clipPath id="c"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath></defs>',
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#g)"/>']
    dx, dy = cx + 30, cy - 6
    v = []
    for ang in (-150, -115, 115, 150, -60, 60):
        t = math.radians(ang)
        x1, y1 = dx + 34 * math.cos(t), dy + 34 * math.sin(t) * 1.3
        x2, y2 = dx + 95 * math.cos(t) + rnd.uniform(-8, 8), dy + 95 * math.sin(t) * 1.2 + rnd.uniform(-8, 8)
        v.append(f'<path d="M{dx},{dy} Q{x1:.0f},{y1:.0f} {x2:.0f},{y2:.0f}" fill="none" stroke="#9c2f1c" stroke-width="2.2" stroke-linecap="round" opacity=".8"/>')
    body.append(f'<g clip-path="url(#c)">{"".join(v)}</g>')
    body.append(f'<circle cx="{dx}" cy="{dy}" r="11" fill="#ffe7a3"/>')
    body.append(f'<circle cx="{cx - 14}" cy="{cy + 2}" r="9" fill="#93381f" opacity=".55"/>')
    for _i in range(9):   # drusen-like bright dots around the macula
        ang, rr = rnd.uniform(0, 6.28), rnd.uniform(13, 30)
        body.append(f'<circle cx="{cx - 14 + rr * math.cos(ang):.0f}" cy="{cy + 2 + rr * math.sin(ang):.0f}" r="{rnd.uniform(1.6, 3.2):.1f}" fill="#ffe7a3" opacity=".9"/>')
    body.append(_label(name, sub))
    return _svg('\n'.join(body))


def tile_graph(name, sub, seed, pal='teal', **_):
    """Region-adjacency graph: nodes joined to their nearest neighbours."""
    rnd = random.Random(seed)
    W, H = 300, 200
    y0 = 88 if name else 56
    pts = []
    while len(pts) < 26:
        p = (rnd.uniform(18, W - 18), rnd.uniform(y0, H - 16))
        if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > 26 ** 2 for q in pts):
            pts.append(p)
    edges = set()
    for i, p in enumerate(pts):
        near = sorted(range(len(pts)), key=lambda j: (p[0] - pts[j][0]) ** 2 + (p[1] - pts[j][1]) ** 2)[1:4]
        for j in near:
            edges.add((min(i, j), max(i, j)))
    cols = PALETTES[pal]
    body = []
    for i, j in sorted(edges):
        strong = rnd.random() < .3
        body.append(f'<line x1="{pts[i][0]:.0f}" y1="{pts[i][1]:.0f}" x2="{pts[j][0]:.0f}" y2="{pts[j][1]:.0f}" '
                    f'stroke="{cols[6] if strong else "#b9c4d0"}" stroke-width="{2.4 if strong else 1.1}"/>')
    for x, y in pts:
        c = rnd.choice([cols[2], cols[4], cols[6], '#e8a87c'])
        body.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rnd.uniform(4.5, 7.5):.1f}" fill="{c}" stroke="#fff" stroke-width="1.5"/>')
    body.append(_label(name, sub))
    return _svg('\n'.join(body))


def tile_review(name, sub, seed, pal='teal', **_):
    """Review paper: a 2 x 2 mosaic of small cards (fundus disc, OCT bands, graph, bar chart)."""
    rnd = random.Random(seed)
    cols = PALETTES[pal]
    body = []
    cards = [(16, 92), (156, 92), (16, 146), (156, 146)]
    for (x, y) in cards:
        body.append(f'<rect x="{x}" y="{y}" width="128" height="46" rx="7" fill="#ffffff" stroke="#d5dde6"/>')
    x, y = cards[0]                                   # fundus disc
    body.append(f'<circle cx="{x + 40}" cy="{y + 23}" r="18" fill="#e9924f"/><circle cx="{x + 50}" cy="{y + 20}" r="5" fill="#ffe7a3"/>')
    body.append(f'<path d="M{x + 50},{y + 20} Q{x + 34},{y + 12} {x + 26},{y + 16}" stroke="#9c2f1c" stroke-width="1.6" fill="none"/>')
    x, y = cards[1]                                   # OCT bands
    for k in range(4):
        body.append(f'<path d="M{x + 10},{y + 14 + 7 * k} Q{x + 64},{y + 24 + 7 * k} {x + 118},{y + 12 + 7 * k}" stroke="{cols[2 + k]}" stroke-width="5" fill="none"/>')
    x, y = cards[2]                                   # graph
    pts = [(x + 20 + 90 * rnd.random(), y + 10 + 26 * rnd.random()) for _ in range(6)]
    for i in range(5):
        body.append(f'<line x1="{pts[i][0]:.0f}" y1="{pts[i][1]:.0f}" x2="{pts[i + 1][0]:.0f}" y2="{pts[i + 1][1]:.0f}" stroke="#b9c4d0" stroke-width="1.4"/>')
    for (px, py) in pts:
        body.append(f'<circle cx="{px:.0f}" cy="{py:.0f}" r="4" fill="{cols[5]}"/>')
    x, y = cards[3]                                   # bar chart
    for i, hgt in enumerate([14, 24, 30, 20, 34]):
        body.append(f'<rect x="{x + 16 + 20 * i}" y="{y + 40 - hgt}" width="12" height="{hgt}" rx="2" fill="{cols[3 + (i % 3)]}"/>')
    body.append(_label(name, sub))
    return _svg('\n'.join(body))


TILES = {'oct': tile_oct, 'fundus': tile_fundus, 'graph': tile_graph, 'review': tile_review}


# ------------------------------------------------------------- page pieces
def head(title, desc, path):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <meta name="author" content="{NAME}">
  <link rel="canonical" href="{SITE}{path}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:url" content="{SITE}{path}">
  <meta property="og:image" content="{SITE}/assets/images/sharkawy.jpg">
  <link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%231a73e8'/%3E%3Ctext x='32' y='43' font-family='Arial' font-size='28' font-weight='700' fill='%23fff' text-anchor='middle'%3EME%3C/text%3E%3C/svg%3E">
  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/all.min.css">
  <link rel="stylesheet" href="/assets/css/site.css?v={CSS_VERSION}">
  <script data-goatcounter="https://mohmedelsharkawy.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>
</head>
<body>
  <div class="container">
"""


def nav(current):
    items = [('Home', '/'), ('Publications', '/publications/'), ('CV', '/cv/')]
    links = ''.join('<a href="%s"%s>%s</a>' % (u, ' aria-current="page"' if n == current else '', n) for n, u in items)
    return f'    <nav class="top-nav" aria-label="Site">{links}</nav>\n'


def socials():
    items = [(f'mailto:{EMAIL}', 'Email', 'fas fa-envelope'), (SCHOLAR, 'Google Scholar', 'fas fa-graduation-cap'),
             (LINKEDIN, 'LinkedIn', 'fab fa-linkedin'), (GITHUB, 'GitHub', 'fab fa-github'),
             (ORCID, 'ORCID', 'fab fa-orcid'), (RGATE, 'ResearchGate', 'fab fa-researchgate')]
    a = ''.join(f'\n          <a href="{u}" target="_blank" rel="noopener" title="{t}" aria-label="{t}"><i class="{i}" aria-hidden="true"></i></a>'
                for u, t, i in items)
    return f'<div class="social-icons">{a}\n          <a class="cv-button" href="{CV_PDF}" target="_blank" rel="noopener"><i class="fas fa-file-pdf" aria-hidden="true"></i> CV</a>\n        </div>'


def footer():
    return f"""    <footer class="footer">
      <p>&copy; 2026 {NAME}. Last updated {UPDATED.replace(' ', '&nbsp;')}.</p>
    </footer>
  </div>
</body>
</html>
"""


def patents_html():
    rows = []
    granted_first = lambda p: ('Application' in p['venue'], ''.join(chr(255 - ord(c)) for c in p.get('date', '')))   # noqa: E731
    for p in sorted((p for p in PUBS if p['type'] == 'patent'), key=granted_first):
        det = f', {esc(p["details"])}' if p.get('details') else ''
        rows.append(f"""        <li>
          <strong><a href="{esc(p['url'])}" target="_blank" rel="noopener">{esc(p['title'])}</a></strong><br>
          {authors_html(p['authors'])}<br>
          {esc(p['venue'])}{det}
        </li>""")
    return '\n'.join(rows)


def news_html():
    return '\n'.join(f'        <tr><td class="news-date">{d}</td><td class="news-text">{t}</td></tr>' for d, t in NEWS)


def education_html():
    rows = []
    for deg, where, notes in EDUCATION:
        n = ''.join(f'<br>\n          – {x}' for x in notes)
        rows.append(f'        <li>\n          <strong>{deg}</strong> – {where}{n}\n        </li>')
    return '\n'.join(rows)


def role_text(text):
    """One sentence after the role name, or a bullet list when given a list."""
    if isinstance(text, str):
        return f' – {text}'
    return '\n              <ul class="role-points">' + ''.join(f'\n                <li>{t}</li>' for t in text) + '\n              </ul>'


def experience_html():
    rows = []
    for org, url, roles in EXPERIENCE:
        name = f'<a href="{url}" target="_blank" rel="noopener">{org}</a>' if url else org
        r = ''.join(f"""
            <div class="role">
              <strong>{title}</strong>{role_text(text)}
              <span class="role-dates">{dates}</span>
            </div>""" for title, text, dates in roles)
        rows.append(f"""        <li class="experience-item">
          <div class="org-name"><strong>{name}</strong></div>
          <div class="roles">{r}
          </div>
        </li>""")
    return '\n'.join(rows)


def awards_html():
    return '\n'.join(f'        <li><strong>{a}</strong> – {w} <span class="when">({d})</span></li>' for a, w, d in AWARDS)


# --------------------------------------------------------------- the pages
def build_home():
    os.makedirs(os.path.join(ROOT, 'assets', 'papers'), exist_ok=True)
    pubs = []
    for s in sorted(SELECTED, key=lambda s: standing(by_key(s['key']))):
        p = by_key(s['key'])
        if 'tile' in s:
            fn = (s['tile']['name'] or s['key'].split('/')[-1]).lower()
            fn = ''.join(ch if ch.isalnum() else '-' for ch in fn).strip('-') + '.svg'
            open(os.path.join(ROOT, 'assets', 'papers', fn), 'w', encoding='utf8').write(TILES[s['tile']['kind']](**s['tile']))
            img = fn
        else:
            img = s['img']
            assert os.path.exists(os.path.join(ROOT, 'assets', 'papers', img)), img
        links = s.get('links') or [('Paper', p['url'])]
        la = '\n            '.join(f'<a href="{esc(u)}" target="_blank" rel="noopener">{t}</a>' for t, u in links)
        pubs.append(f"""      <div class="publication">
        <a class="pub-thumb" href="{esc(links[0][1])}" target="_blank" rel="noopener" tabindex="-1" aria-hidden="true"><img src="/assets/papers/{img}" alt="" width="300" height="200" loading="lazy"></a>
        <div class="pub-details">
          <h3>{esc(p['title'])}</h3>
          <p>{authors_html(p['authors'])}</p>
          <p class="venue"><strong>{esc(s['venue'])}</strong></p>
          <div class="pub-links">
            {la}
          </div>
        </div>
      </div>""")
    n = len(PUBS)
    desc = ('Mohamed Elsharkawy is a PhD student at the University of Louisville working on explainable AI for medical '
            'imaging: retinal OCT and fundus analysis, diabetic retinopathy and AMD grading.')
    page = head(f'{NAME} - PhD Student at the University of Louisville', desc, '/') + nav('Home') + f"""    <header class="profile">
      <img src="/assets/images/sharkawy.jpg" alt="{NAME}" class="profile-photo" width="200" height="200">
      <div class="header-info">
        <h1>{NAME}</h1>
        <p>{ROLE}</p>
        <p class="role2">{ROLE2}</p>
        {socials()}
      </div>
    </header>

    <section id="about">
      <h2>About Me</h2>{ABOUT}
    </section>

    <section id="news">
      <h2>News</h2>
      <table class="news">
{news_html()}
      </table>
    </section>

    <section id="research">
      <h2>Selected Publications</h2>
      <p class="section-note">
        Journal articles first, then conference papers. See the <a href="/publications/">full list of {n} publications and patents</a> or
        <a href="{SCHOLAR}" target="_blank" rel="noopener">Google Scholar</a>.
      </p>

{chr(10).join(pubs)}
    </section>

    <section id="education">
      <h2>Education</h2>
      <ul>
{education_html()}
      </ul>
    </section>

    <section id="experience">
      <h2>Professional Experience</h2>
      <ul class="experience-list">
{experience_html()}
      </ul>
    </section>

    <section id="patents">
      <h2>Patents</h2>
      <ul class="ruled">
{patents_html()}
      </ul>
    </section>

    <section id="awards">
      <h2>Honors &amp; Awards</h2>
      <ul>
{awards_html()}
      </ul>
    </section>

    <section id="service">
      <h2>Academic Service</h2>
      <p>Reviewer for {', '.join(REVIEWING[:-3])}, and the {', '.join(REVIEWING[-3:-1])} and {REVIEWING[-1]} conferences.</p>
    </section>

    <section id="contact">
      <h2>Contact</h2>
      <p>
        For inquiries or collaboration, please email me at <a href="mailto:{EMAIL}">{EMAIL}</a>.
      </p>
    </section>

""" + footer()
    open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf8').write(page)


def build_publications():
    counts = Counter(p['type'] for p in PUBS)
    order = ['journal', 'conference', 'chapter', 'patent', 'abstract', 'preprint']
    plural = {'journal': 'Journal articles', 'conference': 'Conference papers', 'chapter': 'Book chapters',
              'patent': 'Patents', 'abstract': 'Abstracts', 'preprint': 'Preprints'}
    buttons = f'<button type="button" class="filter is-on" data-type="all" aria-pressed="true">All ({len(PUBS)})</button>' + ''.join(
        f'<button type="button" class="filter" data-type="{t}" aria-pressed="false">{plural[t]} ({counts[t]})</button>' for t in order if counts[t])
    blocks = []
    for typ in order:
        group = sorted((p for p in PUBS if p['type'] == typ), key=standing)
        if not group:
            continue
        items = []
        for p in group:
            first = ME in p['authors'][0]
            items.append(f"""          <li class="pub-entry" data-type="{p['type']}" data-first="{'yes' if first else 'no'}">
            <span class="badge badge-{p['type']}">{TYPE_LABEL[p['type']]}</span>
            {title_html(p)}<br>
            <span class="pub-authors">{authors_html(p['authors'])}</span><br>
            <span class="pub-venue">{venue_line(p)}</span>
          </li>""")
        blocks.append(f"""      <section class="year-block" data-type="{typ}">
        <h2>{plural[typ]} <span class="count">({len(group)})</span></h2>
        <ul class="pub-list">
{chr(10).join(items)}
        </ul>
      </section>""")
    nfirst = sum(1 for p in PUBS if ME in p['authors'][0])
    desc = f'Full list of publications and patents of {NAME}: journal articles, conference papers, book chapters and patents.'
    page = head(f'Publications - {NAME}', desc, '/publications/') + nav('Publications') + f"""    <header class="page-head">
      <h1>Publications</h1>
      <p>{len(PUBS)} entries. Journal articles come first, then conference papers, each ordered by the standing of the
         venue and then by date. Titles link to the publisher’s page.
         Citation counts are on <a href="{SCHOLAR}" target="_blank" rel="noopener">Google Scholar</a>.</p>
    </header>

    <div class="filters" role="group" aria-label="Filter publications">
      {buttons}
      <label class="first-only"><input type="checkbox" id="firstOnly"> First author only ({nfirst})</label>
    </div>
    <p id="pubCount" class="section-note" aria-live="polite"></p>

{chr(10).join(blocks)}

    <script>
    (function () {{
      var buttons = document.querySelectorAll('.filter');
      var first = document.getElementById('firstOnly');
      var entries = document.querySelectorAll('.pub-entry');
      var blocks = document.querySelectorAll('.year-block');
      var count = document.getElementById('pubCount');
      var type = 'all';
      function apply() {{
        var shown = 0;
        entries.forEach(function (e) {{
          var ok = (type === 'all' || e.dataset.type === type) && (!first.checked || e.dataset.first === 'yes');
          e.hidden = !ok;
          if (ok) shown++;
        }});
        blocks.forEach(function (b) {{
          var n = b.querySelectorAll('.pub-entry:not([hidden])').length;
          b.hidden = !n;
          var c = b.querySelector('.count');
          if (c) c.textContent = '(' + n + ')';
        }});
        count.textContent = (type === 'all' && !first.checked) ? '' : 'Showing ' + shown + ' of ' + entries.length + '.';
      }}
      buttons.forEach(function (b) {{
        b.addEventListener('click', function () {{
          type = b.dataset.type;
          buttons.forEach(function (x) {{
            x.classList.toggle('is-on', x === b);
            x.setAttribute('aria-pressed', x === b ? 'true' : 'false');
          }});
          apply();
        }});
      }});
      first.addEventListener('change', apply);
    }})();
    </script>

""" + footer()
    os.makedirs(os.path.join(ROOT, 'publications'), exist_ok=True)
    open(os.path.join(ROOT, 'publications', 'index.html'), 'w', encoding='utf8').write(page)


def build_cv():
    counts = Counter(p['type'] for p in PUBS)
    profiles = '&nbsp;· '.join(f'<a href="{u}" target="_blank" rel="noopener">{n}</a>' for n, u in PROFILES)
    desc = f'Curriculum vitae of {NAME}: education, experience, awards, patents and professional service.'
    page = head(f'CV - {NAME}', desc, '/cv/') + nav('CV') + f"""    <header class="page-head">
      <h1>Curriculum Vitae</h1>
      <p><strong>{NAME}</strong> · {ROLE}</p>
      <p>
        <a class="cv-button" href="{CV_PDF}" target="_blank" rel="noopener"><i class="fas fa-file-pdf" aria-hidden="true"></i> Download CV (PDF)</a>
      </p>
    </header>

    <section id="contact">
      <h2>Contact</h2>
      <ul>
        <li><strong>Email:</strong> <a href="mailto:{EMAIL}">{EMAIL}</a> · <a href="mailto:mohmed.elsharkawy@mans.edu.eg">mohmed.elsharkawy@mans.edu.eg</a></li>
        <li><strong>Address:</strong> Paul C. Lutz Hall, Room 419, 2301 S. Third St., University of Louisville, Louisville, KY, USA</li>
        <li><strong>Phone:</strong> +1&nbsp;502-885-0800 (USA) · +20&nbsp;1069662911 (Egypt)</li>
      </ul>
    </section>

    <section id="interests">
      <h2>Research Interests</h2>
      <p>Medical image analysis · Machine learning and deep learning · Computer vision · Image segmentation ·
         Vision transformers and graph neural networks · Explainable AI</p>
    </section>

    <section id="education">
      <h2>Education</h2>
      <ul>
{education_html()}
      </ul>
    </section>

    <section id="experience">
      <h2>Research &amp; Teaching Experience</h2>
      <ul class="experience-list">
{experience_html()}
      </ul>
    </section>

    <section id="publications">
      <h2>Publications</h2>
      <p>{counts['journal']} journal articles, {counts['conference']} conference papers, {counts['chapter']} book chapters and
         {counts['abstract']} conference abstracts. See the <a href="/publications/">full list</a> or
         <a href="{SCHOLAR}" target="_blank" rel="noopener">Google Scholar</a>.</p>
    </section>

    <section id="patents">
      <h2>Patents</h2>
      <ul class="ruled">
{patents_html()}
      </ul>
    </section>

    <section id="awards">
      <h2>Honors &amp; Awards</h2>
      <ul>
{awards_html()}
      </ul>
    </section>

    <section id="service">
      <h2>Professional Service</h2>
      <p><strong>Journal reviewer:</strong> {', '.join(REVIEWING[:-3])}.</p>
      <p><strong>Conference reviewer:</strong> {', '.join(REVIEWING[-3:])}.</p>
    </section>

    <section id="skills">
      <h2>Skills &amp; Languages</h2>
      <ul>
        <li><strong>Programming &amp; frameworks:</strong> Python, MATLAB, R, SQL; TensorFlow, PyTorch, Keras, scikit-learn, MONAI, OpenCV, Hugging Face Transformers</li>
        <li><strong>Algorithms &amp; evaluation:</strong> 2D/3D segmentation, classification, CNNs, vision transformers, cross-attention, feature fusion, biomarker extraction, statistical analysis, ablation studies, Grad-CAM, SHAP</li>
        <li><strong>Imaging:</strong> OCT, OCT angiography, fundus, X-ray, MRI, CT</li>
        <li><strong>Tools:</strong> Git, Jupyter, Linux/Windows, LaTeX, Overleaf, Microsoft Office</li>
        <li><strong>Languages:</strong> Arabic (native), English (very good)</li>
      </ul>
    </section>

    <section id="profiles">
      <h2>Research Profiles</h2>
      <p>{profiles}</p>
    </section>

""" + footer()
    os.makedirs(os.path.join(ROOT, 'cv'), exist_ok=True)
    open(os.path.join(ROOT, 'cv', 'index.html'), 'w', encoding='utf8').write(page)


if __name__ == '__main__':
    build_home()
    build_publications()
    build_cv()
    print('built: index.html, publications/index.html, cv/index.html')
