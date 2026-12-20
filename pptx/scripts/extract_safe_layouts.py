"""Rebuild source-layout study decks using only geometric and typography metadata."""
from pathlib import Path, PurePosixPath
from zipfile import ZipFile
from collections import Counter
from io import BytesIO
import argparse, colorsys, json, math, re, posixpath
from lxml import etree as E
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor

NS={'p':'http://schemas.openxmlformats.org/presentationml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
W,H=13.333,7.5
SAFE_FONTS={'微软雅黑':'Microsoft YaHei','Arial':'Arial','思源黑体 CN Bold':'Source Han Sans CN Bold','思源宋体 CN Heavy':'Source Han Serif CN Heavy','思源宋体 CN Medium':'Source Han Serif CN Medium','思源宋体 CN SemiBold':'Source Han Serif CN Medium','MiSans':'MiSans','阿里巴巴普惠体 3.0 55 Regular':'Alibaba PuHuiTi 3.0','阿里巴巴普惠体':'Alibaba PuHuiTi 3.0','方正风雅宋简体':'FZFengYaSongS-GB','FZFengYaSongS-GB':'FZFengYaSongS-GB','方正粗宋简体':'FZCuSong-B09S','汉仪尚巍手书W':'HYShangWeiShouShuW','演示流云楷':'Slidefontliuyun','等线':'DengXian','宋体':'SimSun','华文中宋':'STZhongsong','仿宋':'FangSong','HarmonyOS Sans SC':'HarmonyOS Sans SC','汉仪雅酷黑 75W':'HYYakuHei','汉仪雅酷黑 65W':'HYYakuHei','汉仪雅酷黑简':'HYYakuHei','阿里妈妈数黑体':'Microsoft YaHei','思源黑体 CN Regular':'Noto Sans SC','思源黑体':'Noto Sans SC'}
def q(tag): return '{'+NS[tag.split(':')[0]]+'}'+tag.split(':')[1]
def hexok(s):return isinstance(s,str) and re.fullmatch(r'[0-9A-Fa-f]{6}',s)
def rgb(s):return RGBColor.from_string(s.upper() if hexok(s) else '29333D')
def bright(c):
    r,g,b=[int(c[i:i+2],16)/255 for i in (0,2,4)]
    return .2126*r+.7152*g+.0722*b
def sat(c):
    return colorsys.rgb_to_hsv(*[int(c[i:i+2],16)/255 for i in (0,2,4)])[1]
def mix(a,b,ratio):return ''.join(f'{int(int(a[i:i+2],16)*(1-ratio)+int(b[i:i+2],16)*ratio):02X}' for i in (0,2,4))
def attrs(el,path,default=''): return el.xpath(path,namespaces=NS) if el is not None else []
def palette(colors):
    values=[c for c,n in colors.most_common() if hexok(c)]
    accent=next((c for c in values if sat(c)>.25 and .18<bright(c)<.82),'215785')
    dark=next((c for c in values if sat(c)>.20 and bright(c)<.28),mix(accent,'101827',.6))
    light=next((c for c in values if bright(c)>.8 and sat(c)>.07),mix(accent,'FFFFFF',.9))
    return {'accent':accent,'dark':dark,'light':light,'white':'FFFFFF','pale':mix(accent,'FFFFFF',.88)}
def rels(z,part):
    path=posixpath.join(posixpath.dirname(part),'_rels',posixpath.basename(part)+'.rels')
    if path not in z.namelist():return {}
    e=E.fromstring(z.read(path));return {r.get('Id'):posixpath.normpath(posixpath.join(posixpath.dirname(part),r.get('Target'))) for r in e if r.get('Target') and r.get('TargetMode')!='External'}
def ras_colors(z,part,el):
    # Sample broad colours only. No media bytes are put into output files.
    rmap=rels(z,part);out=Counter()
    for rid in el.xpath('//a:blip/@r:embed',namespaces=NS)[:3]:
        target=rmap.get(rid)
        if target is None or target not in z.namelist():continue
        try:
            im=Image.open(BytesIO(z.read(target))).convert('RGB')
            im.thumbnail((96,54)); im=im.quantize(colors=8).convert('RGB')
            for n,c in im.getcolors():out['%02X%02X%02X'%c]+=n
        except Exception:continue
    return out
def run_info(el):
    ts=el.xpath('.//a:t',namespaces=NS)
    # Never emit or forward original text. Only classify text lengths and numeric structure.
    raw=''.join(t.text or '' for t in ts).strip()
    sizes=[int(s)/100 for s in attrs(el,'.//a:rPr/@sz|.//a:defRPr/@sz') if s.isdigit()]
    best=max(sizes,default=20)
    fonts=attrs(el,'.//a:rPr/a:ea/@typeface|.//a:rPr/a:latin/@typeface')
    color=attrs(el,'.//a:rPr/a:solidFill/a:srgbClr/@val')
    return {'has':bool(raw),'length':len(raw),'number':bool(re.fullmatch(r'[\d.,%+\- /]+',raw)),'size':best,'font':Counter(fonts).most_common(1)[0][0] if fonts else '', 'color':next((c for c in color if hexok(c)),None),'paragraphs':len(el.xpath('.//a:p[a:r/a:t]',namespaces=NS))}
def tr(x):
    def pair(tag,a,b,default):
        t=x.find(q(tag));return (float(t.get(a,default[0])),float(t.get(b,default[1]))) if t is not None else default
    return pair('a:off','x','y',(0,0)),pair('a:ext','cx','cy',(1,1)),pair('a:chOff','x','y',(0,0)),pair('a:chExt','cx','cy',(1,1))
def flatten(tree,scale,origin,rects,swidth,sheight):
    sx,sy=scale; ox,oy=origin
    for el in tree:
        kind=E.QName(el).localname
        if kind=='grpSp':
            x=el.find('p:grpSpPr/a:xfrm',NS)
            if x is None:continue
            off,ext,co,ce=tr(x); nx=sx*ext[0]/max(ce[0],1);ny=sy*ext[1]/max(ce[1],1)
            flatten(el,(nx,ny),(ox+off[0]*sx-co[0]*nx,oy+off[1]*sy-co[1]*ny),rects,swidth,sheight);continue
        if kind not in {'sp','pic','cxnSp','graphicFrame'}:continue
        x=el.find('p:spPr/a:xfrm',NS)
        if x is None:x=el.find('p:xfrm',NS)
        if x is None:continue
        off,ext,_,_=tr(x); a=(ox+off[0]*sx)/swidth;b=(oy+off[1]*sy)/sheight;c=ext[0]*sx/swidth;d=ext[1]*sy/sheight
        if not all(math.isfinite(k) for k in (a,b,c,d)):continue
        if a+c<0 or b+d<0 or a>1 or b>1:continue
        a0,b0=max(0,a),max(0,b);c0,d0=min(1,a+c)-a0,min(1,b+d)-b0
        if c0<.003 or d0<.002:continue
        info=run_info(el) if kind=='sp' else {'has':False}
        fill=attrs(el,'p:spPr/a:solidFill/a:srgbClr/@val|p:spPr/a:gradFill/a:gsLst/a:gs/a:srgbClr/@val')
        geom=attrs(el,'p:spPr/a:prstGeom/@prst')
        rects.append(dict(kind=kind,x=round(a0,4),y=round(b0,4),w=round(c0,4),h=round(d0,4),fill=next((v for v in fill if hexok(v)),None),geo=geom[0] if geom else 'rect',text=info,rotation=int(x.get('rot','0'))/60000))
def slide_order(z):
    p='ppt/presentation.xml';e=E.fromstring(z.read(p));rm=rels(z,p)
    ids=e.xpath('//p:sldIdLst/p:sldId/@r:id',namespaces=NS)
    s=e.find('p:sldSz',NS);return [rm[x] for x in ids if x in rm and rm[x] in z.namelist()],int(s.get('cx')),int(s.get('cy'))
def scan_pptx(f):
    records=[];colors=Counter();fonts=Counter()
    with ZipFile(f) as z:
        slides,sw,sh=slide_order(z)
        for part in slides:
            x=E.fromstring(z.read(part));c=Counter(t for t in x.xpath('//a:srgbClr/@val',namespaces=NS) if hexok(t));rects=[]
            tree=x.find('p:cSld/p:spTree',NS)
            if tree is not None:flatten(tree,(1,1),(0,0),rects,sw,sh)
            t=[r for r in rects if r['text'].get('has')]
            if not t: c.update(ras_colors(z,part,x))
            colors.update(c);fonts.update(x.xpath('//a:latin/@typeface|//a:ea/@typeface',namespaces=NS))
            bg=attrs(x,'p:cSld/p:bg/p:bgPr/a:solidFill/a:srgbClr/@val')
            records.append(dict(elements=rects,background=bg[0] if bg and hexok(bg[0]) else None,palette=palette(c),raster=not t,mode='image-rebuilt' if not t else 'geometry-rebuilt'))
    return records,palette(colors),fonts
def scan_pdf(f):
    import fitz
    records=[];colors=Counter();fonts=Counter()
    with fitz.open(f) as doc:
        for page in doc:
            if page.rect.width<=page.rect.height:continue
            sw,sh=page.rect.width,page.rect.height;rects=[];c=Counter()
            pix=page.get_pixmap(matrix=fitz.Matrix(.12,.12),alpha=False)
            im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples).quantize(colors=8).convert('RGB')
            for n,cl in im.getcolors():c['%02X%02X%02X'%cl]+=n
            for block in page.get_text('dict',flags=fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES)['blocks']:
                if block['type']!=0:continue
                for l in block.get('lines',[]):
                    spans=l.get('spans',[])
                    if not spans:continue
                    a,b,x,y=l['bbox'];r=spans[0];size=max(s['size'] for s in spans);col=f"{r['color']:06X}"
                    rects.append(dict(kind='sp',x=a/sw,y=b/sh,w=(x-a)/sw,h=(y-b)/sh,fill=None,geo='rect',rotation=0,text={'has':True,'length':sum(len(s['text']) for s in spans),'number':False,'size':size*960/sw,'font':'','color':col,'paragraphs':1}))
            for im in page.get_image_info(xrefs=False):
                a,b,x,y=im['bbox'];rects.append(dict(kind='pic',x=a/sw,y=b/sh,w=(x-a)/sw,h=(y-b)/sh,fill=None,geo='rect',rotation=0,text={'has':False}))
            colors.update(c);records.append(dict(elements=rects,background=None,palette=palette(c),raster=not any(r['text'].get('has') for r in rects),mode='pdf-rebuilt'))
    return records,palette(colors),fonts
def add_rect(slide,x,y,w,h,fill,kind=MSO_SHAPE.RECTANGLE,line=None):
    sh=slide.shapes.add_shape(kind,Inches(x),Inches(y),Inches(max(w,.02)),Inches(max(h,.02)))
    sh.fill.solid();sh.fill.fore_color.rgb=rgb(fill)
    if line:sh.line.color.rgb=rgb(line)
    else:sh.line.fill.background()
    return sh
def add_text(s,x,y,w,h,text,size,col,font='Microsoft YaHei',bold=False,align=PP_ALIGN.LEFT):
    sh=s.shapes.add_textbox(Inches(x),Inches(y),Inches(max(w,.03)),Inches(max(h,.04)))
    tf=sh.text_frame;tf.word_wrap=True;tf.margin_left=tf.margin_right=Pt(0);tf.margin_top=tf.margin_bottom=Pt(0);tf.vertical_anchor=MSO_ANCHOR.MIDDLE
    p=tf.paragraphs[0];p.alignment=align;r=p.add_run();r.text=text;r.font.name=font;r.font.size=Pt(max(7,min(110,size)));r.font.bold=bold;r.font.color.rgb=rgb(col);return sh
def new_deck():
    p=Presentation();p.slide_width=Inches(W);p.slide_height=Inches(H)
    p.core_properties.author='';p.core_properties.title='脱敏版式模板';p.core_properties.subject='可编辑版式参考';p.core_properties.comments=''
    return p
def background(s,col):s.background.fill.solid();s.background.fill.fore_color.rgb=rgb(col)
def ph(s,x,y,w,h,p,label=True):
    if w*h<.035:return
    c=p['pale'];sh=add_rect(s,x,y,w,h,c,line=mix(p['accent'],'FFFFFF',.62))
    if label and w>1.1 and h>.65:
        # Generic illustration motif, using newly drawn simple shapes.
        add_rect(s,x+w*.15,y+h*.68,w*.7,max(.015,h*.012),mix(p['accent'],'FFFFFF',.35))
        add_text(s,x+.10,y+h*.33,w-.20,h*.28,'图像占位',min(16,max(8,h*5)),p['dark'],align=PP_ALIGN.CENTER)
def overlap_ratio(a,b):
    x=max(a['x'],b['x']);y=max(a['y'],b['y'])
    w=max(0,min(a['x']+a['w'],b['x']+b['w'])-x)
    h=max(0,min(a['y']+a['h'],b['y']+b['h'])-y)
    return w*h / max(.000001,min(a['w']*a['h'],b['w']*b['h']))
def dedupe_text(items):
    # The source often stacks duplicate title outlines, shadows, highlights or
    # multiple word-art text layers. A clean template only needs one editable object.
    chosen=[]
    for r in sorted(items,key=lambda r:(r['text'].get('size',0),r['w']*r['h']),reverse=True):
        if any(overlap_ratio(r,k)>.40 for k in chosen):continue
        chosen.append(r)
    return sorted(chosen,key=lambda r:(r['y'],r['x']))
def safe_page(p,res,base,index,total):
    pal=res['palette'] if res['raster'] else base
    s=p.slides.add_slide(p.slide_layouts[6]);els=res['elements'];txt=dedupe_text([r for r in els if r['text'].get('has') and r['w']*r['h']>.001])
    has_full=any(e['kind']=='pic' and e['w']*e['h']>.8 for e in els)
    bg=res['background'] or (pal['dark'] if has_full and index in (0,total-1) else pal['white'])
    if res['raster'] or not txt:
        # Raster-only slides require a new editable interpretation. Source pixels never leave memory.
        dark=index==0 or index==total-1 or index%5==0
        background(s,pal['dark'] if dark else pal['white']);fg='FFFFFF' if dark else pal['dark']
        if index==0 or index==total-1:
            add_rect(s,8.0,0,5.33,7.5,pal['accent']);add_rect(s,8.7,1.35,3.92,4.75,pal['light'])
            add_text(s,.85,1.6,7.05,2.15,'主题标题',64,fg,'Source Han Serif CN Heavy',True);add_text(s,.9,4.25,6.8,.76,'副标题与演示说明',23,fg)
        elif index%5==0:
            add_text(s,.85,1.4,11.7,1.1,'章节过渡',48,fg,'Source Han Serif CN Heavy',True);add_rect(s,.9,3.05,10.9,2.1,pal['accent']);add_text(s,1.18,3.6,10.2,.75,'章节核心观点',28,'FFFFFF')
        elif index%3==0:
            add_text(s,.75,.65,12,1,'页面标题',31,fg,'Source Han Serif CN Heavy',True);ph(s,.8,2.0,6.2,4.65,pal);add_text(s,7.35,2.3,5.2,1.1,'核心观点',30,fg, bold=True);add_text(s,7.35,3.7,5.2,2.25,'正文内容占位\n补充说明与数据',18,fg)
        else:
            add_text(s,.75,.62,12,1,'页面标题',33,fg,'Source Han Serif CN Heavy',True);add_text(s,.8,1.7,11,.6,'正文说明占位',20,fg);ph(s,.8,2.55,5.7,3.9,pal);ph(s,6.8,2.55,5.7,3.9,pal)
        return
    background(s,bg)
    # Broad backgrounds and simple source geometry form the visual frame.
    occupied=[]; kept_pics=[]
    for r in els:
        if r['text'].get('has'):continue
        x,y,w,h=(r['x']*W,r['y']*H,r['w']*W,r['h']*H);area=r['w']*r['h']
        if r['kind']=='pic':
            if area>.72:continue
            if area<.011:continue
            if any(overlap_ratio(r,k)>.70 for k in kept_pics):continue
            kept_pics.append(r)
            if any(abs(x-a)<.14 and abs(y-b)<.14 and abs(w-c)<.14 and abs(h-d)<.14 for a,b,c,d in occupied):continue
            ph(s,x,y,w,h,pal,label=area>.04);occupied.append((x,y,w,h))
        elif r['kind']=='graphicFrame':
            if area>.02:ph(s,x,y,w,h,pal,True)
        elif r['fill'] and area>.0018 and area<.85 and r['geo'] in ('rect','roundRect','ellipse','triangle','parallelogram','chevron','trapezoid'):
            shape={'roundRect':MSO_SHAPE.ROUNDED_RECTANGLE,'ellipse':MSO_SHAPE.OVAL,'triangle':MSO_SHAPE.ISOSCELES_TRIANGLE,'parallelogram':MSO_SHAPE.PARALLELOGRAM,'chevron':MSO_SHAPE.CHEVRON,'trapezoid':MSO_SHAPE.TRAPEZOID}.get(r['geo'],MSO_SHAPE.RECTANGLE)
            add_rect(s,x,y,w,h,r['fill'],shape)
    # Keep the source text positions, hierarchy and approved font families. No text or metadata from source.
    text_count=0
    for r in txt:
        x,y,w,h=r['x']*W,r['y']*H,r['w']*W,r['h']*H;t=r['text']
        if w<.15 or h<.10:continue
        font=SAFE_FONTS.get(t['font'],'Microsoft YaHei')
        sz=min(t['size'],h*72*.84,110)
        if t['size']>42 or (r['y']<.22 and r['w']>.3 and t['size']>=24):
            word='主题标题' if index==0 else '页面标题'
        elif t['number']:word='00%'
        elif t['length']<=4:word='要点'
        elif t['size']>=24:word='小节标题'
        else:word='正文内容占位' if t['length']>9 else '文字占位'
        if w<.44:word='字'
        elif w<1.0:word=word[:2]
        if w*72/len(word)<sz:sz=w*72/len(word)*.85
        fillcol=r['fill']
        if fillcol and r['w']*r['h']>.01:add_rect(s,x,y,w,h,fillcol)
        localbg=fillcol or bg
        # Resolve contrast; preserve source colour only when readable on reconstructed background.
        col=t.get('color') or (pal['dark'] if bright(localbg)>.55 else 'FFFFFF')
        if abs(bright(col)-bright(localbg))<.30:col=pal['dark'] if bright(localbg)>.55 else 'FFFFFF'
        add_text(s,x,y,w,h,word,sz,col,font,t['size']>=26,PP_ALIGN.LEFT);text_count+=1
    if not text_count:add_text(s,.8,.65,11.5,1,'页面标题',32,pal['dark'],bold=True)
def write_deck(records,pal,out):
    p=new_deck();total=len(records)
    for i,res in enumerate(records):safe_page(p,res,pal,i,total)
    p.save(out)
def main():
    cli=argparse.ArgumentParser();cli.add_argument('source',type=Path);cli.add_argument('output',type=Path);cli.add_argument('--legacy',type=Path);args=cli.parse_args()
    source=args.source;out=args.output;out.mkdir(parents=True,exist_ok=True)
    inventory=[];combined=Counter()
    items=[(x,'PPTX') for x in sorted(source.rglob('*.pptx'))]
    if args.legacy and args.legacy.exists() and args.legacy.stat().st_size>1000:items.append((args.legacy,'旧PPT转换'))
    import fitz
    for pdf in sorted(source.rglob('*.pdf')):
        with fitz.open(pdf) as doc:
            if len(doc)>0 and doc[0].rect.width>doc[0].rect.height:items.append((pdf,'PDF演示稿'))
    for i,(f,fmt) in enumerate(items,1):
        ID=f'T{i:02}'
        try:
            records,pal,fonts=scan_pdf(f) if fmt=='PDF演示稿' else scan_pptx(f);combined.update(fonts)
            if not records:continue
            write_deck(records,pal,out/f'{ID}_脱敏可编辑版式.pptx')
            inventory.append(dict(id=ID,format=fmt,pages=len(records),raster=sum(x['raster'] for x in records),palette=pal,fonts=[x for x,n in fonts.most_common(12)]))
            # Contains only normalised geometry, palette, font tags, text-length category, no original strings.
            for r in records:
                for e in r['elements']:
                    if e['text'].get('has'):e['text']['length_category']='长' if e['text'].pop('length',0)>12 else '短'
            (out/f'{ID}_版式数据.json').write_text(json.dumps(records,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
            print(ID,fmt,len(records),'pages',inventory[-1]['raster'],'raster',flush=True)
        except Exception as ex:print(ID,'ERROR',type(ex).__name__,str(ex)[:120],flush=True)
    (out/'模板索引.json').write_text(json.dumps(inventory,ensure_ascii=False,indent=2),encoding='utf-8')
    print('TOTAL',len(inventory),sum(x['pages'] for x in inventory))
if __name__=='__main__':main()

