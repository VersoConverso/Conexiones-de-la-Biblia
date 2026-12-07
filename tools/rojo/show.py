import sys, json
sys.path.insert(0, './rojo')
import vref
RV, BES = vref.texts()
D = json.load(open('/tmp/rojo_res.json'))
R, Y = D['res'], D['why']
def mark(t, sp):
    out, last = '', 0
    for a, b in sp: out += t[last:a] + '⟦' + t[a:b] + '⟧'; last = b
    return out + t[last:]
def show(g):
    print(vref.ref(g), Y['rv'].get(str(g), ''), Y['bes'].get(str(g), ''))
    print('  RV :', mark(RV[g], R['rv'].get(str(g), []))); print('  BES:', mark(BES[g], R['bes'].get(str(g), [])))
if __name__ == '__main__':
    for r in sys.argv[1:]: show(vref.parse_usfm_ref(r))
