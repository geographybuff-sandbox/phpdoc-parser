<?php // php lines.php BASE_DIR BRANCH_DIR: compares the two lexers. Right line of a token = 1 + number of "\n" before it.
use PHPStan\PhpDocParser\ParserConfig;
[, $baseDir, $branchDir] = $argv;
require "$baseDir/vendor/autoload.php";
foreach (['base' => $baseDir, 'branch' => $branchDir] as $k => $d) {
	$c = file_get_contents("$d/src/Lexer/Lexer.php");
	eval(str_replace(['<?php declare(strict_types = 1);', 'namespace PHPStan\PhpDocParser\Lexer;'], ['', "namespace L$k;"], $c));
}
$b = new Lbase\Lexer(new ParserConfig([]));
$v = new Lbranch\Lexer(new ParserConfig([]));
$n = $wrongBranch = $wrongBase = $multi = 0;
$check = function (string $s) use ($b, $v, &$n, &$wrongBranch, &$wrongBase, &$multi): void {
	$n++;
	$x = $b->tokenize($s);
	$y = $v->tokenize($s);
	if (count($x) !== count($y)) { $wrongBranch++; return; }
	$line = 1; $badBase = $badBranch = $hasMulti = false;
	foreach ($x as $i => $t) {
		if ($t[0] !== $y[$i][0] || $t[1] !== $y[$i][1] || $y[$i][2] !== $line) $badBranch = true;
		if ($t[2] !== $line) $badBase = true;
		if ($t[1] === Lbase\Lexer::TOKEN_DOCTRINE_ANNOTATION_STRING && strpos($t[0], "\n") !== false) $hasMulti = true;
		$line += substr_count($t[0], "\n");
	}
	$wrongBranch += (int) $badBranch; $wrongBase += (int) $badBase; $multi += (int) $hasMulti;
};
$fail = false;
$report = function (string $what) use (&$n, &$wrongBranch, &$wrongBase, &$multi, &$fail): array {
	echo "RESULT $what: $n inputs, wrong on the base: $wrongBase, wrong or different tokens on the branch: $wrongBranch, with a quote over several lines: $multi\n";
	if ($wrongBranch !== 0) $fail = true;
	$r = [$n, $wrongBase]; $n = $wrongBranch = $wrongBase = $multi = 0; return $r;
};
mt_srand(3);
$p = ['"', "\n", "\r\n", "\n * ", "\r", ' ', '/** ', '*/', '@param', 'a', '""', "'", '$x', '//c'];
for ($i = 0; $i < 200000; $i++) { $s = ''; for ($k = mt_rand(0, 16); $k--;) $s .= $p[array_rand($p)]; $check($s); }
[$count, $wrong] = $report('random inputs (seed 3)');
if ($count !== 200000 || $wrong < 1000) $fail = true; // the inputs must be able to show the bug
foreach (new RecursiveIteratorIterator(new RecursiveDirectoryIterator($baseDir, FilesystemIterator::SKIP_DOTS)) as $f) {
	if (substr((string) $f, -4) !== '.php') continue;
	foreach (@token_get_all(file_get_contents((string) $f)) as $t) if (is_array($t) && $t[0] === T_DOC_COMMENT) $check($t[1]);
}
[$count] = $report('doc comments of the project and its installed dependencies');
if ($count < 1000) $fail = true;
echo 'CHECK lines ', $fail ? "NOT AS EXPECTED\n" : "as expected\n";
exit($fail ? 1 : 0);
