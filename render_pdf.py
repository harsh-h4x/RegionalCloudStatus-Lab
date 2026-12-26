"""Generate reader-review PDF from manuscript Markdown with ReportLab.
The editable LaTeX and DOCX are separately exported via Pandoc.
"""
from pathlib import Path
import re,html
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,Image,KeepTogether,PageBreak
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT,TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from PIL import Image as PILImage
W,H=A4; margin=52; width=W-2*margin
font='/usr/share/fonts/truetype/dejavu'
for name,f in [('DV','DejaVuSerif.ttf'),('DVB','DejaVuSerif-Bold.ttf'),('DVI','DejaVuSerif-Italic.ttf'),('S','DejaVuSans.ttf'),('SB','DejaVuSans-Bold.ttf')]:pdfmetrics.registerFont(TTFont(name,font+'/'+f))
pdfmetrics.registerFontFamily('DV',normal='DV',bold='DVB',italic='DVI',boldItalic='DVB');pdfmetrics.registerFontFamily('S',normal='S',bold='SB',italic='S',boldItalic='SB')
navy=colors.HexColor('#16465b');ink=colors.HexColor('#202e32');gray=colors.HexColor('#62717a');light=colors.HexColor('#edf3f5')
styles={
'title':ParagraphStyle('title',fontName='SB',fontSize=24,leading=30,textColor=navy,spaceAfter=8),
'sub':ParagraphStyle('sub',fontName='S',fontSize=13,leading=18,textColor=gray,spaceAfter=10),
'by':ParagraphStyle('by',fontName='S',fontSize=10.5,leading=15,textColor=ink,spaceAfter=18),
'body':ParagraphStyle('body',fontName='DV',fontSize=10.4,leading=15.2,textColor=ink,spaceAfter=7.5,allowWidows=0,allowOrphans=0),
'h1':ParagraphStyle('h1',fontName='SB',fontSize=15,leading=20,textColor=navy,spaceBefore=16,spaceAfter=7,keepWithNext=True),
'h2':ParagraphStyle('h2',fontName='SB',fontSize=12,leading=16,textColor=navy,spaceBefore=10,spaceAfter=5,keepWithNext=True),
'caption':ParagraphStyle('caption',fontName='S',fontSize=8.7,leading=12,textColor=gray,spaceBefore=5,spaceAfter=10),
'table':ParagraphStyle('table',fontName='S',fontSize=8.5,leading=11.3,textColor=ink),
'th':ParagraphStyle('th',fontName='SB',fontSize=8.5,leading=11.3,textColor=colors.white),
'ref':ParagraphStyle('ref',fontName='DV',fontSize=9.2,leading=13,textColor=ink,spaceAfter=6,leftIndent=5,wordWrap='CJK')
}
def formattext(s):
 # Escape before replacing only the manuscript's simple Markdown.
 s=html.escape(s)
 s=re.sub(r'&lt;(https?://[^&\s]+)&gt;',r'<link href="\1" color="#267e92">\1</link>',s)
 s=re.sub(r'\*\*([^*]+)\*\*',r'<b>\1</b>',s)
 s=re.sub(r'(?<!\*)\*([^*]+)\*',r'<i>\1</i>',s)
 # Inline math is intentionally rendered as labeled symbols, not raw dollar markup.
 s=re.sub(r'\$([^$]+)\$',lambda m:m.group(1).replace('_{it}','<sub>it</sub>').replace('_i','<sub>i</sub>').replace('it}','it'),s)
 return s
def par(s,sty='body'):return Paragraph(formattext(s),styles[sty])
text=Path('manuscript.md').read_text(); data=text.split('---',2)[2].strip()
story=[par('Temporal Leakage in Regional Cloud Incident Benchmarks','title'),par('A longitudinal audit of archived Google Cloud Service Health records, 2022–2026','sub'),par('Harsh Sharma  |  27 December 2026','by')]
blocks=data.split('\n\n')
in_refs=False
pending_table=None
for b in blocks:
 b=b.strip()
 if not b:continue
 if b.startswith('## '):story.append(par(b[3:],'h2'));continue
 if b.startswith('# '):
  story.append(par(b[2:],'h1'));in_refs=b[2:]=='References';continue
 if b.startswith('!['):
  match=re.match(r'!\[([^\]]+)\]\(([^)]+)\)',b)
  fname=match.group(2);cap=match.group(1)
  with PILImage.open(fname) as im:w,h=im.size
  scale=min(width/w,250/h)
  story.append(KeepTogether([Spacer(1,8),Image(fname,width=w*scale,height=h*scale),par(cap,'caption')]))
  continue
 if b.startswith('|'):
  lines=[x for x in b.splitlines() if x.strip().startswith('|')]
  rows=[[y.strip() for y in x.strip().strip('|').split('|')] for x in lines]
  rows=[x for x in rows if not all(re.fullmatch(r'[:\-\s]+',y) for y in x)]
  assert all(len(x)==len(rows[0]) for x in rows)
  nc=len(rows[0]);tblrows=[[par(x,'th' if j==0 else 'table') for x in row] for j,row in enumerate(rows)]
  colwidths=([width*.66,width*.34] if nc==2 else ([width*.37]+[width*.63/(nc-1)]*(nc-1)))
  tab=Table(tblrows,colWidths=colwidths,repeatRows=1,hAlign='LEFT')
  tab.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),navy),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,light]),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5),('LINEBELOW',(0,-1),(-1,-1),.45,navy)]))
  pending_table=tab;continue
 if b.startswith('*Table '):
  cap=par(b.strip('*'),'caption')
  if pending_table is not None:story.append(KeepTogether([pending_table,cap]));pending_table=None
  else:story.append(cap)
  continue
 if re.match(r'^\d+\. ',b) and (not in_refs):
  for L in b.splitlines():story.append(par(L))
  continue
 if in_refs:
  for L in b.splitlines():story.append(par(L,'ref'))
  continue
 story.append(par(' '.join(b.splitlines())))
def foot(c,d):
 c.setFont('S',8);c.setFillColor(gray);c.drawString(margin,H-30,'HARSH SHARMA  /  REGIONAL CLOUD STATUS');c.drawRightString(W-margin,H-30,'RESEARCH MANUSCRIPT · AUTHOR REVIEW')
 c.setStrokeColor(colors.HexColor('#c7d6d9'));c.line(margin,H-36,W-margin,H-36);c.line(margin,38,W-margin,38);c.drawString(margin,25,'Temporal Leakage in Regional Cloud Incident Benchmarks');c.drawRightString(W-margin,25,str(d.page))
doc=SimpleDocTemplate('Regional-Cloud-Status-Full-Study.pdf',pagesize=A4,rightMargin=margin,leftMargin=margin,topMargin=53,bottomMargin=51,title='Temporal Leakage in Regional Cloud Incident Benchmarks',author='Harsh Sharma')
doc.build(story,onFirstPage=foot,onLaterPages=foot)
