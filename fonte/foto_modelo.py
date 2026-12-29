"""Foto com modelo (posições 2 e 3 das roupas) no Branco Performance (#F8F7F2).
Mantém o enquadramento e a sombra da foto original; troca só o fundo liso.
Uso: py foto_modelo.py entrada.jpg saida.jpg [entrada2 saida2 ...]"""
import sys, numpy as np
from PIL import Image
from rembg import remove, new_session
BP = np.array([248, 247, 242], float); T = 1000


def main(ent, sai, sess):
    im = Image.open(ent).convert('RGB')
    if im.width != im.height:
        print('ATENÇÃO', ent, 'não é quadrada'); return
    im = im.resize((T, T), Image.LANCZOS)
    o = np.array(im).astype(float)
    # cor do fundo: faixas do topo, dos dois lados (canto pode ter roupa ou braço)
    c = np.concatenate([o[:60, :60].reshape(-1, 3), o[:60, -60:].reshape(-1, 3)])
    fundo = np.median(c, 0)
    if fundo.min() < 215:  # foto de detalhe: o topo e tecido ou pele; mede o fundo nos tons claros e neutros
        p = o.reshape(-1, 3); p = p[(p.min(1) > 222) & (p.max(1) - p.min(1) < 8)]
        if len(p) < 5000: print('ATENCAO', ent, 'fundo claro nao encontrado'); return
        fundo = np.median(p, 0)
    a = np.array(remove(im, session=sess))[..., 3:4] / 255.
    sombra = np.clip(o / fundo, 0, 1)  # por canal: se o recorte falhar na pele, a cor continua certa
    t = np.clip((sombra.min(2, keepdims=True) - .88) / .06, 0, 1)  # fundo degradê vira liso sem degrau; sombra forte fica
    sombra = sombra * (1 - t) + t
    fin = o * a + BP * sombra * (1 - a)
    Image.fromarray(fin.clip(0, 255).astype('uint8')).save(sai, quality=92)
    print('ok', sai, 'fundo', fundo.round())


if __name__ == '__main__':
    s = new_session('isnet-general-use'); v = sys.argv[1:]
    for e, d in zip(v[::2], v[1::2]): main(e, d, s)
