# Configuration latexmk — XeLaTeX, erreurs bloquantes, mode non interactif.
# Utilisée en local (latexmk main.tex ou make) et par la CI.
$pdf_mode        = 5;   # 5 = XeLaTeX
$halt_on_error   = 1;
$interaction     = 'nonstopmode';
$file_line_error = 1;
