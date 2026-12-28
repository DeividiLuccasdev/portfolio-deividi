"""Codifica quadros JPEG em MP4 (H.264) com o WebCodecs do Chrome, sem FFmpeg."""

import base64
import struct
from pathlib import Path

FPS, LARGURA, ALTURA = 30, 1920, 1080

JS_INICIO = """([w,h,fps])=>{
  window.saida=[];window.desc=null;window.falha=null;window.n=0;
  window.cv=new OffscreenCanvas(w,h);window.cx=cv.getContext('2d');
  window.enc=new VideoEncoder({output:(c,m)=>{
    const b=new Uint8Array(c.byteLength);c.copyTo(b);
    if(m.decoderConfig?.description)desc=new Uint8Array(m.decoderConfig.description);
    saida.push([b,c.type==='key'])},error:e=>{falha=String(e)}});
  enc.configure({codec:'avc1.640028',width:w,height:h,framerate:fps,bitrate:3500000,
    latencyMode:'quality',avc:{format:'avc'}});
}"""
JS_QUADRO = """async([b64,vezes,fps])=>{
  const r=await fetch('data:image/jpeg;base64,'+b64);
  const im=await createImageBitmap(await r.blob());cx.drawImage(im,0,0,cv.width,cv.height);
  for(let i=0;i<vezes;i++){
    const f=new VideoFrame(cv,{timestamp:Math.round(n*1e6/fps),duration:Math.round(1e6/fps)});
    enc.encode(f,{keyFrame:n%60===0});f.close();n++}
  while(enc.encodeQueueSize>8)await new Promise(r=>setTimeout(r,4));
  if(falha)throw new Error(falha);
}"""
JS_FIM = """async()=>{await enc.flush();if(falha)throw new Error(falha);
  const b=u=>{let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode(...u.subarray(i,i+32768));return btoa(s)};
  return{desc:b(desc),q:saida.map(([u,k])=>[b(u),k])}}"""


def caixa(tipo, *partes):
    corpo = b"".join(partes)
    return struct.pack(">I4s", len(corpo) + 8, tipo) + corpo


def u32(*v):
    return struct.pack(f">{len(v)}I", *v)


def montar_mp4(avcc, amostras):
    n, w, h = len(amostras), LARGURA, ALTURA
    matriz = u32(0x10000, 0, 0, 0, 0x10000, 0, 0, 0, 0x40000000)
    avc1 = caixa(b"avc1", bytes(6), struct.pack(">H", 1), bytes(16),
                 struct.pack(">HH", w, h), u32(0x480000, 0x480000, 0),
                 struct.pack(">H", 1), bytes(32), struct.pack(">Hh", 24, -1),
                 caixa(b"avcC", avcc))
    chaves = [i + 1 for i, (_, k) in enumerate(amostras) if k]
    ftyp = caixa(b"ftyp", b"isom", u32(512), b"isomiso2avc1mp41")

    def moov(inicio):
        stbl = caixa(b"stbl",
                     caixa(b"stsd", u32(0, 1), avc1),
                     caixa(b"stts", u32(0, 1, n, 1)),
                     caixa(b"stss", u32(0, len(chaves), *chaves)),
                     caixa(b"stsc", u32(0, 1, 1, n, 1)),
                     caixa(b"stsz", u32(0, 0, n, *[len(a) for a, _ in amostras])),
                     caixa(b"stco", u32(0, 1, inicio)))
        minf = caixa(b"minf", caixa(b"vmhd", u32(1, 0, 0)),
                     caixa(b"dinf", caixa(b"dref", u32(0, 1), caixa(b"url ", u32(1)))), stbl)
        mdia = caixa(b"mdia", caixa(b"mdhd", u32(0, 0, 0, FPS, n), struct.pack(">HH", 0x55C4, 0)),
                     caixa(b"hdlr", u32(0, 0), b"vide", bytes(12), b"Video\0"), minf)
        tkhd = caixa(b"tkhd", u32(3, 0, 0, 1, 0, n, 0, 0, 0, 0), matriz, u32(w << 16, h << 16))
        mvhd = caixa(b"mvhd", u32(0, 0, 0, FPS, n, 0x10000), struct.pack(">H", 0x100),
                     bytes(10), matriz, bytes(24), u32(2))
        return caixa(b"moov", mvhd, caixa(b"trak", tkhd, mdia))

    inicio = len(ftyp) + len(moov(0)) + 8
    return ftyp + moov(inicio) + caixa(b"mdat", *[a for a, _ in amostras])


def codificar(p, quadros, destino: Path) -> float:
    """quadros: lista de (segundos, jpeg). Mantém o último quadro por 1 s."""
    nav = p.chromium.launch(channel="chrome")
    page = nav.new_page()
    # O WebCodecs exige contexto seguro; localhost atende.
    page.route("http://localhost:9/", lambda r: r.fulfill(body="<html></html>", content_type="text/html"))
    page.goto("http://localhost:9/")
    page.evaluate(JS_INICIO, [LARGURA, ALTURA, FPS])
    limites = [round(t * FPS) for t, _ in quadros[1:]] + [round(quadros[-1][0] * FPS) + FPS]
    feito = 0
    for (_, jpg), fim in zip(quadros, limites):
        if fim > feito:
            page.evaluate(JS_QUADRO, [base64.b64encode(jpg).decode(), fim - feito, FPS])
            feito = fim
    r = page.evaluate(JS_FIM)
    nav.close()
    amostras = [(base64.b64decode(b), k) for b, k in r["q"]]
    assert len(amostras) == feito, (len(amostras), feito)
    destino.write_bytes(montar_mp4(base64.b64decode(r["desc"]), amostras))
    return feito / FPS
