#!/usr/bin/env python3
"""MEDIA01-E: smoke multimodal sintético; no fotos personales ni GPU."""
import base64, json, struct, urllib.request, zlib

def chunk(tag, data):
    return struct.pack(">I",len(data))+tag+data+struct.pack(">I",zlib.crc32(tag+data)&0xffffffff)

size=128
rows=[]
for y in range(size):
    row=bytearray([0])
    for x in range(size):
        row.extend((255,0,0) if 32<=x<96 and 32<=y<96 else (255,255,255))
    rows.append(row)
png=b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",size,size,8,2,0,0,0))+chunk(b"IDAT",zlib.compress(b"".join(rows)))+chunk(b"IEND",b"")
model="/opt/modelos/lfm/LFM2.5-VL-3B-Q4_K_M.gguf"
payload={"model":model,"messages":[{"role":"user","content":[{"type":"text","text":"Describe esta imagen brevemente en español."},{"type":"image_url","image_url":{"url":"data:image/png;base64,"+base64.b64encode(png).decode()}}]}],"max_tokens":128,"temperature":0}
req=urllib.request.Request("http://skynet-media.pika.com.es:8080/v1/chat/completions",data=json.dumps(payload).encode(),headers={"Content-Type":"application/json"})
with urllib.request.urlopen(req,timeout=180) as r:
    result=json.load(r)
answer=result["choices"][0]["message"]["content"]
assert isinstance(answer,str) and answer.strip()
print("MODELO:",result.get("model"))
print("RESPUESTA:",answer)
print("USAGE:",result.get("usage"))
print("API_MULTIMODAL_OK; comprobar visualmente que describe cuadrado rojo y fondo blanco")
