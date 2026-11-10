# Amostras de recursos (docker stats, a cada ~10 s, durante a importação, as cargas e o início da análise)

Amostras: 134 linhas de contentor; período 21:08:50–21:25:43 (hora local, 2026-11-07/08).

| contentor | amostras | CPU máx (%) | CPU média (%) | memória máx (MiB) | memória mediana (MiB) |
|---|---|---|---|---|---|
| zaza_auditoria_dw | 67 | 376 | 52.1 | 1495 | 187 |
| zaza_auditoria_origem | 67 | 206 | 21.3 | 722 | 573 |

Processos `python` no anfitrião (soma máxima do working set por amostra): pico 1439 MB às 21:17:56; mediana 417 MB.

As medições do Metabase foram feitas à parte (`m3-stats-apos-healthy.txt`, `m6-stats-apos-provisionar.txt`: 1,19–1,25 GiB). Nota: o anfitrião tem 32 GB; a VM do Docker Desktop 16 GB. O limite de memória não foi atingido pelo pipeline; a pressão de memória observada veio de outras aplicações do computador (ver secção 3 do relatório).
