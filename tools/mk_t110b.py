import sys
s = open(sys.argv[1], encoding='utf-8').read()
i = s.rindex('})();\n</script>')
hook = "window.__t = { parsePassages, stOpen, stGet, mzLoad, mzAdd, mzOpen, mzStore, mz, mzCalm, mzWake, FS, ed: () => stEditing, MZ_CALM_MS, MZ_CALM_MS2, reset: () => { MZ = null; } };\n"
open(sys.argv[2], 'w', encoding='utf-8').write(s[:i] + hook + s[i:])
