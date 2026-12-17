"""Run from the repository root. Raw, unmodified generation is saved before scoring."""
import argparse
import json
import hashlib
import time
from pathlib import Path
from dataset.generator import DATA, ROOT, read
from .baseline import rules,messages,demonstrations
from .metrics import summarize

MODEL='Qwen/Qwen3.5-0.8B'
REVISION='2fc06364715b967f1860aea9cf38778875588b17'
FREEZE=ROOT/'evidence/freeze.json'
OUT=ROOT/'results'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def hashes():
    paths=[DATA/f'{s}.jsonl' for s in ('test','validation','train')]
    paths+=list((ROOT/'benchmark').glob('*.py'))+list((ROOT/'dataset').glob('*.py'))
    paths+=[ROOT/'adaption/blueprint.txt']
    return {p.relative_to(ROOT).as_posix():digest(p) for p in sorted(paths)}


def freeze():
    for mode in ('B1','B2','B3'):
        result=json.loads((OUT/f'{mode}_validation.json').read_text())
        assert result['n']==100 and result['hashes']==hashes()
        if mode!='B1' and result['accuracy']>=.95:
            raise ValueError('Revisit difficulty before freezing')
    with FREEZE.open('x') as f:
        json.dump(hashes(),f,indent=2)


def load_model(adapter):
    import torch
    from transformers import AutoTokenizer,AutoModelForCausalLM
    device='cuda' if torch.cuda.is_available() else 'cpu'
    torch.manual_seed(712)
    tok=AutoTokenizer.from_pretrained(MODEL,revision=REVISION,padding_side='left')
    model=AutoModelForCausalLM.from_pretrained(MODEL,revision=REVISION,
        dtype=torch.bfloat16 if device=='cuda' else torch.float32).to(device)
    if adapter:
        from peft import PeftModel
        path=Path(adapter)
        config=json.loads((path/'adapter_config.json').read_text())
        assert config['base_model_name_or_path']==MODEL and (path/'adapter_model.safetensors').is_file()
        model=PeftModel.from_pretrained(model,adapter).merge_and_unload()
    model.eval()
    return model,tok


def generate(model,tok,prompts,mode,examples):
    import torch
    templates=[tok.apply_chat_template(messages(p,mode,examples),tokenize=False,
               add_generation_prompt=True,enable_thinking=False) for p in prompts]
    inputs=tok(templates,return_tensors='pt',padding=True,add_special_tokens=False).to(model.device)
    with torch.inference_mode():
        out=model.generate(**inputs,do_sample=False,max_new_tokens=384,pad_token_id=tok.pad_token_id)
    return tok.batch_decode(out[:,inputs.input_ids.shape[1]:],skip_special_tokens=True)


def evaluate(mode,split,batch,model=None,tok=None):
    rows=read(DATA/f'{split}.jsonl')
    examples=demonstrations() if mode=='B3' else []
    name=OUT/f'{mode}_{split}'
    if mode=='B1':
        batch=1
    raw_path=name.with_suffix('.jsonl')
    config=dict(mode=mode,split=split,hashes=hashes(),batch=batch,
                model=MODEL if model else 'visible-text rules',revision=REVISION if model else None)
    meta=name.with_suffix('.meta.json')
    if raw_path.exists():
        assert json.loads(meta.read_text())==config, 'Mismatched partial run'
    else:
        meta.write_text(json.dumps(config,indent=2))
    preds=read(raw_path) if raw_path.exists() else []
    for x,p in zip(rows,preds):
        assert digest_prompt(x['prompt'])==p['id']
    with raw_path.open('a',encoding='utf-8',newline='\n') as f:
        for i in range(len(preds),len(rows),batch):
            prompts=[x['prompt'] for x in rows[i:i+batch]]
            start=time.perf_counter()
            raw=[rules(p) for p in prompts] if mode=='B1' else generate(model,tok,prompts,mode,examples)
            ms=(time.perf_counter()-start)*1000/len(raw)
            for prompt,response in zip(prompts,raw,strict=True):
                pred=dict(id=digest_prompt(prompt),raw=response,ms=ms)
                f.write(json.dumps(pred)+'\n')
                preds.append(pred)
            f.flush()
            if len(preds)%20==0 or i==0:
                print(mode,split,len(preds),round(ms,2),'ms/record',flush=True)
    result=dict(**config,**summarize(rows,preds))
    name.with_suffix('.json').write_text(json.dumps(result,indent=2))
    print({k:result[k] for k in ('accuracy','macro_f1','schema_valid','pair_accuracy','exact_evidence')})


def digest_prompt(p):
    return hashlib.sha256(p.encode()).hexdigest()


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('mode',choices=['B1','B2','B3','base','M1','freeze'])
    p.add_argument('--split',choices=['validation','test'],default='validation')
    p.add_argument('--batch',type=int,default=16)
    p.add_argument('--adapter')
    a=p.parse_args()
    if a.mode=='freeze':
        freeze()
    else:
        if a.split=='test' or a.mode=='M1':
            assert json.loads(FREEZE.read_text())==hashes()
        assert bool(a.adapter)==(a.mode=='M1')
        args=load_model(a.adapter) if a.mode!='B1' else (None,None)
        for mode in (['B2','B3'] if a.mode=='base' else [a.mode]):
            evaluate(mode,a.split,a.batch,*args)
