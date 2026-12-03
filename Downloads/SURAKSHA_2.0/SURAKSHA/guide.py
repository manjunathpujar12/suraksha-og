"""Retrieve reviewed records locally. The optional model selects evidence, never writes claims."""
import json
import os
import re
from urllib.request import Request, urlopen
from engine import evaluate

INTENTS = {
    'tracking':'application status|track my|आवेदन की स्थिति|ಅರ್ಜಿಯ ಸ್ಥಿತಿ',
    'steps':'apply|enrol|enroll|where|application process|अर्ज़ी|आवेदन|ಅರ್ಜಿ|ನೋಂದಣಿ',
    'documents':'document|paperwork|दस्तावेज|कागज|ದಾಖಲೆ',
    'cost':'premium|cost|price|contribution|प्रीमियम|लागत|किस्त|ಕಂತು|ವೆಚ್ಚ|ಪ್ರೀಮಿಯಂ',
    'rules':'eligib|qualify|age|year.old|पात्र|उम्र|वर्ष|ಅರ್ಹ|ವಯಸ್ಸು|ವರ್ಷ',
    'notes':'exclusion|waiting|limit|excluded|अपवाद|प्रतीक्षा|ನಿರ್ಬಂಧ|ಮಿತಿ',
}
FACETS = {'farmer':'farmer|crop|किसान|फसल|ರೈತ|ಬೆಳೆ','women':'women|pregnan|महिला|गर्भ|ಮಹಿಳೆ|ಗರ್ಭ',
          'worker':'worker|श्रमिक|मजदूर|ಕಾರ್ಮಿಕ','employee':'employee|कर्मचारी|ನೌಕರ',
          'senior':'senior|elderly|वरिष्ठ|ಹಿರಿಯ','child':'child|infant|बच्च|ಮಕ್ಕ',
          'life':'life|जीवन|ಜೀವ','health':'health|hospital|स्वास्थ्य|ಆರೋಗ್ಯ','accident':'accident|दुर्घटना|ಅಪಘಾತ'}
SCOPE = r'insurance|scheme|benefit|बीमा|योजना|ವಿಮೆ|ಯೋಜನೆ'
def eligible_at_age(v,age):
    return 0<=age<=125 and evaluate(v['rule'],{'age':age}).state!='no'

def model_select(question, candidates, default):
    key=os.getenv('OPENAI_API_KEY')
    if not key: return default
    evidence=[{'id':v['id'],'summary':v['overview']['text']['en']} for v in candidates]
    body={'model':os.getenv('OPENAI_MODEL','gpt-4o-mini'),'response_format':{'type':'json_object'},
          'messages':[{'role':'system','content':'Route this insurance question to supplied evidence. Return JSON with rows: array of {id,section}. section is overview, rules, steps, documents, cost, tracking or notes. For unrelated questions or missing evidence return empty rows. Never infer personal eligibility.'},
                      {'role':'user','content':json.dumps({'question':question,'evidence':evidence,'local_selection':default},ensure_ascii=False)}]}
    req=Request('https://api.openai.com/v1/chat/completions',data=json.dumps(body).encode(),headers={'Content-Type':'application/json','Authorization':'Bearer '+key})
    try:
        with urlopen(req,timeout=5) as reply:
            rows=json.loads(json.load(reply)['choices'][0]['message']['content'])['rows']
        allowed={v['id'] for v in candidates}
        return [{'id':r['id'],'section':r['section']} for r in rows[:4] if r['id'] in allowed and r['section'] in {*INTENTS,'overview','notes'}]
    except (OSError,ValueError,TypeError,KeyError,IndexError,AttributeError): return default

def retrieve(question, records, state):
    q=question.casefold()
    # Discovery never needs an identity or account number.
    if re.search(r'\d[\d -]{7,}\d',q):return []
    if re.search(r'weather|cricket|recipe|passport|मौसम|क्रिकेट|ಹವಾಮಾನ|ಕ್ರಿಕೆಟ್',q) and not re.search(SCOPE,q):
        return []
    compact=lambda x:re.sub(r'[\s-]','',x.casefold())
    selected=[v for v in records if compact(v['id']) in compact(q) or any(n.casefold() in q for n in v['name'].values())]
    section=next((k for k,expr in INTENTS.items() if re.search(expr,q)),'overview')
    facets=[k for k,expr in FACETS.items() if re.search(expr,q)]
    region=next((r for r,expr in [('Karnataka','karnataka|ಕರ್ನಾಟಕ|कर्नाटक'),('Kerala','kerala|ಕೇರಳ|केरल')] if re.search(expr,q)),None)
    age=re.search(r'(\d{1,3})\s*[- ]?(?:year|yr|वर्ष|साल|ವರ್ಷ)',q)
    if not selected:
        if not (facets or region or age or section!='overview' or re.search(SCOPE,q)):return []
        prior={row['id'] for row in state.get('response',[])}
        selected=[v for v in records if v.get('scheme_status','active')=='active'
                  and (not prior or facets or region or age or section=='overview' or v['id'] in prior)
                  and (not region or v.get('jurisdiction') in ('Central',region))
                  and (not facets or set(facets).intersection([v['kind'],*v.get('tags',[])]))
                  and (not age or eligible_at_age(v,int(age[1])))]
        if region:selected.sort(key=lambda v:v.get('jurisdiction')!=region)
    if section == 'tracking':
        return [{'id':v['id'],'section':'tracking'} for v in selected if any(x['id']=='tracking' for x in v['sources'])]
    default=[{'id':v['id'],'section':section} for v in selected[:4]]
    if not selected:return []
    return model_select(question,selected[:8],default)
