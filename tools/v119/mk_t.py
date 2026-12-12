import sys
s = open(sys.argv[1], encoding='utf-8').read()
i = s.rindex('})();\n</script>')
hook = "window.__t = { parsePassages, stOpen, stGet, stNew, mzLoad, mzAdd, mzOpen, mzStore, mz, mzCalm, hintsGet, hintShow, hint, FS, mkLoad, mkSheetOpen, rdSheetOpen, ed: () => stEditing, reset: () => { MZ = null; } };\n"
open(sys.argv[2], 'w', encoding='utf-8').write(s[:i] + hook + s[i:])
