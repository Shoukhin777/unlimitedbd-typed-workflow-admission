from __future__ import annotations
import json, hashlib, re

def obj(value, required, optional=()):
    if not isinstance(value,dict) or not required.issubset(value) or set(value)-set(required)-set(optional):
        raise ValueError("invalid object fields")

def label(value):
    if not isinstance(value,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,119}",value):
        raise ValueError("invalid identifier")
    return value

def labels(value):
    if not isinstance(value,list) or len(value)>10000: raise ValueError("invalid identifiers")
    result=[label(x) for x in value]
    if len(set(result))!=len(result): raise ValueError("duplicate identifier")
    return sorted(result)

def integer(value, lo, hi):
    if type(value) is not int or not lo<=value<=hi: raise ValueError("integer out of range")
    return value

def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode()).hexdigest()
import hashlib, re
def evaluate(d):
    obj(d, {'schemas','workflow','params','request_id'})
    schemas = d['schemas']; workflow = label(d['workflow']); rid=label(d['request_id'])
    if not isinstance(schemas,dict) or workflow not in schemas: raise ValueError("unknown workflow")
    schema=schemas[workflow]; params=d['params']
    if not isinstance(schema,dict) or not isinstance(params,dict) or set(params)!=set(schema): raise ValueError("fields must match schema")
    for key, rule in schema.items():
        label(key); obj(rule, {'kind'}, {'max_length','choices'})
        value=params[key]; kind=rule['kind']
        if kind not in ('text','filename','enum','integer','boolean'): raise ValueError("unknown field type")
        if kind in ('text','filename','enum'):
            size=integer(rule.get('max_length',120),1,4000)
            if not isinstance(value,str) or not value.strip() or len(value)>size or any(ord(c)<32 for c in value): raise ValueError("invalid text")
            if kind=='filename' and (not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_. -]*',value) or value.endswith(('.',' ')) or value.split('.')[0].upper() in {'CON','PRN','AUX','NUL',*[f'COM{i}' for i in range(1,10)],*[f'LPT{i}' for i in range(1,10)]}): raise ValueError("unsafe filename")
            if kind=='enum' and (not isinstance(rule.get('choices'),list) or value not in rule['choices']): raise ValueError("unsupported enum")
        elif kind=='integer': integer(value,-10**9,10**9)
        elif type(value) is not bool: raise ValueError("expected boolean")
    return {'admitted':True,'workflow':workflow,'request_id':rid,'digest':digest({'workflow':workflow,'params':params})}
