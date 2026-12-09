import sys
s = open(sys.argv[1], encoding='utf-8').read()
i = s.rindex('})();\n</script>')
hook = "window.__t = { parsePassages, mzLoad, mzToday, mzStage, mzDue, mzAdd, mzListRender, mzStore, mzScore, VERS, syEntries, SY, mzHash, mz, rdSheetOpen, FS, reset: () => { MZ = null; } };\n"
open(sys.argv[2], 'w', encoding='utf-8').write(s[:i] + hook + s[i:])
