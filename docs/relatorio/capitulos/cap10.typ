// Gerado uma vez por src/utils/relatorio_conversao.py a partir de docs/relatorio/cap10_conclusao.md (ADR-0022).
// A partir da conversão, a fonte é este ficheiro: edita-se aqui, não no Markdown.
#import "../zaza.typ": *

= Conclusão
<cap-10>
#heading(level: 2, numbering: none)[Objetivo e sistema construído]
Este trabalho teve como objetivo conceber, implementar e avaliar um sistema de dados que integrasse fontes heterogéneas da Nuna Lie e uma fonte externa, para apoiar a deteção precoce de tendências e a previsão da procura, com resultados verificáveis e limitações declaradas. O caso é académico e assenta no conjunto de dados público Visuelle 2.0. A empresa não foi contactada e o sistema não foi validado por ela.

O sistema construído tem quatro partes:

- uma base de origem que simula o sistema operacional, povoada a partir dos ficheiros originais sem os alterar;
- um #emph[data warehouse] dimensional em camadas, alimentado por um processo de integração com carga incremental simulada, regras de qualidade e quarentena;
- uma camada analítica com indicadores de tendência, deteção de situações extraordinárias, deteção precoce por produto e previsão por atributo;
- sete dashboards no Metabase, um por requisito de suporte à decisão, com acesso só de leitura por perfil e avisos de validade junto dos resultados.

O Google Trends foi integrado como fonte de natureza distinta pela origem, pelo canal, pelo grão e pela semântica.

#heading(level: 2, numbering: none)[Resultados da engenharia de dados]
O resultado mais sólido do trabalho é a fiabilidade da cadeia de dados:

- os dados foram reconciliados dos ficheiros até ao #emph[data warehouse], e as únicas diferenças são as explicadas pela quarentena;
- os indicadores e as métricas foram recalculados de forma independente, com os mesmos resultados;
- as regras contra a fuga de informação foram testadas com dados reais;
- as cargas são idempotentes nos dados de negócio, atómicas por fonte e retomáveis após uma falha.

A cadeia de dados e análise foi reproduzida de raiz, a partir de bases vazias e com a versão final do código, e deu resultados de negócio iguais aos do #emph[data warehouse] de referência do ambiente de desenvolvimento. O Metabase não foi recriado num ambiente isolado. Por isso, a reprodução do sistema completo, incluindo a interface, fica por demonstrar.

#heading(level: 2, numbering: none)[Resultados da análise]
#strong[Resultado positivo principal:] as compras dos clientes fidelizados nos primeiros 14 dias de vida de um produto melhoram de forma consistente a deteção dos produtos com procura forte. Também o momentum recente dessas compras melhorou a previsão por atributo a uma semana.

#strong[Resultados negativos:]

- o Google Trends não demonstrou utilidade preditiva, nem na deteção nem na previsão, e ficou no sistema só como informação descritiva;
- o ETS foi pior do que a referência sazonal a 4 e 8 semanas em todos os tipos de atributo. A esses horizontes, o momentum só manteve ganhos na categoria, em 2019; na cor e no tecido, o ganho desapareceu;
- os alertas operacionais, embora muito acima do acaso, sinalizaram mais produtos do que o previsto e acertaram em pouco mais de um terço dos casos.

O indicador de anomalia reagiu a uma rutura real, a queda de procura de março de 2020.

#heading(level: 2, numbering: none)[Validade da avaliação]
Estes resultados têm um limite que condiciona a sua leitura. Os sinais, a janela de observação e os modelos foram escolhidos na análise exploratória com as mesmas origens de 2019 usadas na avaliação. Os ganhos medidos em 2019 não são, por isso, uma validação independente. No único período posterior disponível, curto e atípico, o momentum foi pior do que a referência sazonal.

O trabalho mostra que os dados recentes de compras contêm informação útil sobre a procura de curto prazo. Não demonstra que essa vantagem se mantém em dados novos.

Os dados também limitam o alcance das conclusões:

- os talões cobrem só clientes fidelizados;
- o relatório de vendas é um subconjunto selecionado;
- não há preços absolutos nem custos.

Os ganhos medidos são de exatidão estatística. Não foram demonstrados benefícios operacionais nem financeiros.

#heading(level: 2, numbering: none)[Contributos]
Os contributos concretos do trabalho são:

+ #strong[Um sistema de dados funcional e reprodutível] na cadeia de dados e análise, com testes de aceitação por fase, documentação das decisões e evidência verificável.
+ #strong[Uma separação explícita entre fontes e níveis de análise:] talões e relatório de vendas nunca são somados, e as previsões por produto e por atributo nunca são misturadas.
+ #strong[Uma avaliação que declara a sua própria validade.] Usa comparação emparelhada com intervalos de confiança e reporta os resultados negativos com o mesmo destaque que os positivos. Distingue três coisas:
  - os resultados exploratórios, que orientaram o desenho;
  - as verificações técnicas, como a reconciliação, o recálculo independente e os testes anti-fuga, que confirmam que o sistema calcula o que diz calcular;
  - a validação preditiva independente, que não foi possível fazer com os dados disponíveis.
+ #strong[Um resultado negativo documentado] sobre o valor do Google Trends neste contexto, que evita assumir como sinal o que não o demonstrou ser.

#heading(level: 2, numbering: none)[Perspetivas futuras]
O passo mais importante é validar os modelos em dados não usados na sua conceção. Só essa validação permitirá dizer se a vantagem observada em 2019 é real. Seguem-se a recriação do Metabase num ambiente isolado, para completar a reprodução do sistema, e as funções de operação que um sistema em produção exigiria: agendamento, monitorização dos modelos e cópias de segurança.

Uma eventual adoção pela empresa dependeria ainda de condições que este trabalho identifica, mas não pode cumprir:

- avaliação jurídica e medidas de proteção de dados;
- ligação aos sistemas reais;
- validação com os utilizadores;
- medição do efeito do sistema nas decisões de reposição.

O desenvolvimento recorreu de forma substancial a ferramentas de IA generativa, como declarado no #ref(<cap-3>). Uma parte substancial da implementação e das verificações foi executada com assistência de IA. O grupo acompanhou o trabalho, aprovou cada etapa e assume a responsabilidade pelo conteúdo do sistema e do relatório.
