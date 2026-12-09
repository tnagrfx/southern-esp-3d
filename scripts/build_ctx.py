s=open('template_ctx.html').read()
for k,f in [('__DATA__','data.json'),('__LINES__','lines.json'),('__LABELS__','labels.json'),('__CTX__','ctx.json'),('__CTXLAB__','ctx_labels.json')]:
    s=s.replace(k,open(f).read().replace('</','<\\/'))
open('index_ctx.html','w').write(s); print(len(s)/1e6,'MB')
