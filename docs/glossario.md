# Glossário

Este glossário separa os nomes que aparecem no projeto e define os termos do sistema que os documentos, os dashboards e a apresentação usam. Cada termo indica a decisão ou o componente onde está explicado.

## 1. A empresa, a marca e os dados (D-04, ADR-0017)

| Termo | O que é | Onde aparece |
|---|---|---|
| **ZAZA** | A empresa idealizada que o enunciado pede: uma cadeia de moda *fast fashion*, com lojas físicas e loja online, que precisa de detetar cedo o que vai vender. Não existe. | narrativa e relatório; README; Metabase (site, coleção, administrador `admin@zaza.local` e contas `<perfil>@zaza.local`) |
| **Nuna Lie** | Cadeia italiana de moda *fast fashion*, real, cujas vendas foram publicadas no Visuelle 2.0. É a origem dos dados, não o caso do trabalho. | só onde se fala da origem dos dados, e nos documentos históricos anteriores à D-04 |
| **Visuelle 2.0** | O dataset de Skenderi et al. (2022), obtido pelo formulário oficial do HumaticsLab, para investigação. Tem talões, relatório de vendas, descontos, reposições, Google Trends, meteorologia e imagens. Os lançamentos vão de nov. 2016 a dez. 2019 (os talões chegam a jun. 2021); o DW carrega só os dados anteriores à data de referência 2020-02-24. | nomes técnicos: as bases `visuelle_origem`, `visuelle_dw` e `visuelle_dw_demo`, o projeto Compose e os contentores `visuelle-<serviço>-1`, e a ligação «Visuelle DW (só leitura)» no Metabase |
| **Amazon Reviews 2023 (Amazon_Fashion)** | Reviews e metadados de produtos de moda da Amazon dos EUA (Hou et al., 2024). É a fonte semiestruturada, guardada em MongoDB, e liga-se à ZAZA só por atributo (categoria, cor e tecido). | Fase 9; ADR-0019 |

**Frase para a defesa:** «A ZAZA é a empresa que idealizámos. Os dados são reais, da Nuna Lie, publicados no Visuelle 2.0. Os nomes técnicos guardam "visuelle" porque descrevem a origem dos dados.»

## 2. Termos do sistema

| Termo | Significado | Onde está explicado |
|---|---|---|
| Camadas `raw`, `stg`, `dw`, `ml` e `ctl` | `raw`: cópia fiel de cada extração. `stg`: dados limpos e validados, transitórios. `dw`: modelo dimensional em estrela. `ml`: painel, variáveis e resultados dos modelos. `ctl`: execuções, *watermarks* e quarentena. | ADR-0002 |
| Data de referência | O «hoje» simulado: cada carga só vê o que aconteceu até essa data. | ADR-0005 |
| *Watermark* | O ponto até onde cada fonte já foi carregada. A carga seguinte extrai daí até à data de referência. | ADR-0005 |
| Micro-lote | Um avanço de uma semana da data de referência, numa base de demonstração, para mostrar a velocidade. | ADR-0005; Fase 10 |
| Quarentena | Registos que falham uma regra de qualidade (Q01 a Q13), guardados à parte com o motivo, sem parar a carga. | ADR-0013 |
| Talões | Linhas de compra dos clientes fidelizados: a medida da procura usada nos modelos. | ADR-0007 |
| Par ativo | Um par produto × loja durante 12 semanas, a contar da semana que começa 7 dias depois da semana da 1.ª reposição desse par. Cada par tem a sua 1.ª reposição, que pode ser posterior à do produto. | ADR-0008; `src/analise/painel.py` |
| Intensidade | Unidades compradas pelos clientes fidelizados nos pares ativos, a dividir pelo número de pares ativos: a procura normalizada pelo sortido. | Fase 5 (`src/analise/indicadores.py`) |
| Deteção precoce (D+14) | Aos 14 dias de vida de um produto, prever as unidades compradas pelos clientes fidelizados nos dias 14 a 83 (70 dias) e alertar os mais promissores: os que ficam acima do percentil 90 das previsões fora da dobra do treino (H-02). | ADR-0010 |
| Origem móvel | Avaliação em que, para cada data de origem, o modelo só usa o passado. No atributo (previsão, Fase 6), as origens são semanais e prevê-se 1, 4 e 8 semanas à frente. No produto (deteção D+14), as origens são cortes trimestrais, e o treino só tem produtos cujo alvo já terminou. | ADR-0011 (atributo); ADR-0010 (produto) |
| Perfis | Os 7 perfis de utilizador, cada um com uma conta de demonstração `<perfil>@zaza.local` que só vê os seus dashboards. | ADR-0020 |
| RSD, RO, RC e RM | Os requisitos do sistema: de suporte à decisão, operacionais, de controlo e de manutenção. | cap. 4 do relatório |
| D-01 a D-14 | As decisões que saíram da auditoria de 2026-11-08. | `docs/ideias.md` |
| ADR | Registo de uma decisão de arquitetura, com as opções, o trade-off e as perguntas prováveis do júri. | `docs/decisoes/` |

## Referências

Hou, Y., Li, J., He, Z., Yan, A., Chen, X., & McAuley, J. (2024). *Bridging language and items for retrieval and recommendation* (arXiv:2403.03952). arXiv. https://doi.org/10.48550/arXiv.2403.03952

Skenderi, G., Joppi, C., Denitto, M., Scarpa, B., & Cristani, M. (2022). The multi-modal universe of fast-fashion: The Visuelle 2.0 benchmark. Em *Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition Workshops (CVPRW)* (pp. 2241–2246). https://openaccess.thecvf.com/content/CVPR2022W/CVFAD/papers/Skenderi_The_Multi-Modal_Universe_of_Fast-Fashion_The_Visuelle_2.0_Benchmark_CVPRW_2022_paper.pdf
