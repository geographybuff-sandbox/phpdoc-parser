#!/usr/bin/env python3
"""Turn the Lexer.php of the base into the shorter variant: one more elseif in the loop."""
import sys
p = sys.argv[1]; s = open(p).read()
old = """			if ($type !== self::TOKEN_PHPDOC_EOL) {
				continue;
			}

			$line++;
"""
new = """			if ($type === self::TOKEN_PHPDOC_EOL) {
				$line++;
			} elseif ($type === self::TOKEN_DOCTRINE_ANNOTATION_STRING) {
				$line += substr_count($value, "\\n");
			}
"""
assert s.count(old) == 1
s = s.replace(old, new).replace("use function preg_match_all;\n", "use function preg_match_all;\nuse function substr_count;\n")
open(p, 'w').write(s)
