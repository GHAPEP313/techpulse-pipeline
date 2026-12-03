"""Draft an Arabic MSA Short script from a source article with a free LLM (key from env, never in code).
Output is a DRAFT for human fact-check; nothing renders from it until approved (status field)."""
import json, os, sys, urllib.request
key=os.environ.get('LLM_API_KEY'); url=os.environ.get('LLM_BASE_URL','https://api.sambanova.ai/v1'); model=os.environ.get('LLM_MODEL','DeepSeek-V3-0324')
src=sys.argv[1]
if not key: print('No LLM_API_KEY set: draft step skipped (dry run).'); sys.exit(0)
text=urllib.request.urlopen(src,timeout=30).read().decode('utf8','ignore')[:12000]
prompt=("اكتب سكربت Short بالعربية الفصحى (7 أسطر قصيرة) من هذا النص فقط، بدون أي معلومة من خارجه، وكل اسم لاتيني يكتب أيضا لفظا بالعربية في حقل voice. "
 "أعد JSON: title, description, tags, lines[{cap,voice,tag,big,sub}], source. النص:\n"+text)
req=urllib.request.Request(url+'/chat/completions',json.dumps({'model':model,'messages':[{'role':'user','content':prompt}]}).encode(),{'Authorization':'Bearer '+key,'Content-Type':'application/json'})
r=json.load(urllib.request.urlopen(req,timeout=120))['choices'][0]['message']['content']
os.makedirs('out',exist_ok=True); open('out/draft.json','w').write(r); print('draft saved, status=needs_review')
