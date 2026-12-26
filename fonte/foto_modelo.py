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
    a = np.array(remove(im, session=sess))[..., 3:4] / 255.
    sombra = np.clip(o.mean(2, keepdims=True) / fundo.mean(), 0, 1)
    sombra = np.where(sombra > .985, 1, sombra)
    fin = o * a + BP * sombra * (1 - a)
    Image.fromarray(fin.clip(0, 255).astype('uint8')).save(sai, quality=92)
    print('ok', sai, 'fundo', fundo.round())


if __name__ == '__main__':
    s = new_session('isnet-general-use'); v = sys.argv[1:]
    for e, d in zip(v[::2], v[1::2]): main(e, d, s)
