"""Render a PDF page or manifest Figure, optionally crop a panel (normalized bounds)."""
import argparse,json
from pathlib import Path
def main():
 ap=argparse.ArgumentParser();ap.add_argument('pdf');ap.add_argument('--page',type=int);ap.add_argument('--manifest');ap.add_argument('--figure');ap.add_argument('--panel');ap.add_argument('--clip',nargs=4,type=float);ap.add_argument('--output',required=True);a=ap.parse_args()
 record={'source_file':a.pdf,'page_number':a.page,'figure_id':a.figure,'panel_id':a.panel,'image_file':a.output,'visual_verification_status':'not_performed'}
 try:
  import pymupdf
  if a.figure:
   m=json.loads(Path(a.manifest).read_text(encoding='utf-8'));matches=[x for x in m['figures'] if x.get('figure_id')==a.figure]
   if len(matches)!=1: raise ValueError('Figure must resolve to exactly one manifest entry')
   a.page=matches[0]['page_number'];record['page_number']=a.page
  with pymupdf.open(a.pdf) as doc:
   if not a.page or not 1<=a.page<=len(doc): raise ValueError('Invalid 1-based PDF page')
   page=doc[a.page-1];clip=None
   if a.clip:
    x0,y0,x1,y1=a.clip
    if not (0<=x0<x1<=1 and 0<=y0<y1<=1):raise ValueError('Invalid normalized clip')
    clip=pymupdf.Rect(x0*page.rect.width,y0*page.rect.height,x1*page.rect.width,y1*page.rect.height)
   Path(a.output).parent.mkdir(parents=True,exist_ok=True);page.get_pixmap(matrix=pymupdf.Matrix(2,2),clip=clip).save(a.output)
  record.update(render_status='success',clip=a.clip)
 except Exception as e:record.update(render_status='failed',visual_verification_status='failed',error=str(e))
 Path(a.output+'.json').parent.mkdir(parents=True,exist_ok=True);Path(a.output+'.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(record,ensure_ascii=False))
 return 0 if record['render_status']=='success' else 1
if __name__=='__main__':raise SystemExit(main())
