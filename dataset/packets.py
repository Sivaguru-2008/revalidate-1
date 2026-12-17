"""Render only the fictional source documents. Answers never enter the PDF."""
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
from reportlab.lib.colors import HexColor
from pypdf import PdfReader
from .generator import DATA, ROOT, read, entries

def render():
    dest=ROOT/'dataset/synthetic_documents/forge.pdf'
    source=read(DATA/'forge.jsonl')
    c=Canvas(str(dest),pagesize=(612,792),invariant=1)
    c.setTitle('REVALIDATE-1 | Fictional inspection dossiers')
    def line(x,y,s,size=11,bold=False,color='#152E44'):
        c.setFillColor(HexColor(color))
        c.setFont('Helvetica-Bold' if bold else 'Helvetica',size)
        c.drawString(x,y,s)
    headings=['Original specification','Revised specification','Revision notice',
              'Inspection report','Material certificate','Test result','Engineering clarification']
    for p,r in enumerate(source,1):
        f=r['facts']
        c.setFillColor(HexColor('#102C41'))
        c.rect(0,680,612,112,fill=1,stroke=0)
        line(42,752,'REVALIDATE-1     /     FICTIONAL QA RECORDS',10,True,'#86E6CF')
        line(42,708,'Inspection dossier',25,True,'#FFFFFF')
        line(474,711,f"FILE   {p:02d} / {len(source)}",11,True,'#FFFFFF')
        for i,(heading,entry) in enumerate(zip(headings,entries(f,'forge',0))):
            y=644-i*82
            ident,body=entry.split(' | ')
            line(42,y,heading,13,True)
            line(477,y,ident,11,True,'#006858')
            lines=simpleSplit(body,'Helvetica',11,521)
            assert len(lines)<=3
            for j,t in enumerate(lines):
                line(42,y-20-j*14,t)
            c.setStrokeColor(HexColor('#D1DFE3'))
            c.line(42,y-60,570,y-60)
        line(42,41,'Synthetic records for research only. No authorization for construction.',10,True,'#006858')
        c.showPage()
    c.save()
    pdf=PdfReader(dest)
    assert len(pdf.pages)==len(source)
    for page,r in zip(pdf.pages,source):
        text=' '.join(page.extract_text().split())
        for entry in entries(r['facts'],'forge',0):
            ident,body=entry.split(' | ')
            assert ident in text and body in text
        assert r['answer']['status'] not in text
    print('Verified',len(source),'source pages')

if __name__=='__main__':
    render()
