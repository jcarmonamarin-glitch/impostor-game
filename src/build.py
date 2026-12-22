import base64, json, pathlib
h = pathlib.Path(__file__).parent
F = h/'fonts'
face = lambda f, n, w: f'@font-face{{font-family:"{n}";font-weight:{w};font-display:swap;src:url(data:font/woff2;base64,{base64.b64encode((F/f).read_bytes()).decode()}) format("woff2")}}'
words = json.load(open(h/'words.json'))
wj = '{\n' + ',\n'.join(f'{json.dumps(k, ensure_ascii=False)}: {json.dumps(v, ensure_ascii=False)}' for k, v in words.items()) + '\n}'
s = (h/'src.html').read_text()
s = s.replace('/*FONTS*/', face('Dela.woff2', 'Dela Gothic One', 400) + '\n' + face('Figtree.woff2', 'Figtree', '400 800')).replace('/*WORDS*/', wj)
(h.parent/'index.html').write_text(s)
print(len(s))
