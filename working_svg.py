"""A4 dimensioned vector drawings for funnel definitions."""
from html import escape
from pathlib import Path
from funnel_config import ROOT, validate, part_id, gridfinity_profile

def dimensions(item):
    p = validate(item)
    flare, height, wall = p['flare'], p['height'], p['wall']
    if p['type'] == 'circle':
        w = d = 2 * p['bottom_radius']
        tube = p['tube_height']
    elif p['type'] == 'gridfinity':
        profile = gridfinity_profile(p)
        w, d, tube = profile['bottom_width'], profile['bottom_depth'], profile['height']
    else:
        w, d, tube = p['bottom_width'], p['bottom_length'], p['tube_height']
    insert_w = profile['top_width'] if p['type'] == 'gridfinity' else w
    insert_d = profile['top_depth'] if p['type'] == 'gridfinity' else d
    return {'bottom_width':w,'bottom_depth':d,'insert_width':insert_w,'insert_depth':insert_d,'top_width':insert_w+2*flare,'top_depth':insert_d+2*flare,
            'height':height,'tube':tube,'total_height':height+tube,'wall':wall}

def drawing(item):
    p = validate(item); q = dimensions(p)
    f = lambda value: f'{value:.2f}'.rstrip('0').rstrip('.')
    # Independently scaled orthographic top and front projections.
    scale = min(68/q['top_width'], 68/q['top_depth'])
    tw, td = q['top_width']*scale, q['top_depth']*scale
    bw, bd = q['bottom_width']*scale, q['bottom_depth']*scale
    cx, cy = 56, 91
    if p['type'] == 'circle':
        top = f'<ellipse cx="{cx}" cy="{cy}" rx="{tw/2}" ry="{td/2}"/><ellipse class="hidden" cx="{cx}" cy="{cy}" rx="{bw/2}" ry="{bd/2}"/>'
    else:
        rt = ((3.75 if p['type'] == 'gridfinity' else 3)+p['flare'])*scale
        rb = (0.8 if p['type'] == 'gridfinity' else 3)*scale
        top = f'<rect x="{cx-tw/2}" y="{cy-td/2}" width="{tw}" height="{td}" rx="{rt}"/><rect class="hidden" x="{cx-bw/2}" y="{cy-bd/2}" width="{bw}" height="{bd}" rx="{rb}"/>'
    sf = min(65/q['top_width'], 95/q['total_height'])
    xt = q['top_width']*sf/2; xb = q['bottom_width']*sf/2
    xj = q['insert_width']*sf/2
    ytop, yjoin, ybottom = 162-q['total_height']*sf, 162-q['tube']*sf, 162
    inner_t = (q['top_width']/2-q['wall'])*sf
    inner_b = (q['bottom_width']/2-q['wall'])*sf
    if p['type'] == 'gridfinity':
        xm = xb + 0.8*sf
        ymid_top, ymid_bottom = ybottom-2.6*sf, ybottom-0.8*sf
        left_outer = f'L {151-xj} {yjoin} L {151-xm} {ymid_top} L {151-xm} {ymid_bottom} L {151-xb} {ybottom}'
        right_outer = f'L {151+xj} {yjoin} L {151+xm} {ymid_top} L {151+xm} {ymid_bottom} L {151+xb} {ybottom}'
        detail = '''<text x="20" y="137" class="strong">FOOT PROFILE / ENLARGED</text>
<path class="section" d="M 55 173 L 51 169 L 51 160 L 40.25 149.25 L 63 149.25 L 63 173 Z"/>
<line class="rule" x1="68" y1="149.25" x2="68" y2="173"/><line class="rule" x1="66" y1="149.25" x2="70" y2="149.25"/><line class="rule" x1="66" y1="160" x2="70" y2="160"/><line class="rule" x1="66" y1="169" x2="70" y2="169"/><line class="rule" x1="66" y1="173" x2="70" y2="173"/>
<text x="72" y="155" class="small">2.15 mm / 45°</text><text x="72" y="165" class="small">1.8 mm / straight</text><text x="72" y="172" class="small">0.8 mm / 45°</text>'''
    else:
        left_outer = f'L {151-xb} {yjoin} L {151-xb} {ybottom}'
        right_outer = f'L {151+xb} {yjoin} L {151+xb} {ybottom}'
        detail = ''
    title = escape(part_id(p).replace('_',' ').title())
    title_size = max(3.1, min(6.5, 145/max(1,len(title))))
    params = '  ·  '.join(f'{escape(k.replace("_", " "))}: {f(v)}' for k,v in p.items() if k not in ('name','type','taxonomy_name'))
    # Wrap parameters into short, legible lines.
    groups=[]; line=''
    for part in params.split('  ·  '):
        if len(line)+len(part)>70: groups.append(line); line=part
        else: line += ('  ·  ' if line else '')+part
    if line: groups.append(line)
    param_lines=''.join(f'<text x="18" y="{230+i*6}">{part}</text>' for i,part in enumerate(groups))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" viewBox="0 0 210 297" role="img" aria-label="Dimensioned drawing of {title}">
<style>text{{font-family:Arial,sans-serif;fill:#243632;font-size:3px}} .small{{font-size:2.5px}} .strong{{font-weight:bold}} .shape{{fill:none;stroke:#153f3e;stroke-width:.45;stroke-linejoin:round}} .section{{fill:#b5d9d4;stroke:#153f3e;stroke-width:.20;stroke-linejoin:round}} .hidden{{stroke-dasharray:2 1;stroke:#647d77;stroke-width:.35}} .dim{{fill:none;stroke:#117b79;stroke-width:.3;marker-start:url(#a);marker-end:url(#a)}} .rule{{stroke:#9aaba6;stroke-width:.25}}</style>
<defs><marker id="a" markerWidth="4" markerHeight="4" refX="2" refY="2" orient="auto-start-reverse" markerUnits="strokeWidth"><path d="M 4 0 L 0 2 L 4 4" fill="none" stroke="#117b79" stroke-width=".6"/></marker></defs>
<rect width="210" height="297" fill="#fff"/><text x="15" y="17" class="strong" style="font-size:{title_size}px">{title}</text>
<text x="15" y="24" class="small">FUNNEL WORKSHOP  /  DIMENSIONED DRAWING  /  {escape(p['type'].upper())}</text><line class="rule" x1="15" y1="29" x2="195" y2="29"/>
<text x="20" y="39" class="strong">TOP VIEW</text><text x="112" y="39" class="strong">CENTRE SECTION</text>
<g class="shape">{top}</g><path class="section" d="M {151-xt} {ytop} {left_outer} L {151-inner_b} {ybottom} L {151-inner_b} {yjoin} L {151-inner_t} {ytop} Z"/><path class="section" d="M {151+xt} {ytop} {right_outer} L {151+inner_b} {ybottom} L {151+inner_b} {yjoin} L {151+inner_t} {ytop} Z"/>
<line class="dim" x1="{cx-tw/2}" y1="{cy-td/2-8}" x2="{cx+tw/2}" y2="{cy-td/2-8}"/><text x="{cx}" y="{cy-td/2-10}" text-anchor="middle">{f(q['top_width'])} mm</text>
<line class="dim" x1="{cx-tw/2-7}" y1="{cy-td/2}" x2="{cx-tw/2-7}" y2="{cy+td/2}"/><text x="{cx-tw/2-9}" y="{cy}" text-anchor="middle" transform="rotate(-90 {cx-tw/2-9} {cy})">{f(q['top_depth'])} mm</text>
<line class="dim" x1="{151-xb}" y1="168" x2="{151+xb}" y2="168"/><text x="151" y="173" text-anchor="middle">{f(q['bottom_width'])} mm</text>
<line class="dim" x1="189" y1="{ytop}" x2="189" y2="{ybottom}"/><text x="192" y="{(ytop+ybottom)/2}" text-anchor="middle" transform="rotate(-90 192 {(ytop+ybottom)/2})">{f(q['total_height'])} mm overall</text>
{detail}<text x="20" y="185" class="small">Dashed outline: outside of the bottom projected through the top.</text><text x="20" y="191" class="small">Views independently scaled. Dimensions are nominal; all values are mm.</text>
<line class="rule" x1="15" y1="201" x2="195" y2="201"/><text x="15" y="211" class="strong" style="font-size:4px">Dimensions and parameters</text>
<text x="18" y="220">Top {f(q['top_width'])} × {f(q['top_depth'])} mm  ·  Bottom {f(q['bottom_width'])} × {f(q['bottom_depth'])} mm</text>
{param_lines}<text x="18" y="258" class="small">Height above outlet: {f(q['height'])} mm  ·  Outlet / insert depth: {f(q['tube'])} mm  ·  Wall: {f(q['wall'])} mm</text>
<line class="rule" x1="15" y1="276" x2="195" y2="276"/><text x="15" y="283" class="small">AI-generated CAD illustration. Errors possible. Physical fit not verified.</text><text x="195" y="289" text-anchor="end" class="small">A4  /  1 OF 1</text></svg>'''

def main(items=None, output=None, **kwargs):
    from funnel_config import load
    import cairosvg
    from PIL import Image, UnidentifiedImageError
    root = Path(output) if output else ROOT / 'parts'
    for item in items if items is not None else load():
        folder = root / part_id(item); folder.mkdir(parents=True, exist_ok=True)
        svg = drawing(item)
        svg_path, pdf_path, png_path = folder/'dimensioned.svg', folder/'dimensioned.pdf', folder/'dimensioned.png'
        same_svg = svg_path.is_file() and svg_path.read_text(encoding='utf-8') == svg
        valid_pdf = False
        if pdf_path.is_file():
            with pdf_path.open('rb') as f:
                valid_pdf = f.read(5) == b'%PDF-'
                if valid_pdf:
                    f.seek(0, 2)
                    size = f.tell()
                    f.seek(max(0, size - 2048))
                    valid_pdf = b'%%EOF' in f.read()
        valid_png = False
        if png_path.is_file():
            try:
                with Image.open(png_path) as image:
                    valid_png = image.format == 'PNG' and image.size == (1654, 2339)
                    image.verify()
            except (OSError, ValueError, UnidentifiedImageError):
                valid_png = False
        if not same_svg:
            svg_path.write_text(svg, encoding='utf-8')
        if not same_svg or not valid_pdf:
            cairosvg.svg2pdf(bytestring=svg.encode('utf-8'), write_to=str(pdf_path))
        if not same_svg or not valid_png:
            cairosvg.svg2png(bytestring=svg.encode('utf-8'), write_to=str(png_path), output_width=1654, output_height=2339)

if __name__ == '__main__': main()
