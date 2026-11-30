# overlay the supplied ISBN barcode (vector, 100%) onto a PDF page; usage: barcode.py in.pdf out.pdf page_index x_mm y_mm
import sys
from pypdf import PdfReader, PdfWriter, Transformation
from pypdf.generic import RectangleObject
SRC="/mnt/user-data/uploads/e564ca0a-979-11-221743-2-8________________-___________________________13____.pdf"
MM=72/25.4
# crop inside the grey frame (pt, PDF coords): x 204..389, y from top 74..194
x0,x1=204.0,389.0; yt0,yt1=74.0,194.0; H=841.92
inp,out,pi,xmm,ymm=sys.argv[1],sys.argv[2],int(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5])
bc=PdfReader(SRC).pages[0]
box=RectangleObject([x0,H-yt1,x1,H-yt0]); bc.mediabox=box; bc.cropbox=box
r=PdfReader(inp); w=PdfWriter()
for i,p in enumerate(r.pages):
    if i==pi:
        p.merge_transformed_page(bc,Transformation().translate(xmm*MM-x0, ymm*MM-(H-yt1)),expand=False)
    w.add_page(p)
w.write(out); print('barcode placed',(x1-x0)/MM,'x',(yt1-yt0)/MM,'mm at',xmm,ymm)
