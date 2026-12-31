import numpy as np,wave,difflib,re,unicodedata,sys,pyworld as pw
from piper import PiperVoice,SynthesisConfig
import sherpa_onnx as s
v=PiperVoice.load('vits-piper-es_AR-daniela-high/es_AR-daniela-high.onnx');d='sherpa-onnx-whisper-small/small-'
r=s.OfflineRecognizer.from_whisper(encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',tokens=d+'tokens.txt',language='es',num_threads=1)
nz=lambda x:re.sub('[^a-z0-9 ]','',unicodedata.normalize('NFD',x.lower().replace('pe de efe','pdf').replace('guátsap','whatsapp').replace('once','11').replace('siete','7').replace('cinco','5').replace('diez','10')).encode('ascii','ignore').decode())
L=['¿Otra vez armando los encuentros desde cero?','¡Ya están hechos! ¡Once cuadernillos de catequesis en pe de efe, para toda la escuela!','¡Siete para primaria!','¡Y cinco para secundaria!','Cada uno trae encuentros completos, actividades listas para imprimir, ¡y una guía para el catequista!','¡Y sus contenidos corresponden a los lineamientos curriculares, para la catequesis!','¿Buscás uno sobre tu santo patrono? ¡También hay cuadernillos a medida!','Los escribe Facundo Andrés, catequista con diez años de experiencia.','¡Escribinos por Guátsap, y pedí tu muestra gratis!']
def asr(y):
    st=r.create_stream();st.accept_waveform(22050,np.concatenate([np.zeros(6000),y,np.zeros(6000)]).astype('f'));r.decode_stream(st);return st.result.text
def feliz(y):
    # sube el tono y agranda la entonacion
    y=y.astype('d');f,t=pw.harvest(y,22050,f0_floor=90,f0_ceil=500);sp=pw.cheaptrick(y,f,t,22050);ap=pw.d4c(y,f,t,22050)
    o=f>0;m=np.exp(np.mean(np.log(f[o])));g=f.copy();g[o]=np.clip(m*2**(2.7/12)*(f[o]/m)**1.3,110,480)
    a=np.log2(f[o]/m)*12;b=np.log2(g[o]/m)*12
    return pw.synthesize(g,sp,ap,22050),m,a.std(),b.std()
for i in map(int,sys.argv[1:]):
    x=L[i];C=[]
    for k in range(5 if i==5 else 3):
        P=[]
        for ch in v.synthesize(x,SynthesisConfig(noise_scale=.55+.09*k,noise_w_scale=.7,length_scale=1.16 if i==5 else 1.04)):
            y=ch.audio_float_array;q=np.where(abs(y)>.01)[0];P+=[y[max(0,q[0]-1800):q[-1]+2200],np.zeros(2600)]
        y,m,a,b=feliz(np.concatenate(P[:-1]));h=asr(y);z=difflib.SequenceMatcher(None,nz(x),nz(h)).ratio();C.append((round(z,3),b,y,h,m,a))
    top=max(c[0] for c in C);z,b,y,h,m,a=max((c for c in C if c[0]>=top-.02),key=lambda c:c[1])
    w=wave.open(f'l{i:02}.wav','wb');w.setparams((1,2,22050,0,'NONE',''));w.writeframes((y/abs(y).max()*29000).astype('<i2').tobytes());w.close()
    print(i,z,f'{len(y)/22050:.2f}s tono {m:.0f}Hz var {a:.1f}->{b:.1f}',h,flush=True)
