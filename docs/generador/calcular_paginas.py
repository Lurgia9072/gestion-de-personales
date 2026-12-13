import json, re, subprocess, sys
pdf, meta, out = sys.argv[1:4]
m = json.load(open(meta))
n = int(re.search(r'Pages:\s+(\d+)', subprocess.check_output(['pdfinfo', pdf]).decode()).group(1))
pages = []
for i in range(1, n + 1):
    t = subprocess.check_output(['pdftotext', '-f', str(i), '-l', str(i), '-layout', pdf, '-']).decode()
    pages.append(re.sub(r'\s+', ' ', t))
norm = lambda s: re.sub(r'\s+', ' ', s).strip()
# fin de índices: página que contiene 'ÍNDICE DE TABLAS' + 1 (las listas pueden ocupar varias)
start = next(i for i, p in enumerate(pages) if 'RESUMEN El presente informe' in p or ('RESUMEN' in p and 'El presente informe' in p))
res = {}
def find(items, keyfn):
    cur = start
    for bm, text in items:
        key = keyfn(text)
        for j in range(cur, n):
            if key in pages[j]:
                res[bm] = j + 1; cur = j; break
        else:
            print('NO', text, file=sys.stderr)
def hkey(t):
    if t.startswith('CAPÍTULO'):
        return t.split('. ', 1)[1].upper()[:30]
    if t in ('Resumen','Introducción','Conclusiones y recomendaciones','Glosario','Bibliografía','Anexos'):
        return t.upper()
    if t.startswith('Anexo 0'):
        return t[:9].replace('.', ':')
    return norm(t)[:45]
find(m['toc'], hkey)
find(m['figs'], lambda t: norm(t)[:40])
find(m['tabs'], lambda t: norm(t)[:40])
json.dump(res, open(out, 'w'), indent=1)
print(len(res), 'start page', start + 1)
