s=open('template.html').read()
for k,f in [('__DATA__','data.json'),('__LINES__','lines.json'),('__LABELS__','labels.json')]:
    s=s.replace(k,open(f).read().replace('</','<\\/'))
open('index.html','w').write(s); print(len(s)/1e6,'MB')
