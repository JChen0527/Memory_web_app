# one typeface everywhere: the plate, the words and tapes inside the ball use the same Noto Sans TC as the interface (its Latin letters and digits too)
import re
def apply(s):
    F='"Noto Sans TC","PingFang TC","Microsoft JhengHei",sans-serif'
    for a in ('"LXGW WenKai TC","Kaiti TC","BiauKai",serif','"LXGW WenKai TC","Kaiti TC",serif','"Noto Serif TC","Songti TC",serif','system-ui,sans-serif'): s=s.replace(a,F)
    s=re.sub(r'"(LXGW WenKai TC|Noto Serif TC)"','"Noto Sans TC"',s)
    assert 'LXGW' not in s and 'Serif' not in s
    return s
