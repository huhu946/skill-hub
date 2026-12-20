"""Build a real-photo slide background with a local graduated blur and tint."""
import argparse
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageOps

def unit(value):
    v=float(value)
    if not 0 <= v <= 1: raise argparse.ArgumentTypeError("expected 0..1")
    return v

def region(value):
    try: x,y,w,h=map(unit,value.split(","))
    except (ValueError, argparse.ArgumentTypeError): raise argparse.ArgumentTypeError("use x,y,w,h in 0..1")
    if w == 0 or h == 0 or x+w > 1 or y+h > 1:
        raise argparse.ArgumentTypeError("region must lie within the image")
    return x,y,w,h

def smooth(v):
    v=max(0,min(1,v))
    return v*v*(3-2*v)

def make_scene(a):
    if a.near >= a.far: raise ValueError("--near must be below --far")
    if a.base_opacity > a.opacity: raise ValueError("--base-opacity cannot exceed --opacity")
    with Image.open(a.source) as original:
        photo=ImageOps.fit(ImageOps.exif_transpose(original).convert("RGB"),(a.width,a.height),
                           Image.Resampling.LANCZOS,centering=(a.center_x,a.center_y))
    horizontal=a.side in ("left","right")
    length=a.width if horizontal else a.height
    samples=[]
    for i in range(length):
        distance=i/max(1,length-1)
        if a.side in ("right","bottom"): distance=1-distance
        samples.append(round(255*(1-smooth((distance-a.near)/(a.far-a.near)))))
    mask=Image.new("L",(length,1) if horizontal else (1,length))
    mask.putdata(samples)
    mask=mask.resize(photo.size,Image.Resampling.BILINEAR)
    # Feathered regions preserve the sharp photographed subject.
    protect=Image.new("L",photo.size,0); draw=ImageDraw.Draw(protect)
    for x,y,w,h in a.protect:
        draw.rectangle((int(x*a.width),int(y*a.height),int((x+w)*a.width),int((y+h)*a.height)),fill=255)
    protect=protect.filter(ImageFilter.GaussianBlur(max(2,round(min(a.width,a.height)*.022))))
    from PIL import ImageChops
    mask=ImageChops.multiply(mask,ImageOps.invert(protect))
    blurred=Image.composite(photo.filter(ImageFilter.GaussianBlur(a.blur)),photo,mask)
    tint=Image.new("RGB",photo.size,"#"+a.tone.lstrip("#"))
    wash=mask.point(lambda v: round(255*a.base_opacity+(a.opacity-a.base_opacity)*v))
    wash=ImageChops.multiply(wash,ImageOps.invert(protect))
    result=Image.composite(tint,blurred,wash)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    result.save(a.output,quality=95) if a.output.suffix.lower() in (".jpg",".jpeg") else result.save(a.output)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path);p.add_argument("output",type=Path)
    p.add_argument("--width",type=int,default=1920);p.add_argument("--height",type=int,default=1080)
    p.add_argument("--center-x",type=unit,default=.5);p.add_argument("--center-y",type=unit,default=.5)
    p.add_argument("--side",choices=("left","right","top","bottom"),default="left");p.add_argument("--tone",default="102B42")
    p.add_argument("--near",type=unit,default=.15);p.add_argument("--far",type=unit,default=.75)
    p.add_argument("--blur",type=float,default=24);p.add_argument("--opacity",type=unit,default=.86)
    p.add_argument("--base-opacity",type=unit,default=.06);p.add_argument("--protect",type=region,action="append",default=[])
    a=p.parse_args()
    if a.source.resolve()==a.output.resolve(): p.error("source and output must differ")
    if a.width<=0 or a.height<=0 or a.blur<0: p.error("invalid dimensions or blur")
    make_scene(a)
if __name__=="__main__": main()

