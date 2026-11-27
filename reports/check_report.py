from pathlib import Path
import json
import pymupdf
from PIL import Image, ImageOps, ImageDraw

root=Path(__file__).resolve().parent
doc=pymupdf.open(root/'OD_Sync_Project_Report.pdf')
mapping=json.loads((root/'report_page_map.json').read_text())
assert len(doc)==len(mapping)==37
issues=[]
texts=[]
for i,p in enumerate(doc):
    text=p.get_text()
    texts.append(text)
    if len(text.strip())<50: issues.append({'page':i+1,'issue':'little text'})
    for block in p.get_text('dict')['blocks']:
        if block['type']!=0: continue
        x0,y0,x1,y1=block['bbox']
        if x0<25 or x1>p.rect.width-25 or y0<20 or y1>p.rect.height-15:
            issues.append({'page':i+1,'issue':'text outside safe page boundary','bbox':block['bbox']})
    if i in [0,6,11,18,19,20,21,27,28,29,31,33,34,35,36]:
        p.get_pixmap(matrix=pymupdf.Matrix(1.2,1.2)).save(root/'assets'/f'check_page_{i+1:02}.png')
for start in range(0,len(doc),12):
    end=min(start+12,len(doc))
    sheet=Image.new('RGB',(4*230,3*347),(226,229,232))
    d=ImageDraw.Draw(sheet)
    for idx in range(start,end):
        px=doc[idx].get_pixmap(matrix=pymupdf.Matrix(.36,.36))
        im=Image.frombytes('RGB',[px.width,px.height],px.samples)
        col=(idx-start)%4; row=(idx-start)//4
        sheet.paste(im,(col*230+8,row*347+22))
        d.text((col*230+9,row*347+4),f'PDF {idx+1} / page {mapping[idx]["label"]}',fill=(0,0,0))
    sheet.save(root/'assets'/f'contact_{start+1:02}.jpg')
alltext='\n'.join(texts)
assert 'SOORYA K' in alltext and '24AD211' in alltext
assert '17 of 17' in alltext
assert '722824243207' not in alltext
assert 'VISIONFORENSICS' not in alltext.upper()
(root/'OD_Sync_Extracted_Text.txt').write_text(alltext,encoding='utf-8')
(root/'pdf_quality_check.json').write_text(json.dumps({'pages':len(doc),'word_count':len(alltext.split()),'issues':issues},indent=2),encoding='utf-8')
print(json.dumps({'pages':len(doc),'word_count':len(alltext.split()),'issues':issues},indent=2))
