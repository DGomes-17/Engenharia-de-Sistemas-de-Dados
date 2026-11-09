# Resumo das baterias de testes executadas pela auditoria

| bloco | ficheiros/testes | resultado | duração (pytest) | observações |
|---|---|---|---|---|
| c1-completo | — | 1 passed in 256.46s (0:04:16) | — |  |
| c2-completo | — | 1 passed in 285.49s (0:04:45) | — |  |
| c3-completo | — | 1 passed in 767.63s (0:12:47) | — |  |
| c4-completo | — | 1 passed in 1031.00s (0:17:11) | — |  |
| c5-completo-concorrente | — | 1 failed in 499.01s (0:08:19) | — | execução concorrente provocada pelo auditor (ver notas em comandos-executados.md); repetida sozinha em c5-completo |
| c5-completo | — | 1 passed in 394.11s (0:06:34) | — |  |
| i8-pytest-idempotente | — | 4 passed, 204 deselected in 448.16s (0:07:28) | — | o shell foi terminado pelo Claude Code, mas o pytest concluiu; repetido por ficheiro em t1, t2, t4 e t6 |
| l1-lento | — | 1 passed in 135.12s (0:02:15) | — |  |
| l2-lento | — | 1 passed in 69.70s (0:01:09) | — |  |
| pytest-fase0-config | — | 1 failed, 14 passed in 1.49s | — | tests/test_fase0_config.py::test_estrutura_de_pastas_da_fase0 - Assert... |
| pytest-fase0 | — | 9 passed in 20.97s | — |  |
| t1-idempotente-f3 | — | 1 passed in 77.35s (0:01:17) | — |  |
| t10-rapida-f7 | — | 32 passed in 222.24s (0:03:42) | — |  |
| t2-idempotente-f4 | — | 1 passed in 44.50s | — |  |
| t3-rapida-f0-f1-f2 | — | 97 passed in 212.09s (0:03:32) | — |  |
| t4-idempotente-f5 | — | 1 passed in 1444.41s (0:24:04) | — |  |
| t5-rapida-f3 | — | 19 passed, 5 deselected in 1032.29s (0:17:12) | — |  |
| t6-idempotente-f6 | — | 1 passed in 905.17s (0:15:05) | — |  |
| t7-rapida-f4 | — | 22 passed, 1 deselected in 187.02s (0:03:07) | — |  |
| t8-rapida-f5 | — | 16 passed, 2 deselected in 160.32s (0:02:40) | — |  |
| t9-rapida-f6 | — | 11 passed, 1 deselected in 74.96s (0:01:14) | — |  |
