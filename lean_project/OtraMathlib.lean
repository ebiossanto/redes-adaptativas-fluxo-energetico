/-
Raiz da biblioteca `OtraMathlib` (dependência Mathlib declarada no lakefile).

Reúne os módulos que exigem Mathlib — hoje `Otra.Lyapunov` (componente de
Lyapunov do Teorema 1) e `Otra.Theorem1` (itens 1 e 3 do Teorema 1) — além
de re-exportar a biblioteca principal de núcleo puro (`Otra`). O `lake
build` padrão compila as duas bibliotecas.
-/
import Otra
import Otra.Lyapunov
import Otra.Theorem1
