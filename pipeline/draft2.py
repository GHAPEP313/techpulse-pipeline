"""Two-model script drafting. Reads jobs/<dir>/topic.json {title, sources:[url,...]}.
Gemini (free tier) writes draft A; SambaNova (if its key works) writes draft B. Both are DRAFTS for the human fact-check gate.
Keys come only from env (GitHub Actions secrets). Nothing is rendered or published here."""
import json, os, sys, re, time, urllib.request, urllib.error
d = sys.argv[1]
topic = json.load(open(os.path.join(d, 'topic.json')))
def fetch(u):
    req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'})
    t = urllib.request.urlopen(req, timeout=30).read().decode('utf8', 'ignore')
    t = re.sub(r'(?s)<(script|style|nav|footer|header)[^>]*>.*?</\1>', ' ', t)
    t = re.sub(r'<[^>]+>', ' ', t)
    return re.sub(r'\s+', ' ', t)[:7000]
src = ''
for i, u in enumerate(topic['sources'], 1):
    txt = (topic.get('texts') or [None] * 9)[i - 1]
    if txt: src += f'\n[مصدر {i}] {u}\n' + txt; continue
    try: src += f'\n[مصدر {i}] {u}\n' + fetch(u)
    except Exception as e: src += f'\n[مصدر {i}] {u}\n(تعذر الجلب: {e})'
open(os.path.join(d, 'sources_fetched.txt'), 'w').write(src)
prompt = ("اكتب سكربت فيديو Short بالعربية الفصحى المبسطة (حوالي 30 ثانية، 7 إلى 8 أسطر قصيرة) عن الموضوع: " + topic['title'] +
 ". استخدم المعلومات الموجودة في المصدرين أدناه فقط، ولا تضف أي معلومة أو رقم من خارجهما، وانسب كل ادعاء لمصدره. "
 "كل اسم لاتيني يكتب في حقل cap بالحروف اللاتينية وفي حقل voice لفظا بالعربية. "
 "أعد JSON فقط بهذا الشكل: {title, description, tags, lines:[{cap, voice, tag, big, sub, src}], visual_notes:[وصف مشهد عام بلا أشخاص حقيقيين]}. المصادر:" + src)
out = {}
# Gemini
gk = os.environ.get('GEMINI_API_KEY')
if gk:
    try:
        h = {'x-goog-api-key': gk}
        ms = json.load(urllib.request.urlopen(urllib.request.Request('https://generativelanguage.googleapis.com/v1beta/models?pageSize=200', headers=h), timeout=30))['models']
        names = [m['name'].split('/')[-1] for m in ms if 'generateContent' in m.get('supportedGenerationMethods', [])]
        out['gemini_models_available'] = names
        order = [n for n in names if re.fullmatch(r'gemini-[\d.]+-flash', n)] + [n for n in names if re.fullmatch(r'gemini-[\d.]+-flash-lite', n)]
        order.sort(key=lambda n: (-float(re.search(r'gemini-([\d.]+)', n).group(1)), 'lite' in n))
        for n in order[:9]:
            try:
                body = json.dumps({'contents': [{'parts': [{'text': prompt}]}], 'generationConfig': {'responseMimeType': 'application/json'}}).encode()
                r = json.load(urllib.request.urlopen(urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{n}:generateContent', body, {**h, 'Content-Type': 'application/json'}), timeout=120))
                out['gemini_model_used'] = n
                open(os.path.join(d, 'draft_gemini.json'), 'w').write(r['candidates'][0]['content']['parts'][0]['text'])
                break
            except Exception as e: out.setdefault('gemini_errors', []).append(f'{n}: {e}')
    except Exception as e: out['gemini_error'] = str(e)
else: out['gemini'] = 'no key'
# SambaNova
sk = os.environ.get('LLM_API_KEY')
if sk:
    try:
        base = 'https://api.sambanova.ai/v1'
        ms = json.load(urllib.request.urlopen(urllib.request.Request(base + '/models', headers={'Authorization': 'Bearer ' + sk}), timeout=30))
        ids = [m['id'] for m in ms.get('data', [])]
        out['sambanova_models_available'] = ids
        prefs = [i for i in ['gpt-oss-120b', 'GLM-5.3', 'MiniMax-M3.1-Flash'] if i in ids] + [i for i in ids if i not in ('gpt-oss-120b', 'GLM-5.3', 'MiniMax-M3.1-Flash')]
        for pick in prefs:
            ok = False
            for attempt in range(3):
                try:
                    body = json.dumps({'model': pick, 'messages': [{'role': 'user', 'content': prompt}]}).encode()
                    r = json.load(urllib.request.urlopen(urllib.request.Request(base + '/chat/completions', body, {'Authorization': 'Bearer ' + sk, 'Content-Type': 'application/json'}), timeout=180))
                    out['sambanova_model_used'] = pick
                    open(os.path.join(d, 'draft_sambanova.json'), 'w').write(r['choices'][0]['message']['content'])
                    ok = True; break
                except urllib.error.HTTPError as e:
                    out.setdefault('sambanova_errors', []).append(f'{pick}: HTTP {e.code}')
                    if e.code in (429, 503): time.sleep(20)
                    else: break
            if ok: break
    except urllib.error.HTTPError as e: out['sambanova_error'] = f'HTTP {e.code}'
    except Exception as e: out['sambanova_error'] = str(e)
else: out['sambanova'] = 'no key'
json.dump(out, open(os.path.join(d, 'draft_report.json'), 'w'), indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in out.items() if 'available' not in k}, ensure_ascii=False))
