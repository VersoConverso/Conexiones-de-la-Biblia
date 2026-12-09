import sys
s = open(sys.argv[1], encoding='utf-8').read()
i = s.rindex('})();\n</script>')
hook = "window.__t = { parsePassages, stLoad, stClean, stHash, stDecode, stOpen, stGet, stGroups, stShareText, stBarSync, VERS, reset: () => { ST = null; } };\n"
open(sys.argv[2], 'w', encoding='utf-8').write(s[:i] + hook + s[i:])
