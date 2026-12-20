"""Gera ficheiros BPMN 2.0 (semântica + DI) para as Figuras 4.2 e 6.2–6.5 do relatório."""
from __future__ import annotations
import sys
from xml.sax.saxutils import escape

DIM = {"start": (36, 36), "tstart": (36, 36), "end": (36, 36), "errend": (36, 36), "task": (120, 70),
       "call": (130, 76), "gw": (50, 50), "pgw": (50, 50), "store": (50, 50), "dobj": (36, 50), "berr": (36, 36)}


class D:
    def __init__(self, pid, pool_name, part="Pool"):
        self.pid, self.pool_name, self.part = pid, pool_name, part
        self.el = {}          # id -> dict(tipo, nome, x, y, w, h, pai, extra)
        self.ordem = []
        self.flows = []       # (id, src, tgt, nome, pts, pai)
        self.flab = {}        # id do fluxo -> bounds do rótulo
        self.assoc = []       # (id, src, tgt, pts, tipo: 'in'|'out'|'ann', pai)
        self.lanes = []       # (id, nome, y, h)
        self.pool = None      # (x, y, w, h)

    def add(self, i, tipo, nome="", x=0, y=0, w=None, h=None, pai=None, **extra):
        dw, dh = DIM.get(tipo, (0, 0))
        self.el[i] = dict(tipo=tipo, nome=nome, x=x, y=y, w=w or dw, h=h or dh, pai=pai, extra=extra)
        self.ordem.append(i)
        return i

    # pontos de ancoragem
    def r(self, i):
        e = self.el[i]
        return (e["x"] + e["w"], e["y"] + e["h"] / 2)

    def l(self, i):  # noqa: E743 (âncora esquerda; r/l/t/b = direita, esquerda, topo, base)
        e = self.el[i]
        return (e["x"], e["y"] + e["h"] / 2)

    def t(self, i):
        e = self.el[i]
        return (e["x"] + e["w"] / 2, e["y"])

    def b(self, i):
        e = self.el[i]
        return (e["x"] + e["w"] / 2, e["y"] + e["h"])

    def flow(self, i, s, t, nome="", pts=None, lab=None):
        if lab:
            self.flab[i] = lab
        if pts is None:
            (x1, y1), (x2, y2) = self.r(s), self.l(t)
            pts = [(x1, y1), (x2, y2)] if abs(y1 - y2) < 1 else [(x1, y1), ((x1 + x2) / 2, y1), ((x1 + x2) / 2, y2), (x2, y2)]
        self.flows.append((i, s, t, nome, pts, self.el[s]["pai"]))

    def link(self, i, s, t, pts, tipo):
        pai = self.el[s]["pai"] if tipo != "in" else self.el[t]["pai"]
        self.assoc.append((i, s, t, pts, tipo, pai))

    # ------------------------------------------------------------------ XML
    def _no(self, i, filhos_xml=""):
        e = self.el[i]
        nome = f' name="{escape(e["nome"], {chr(34): "&quot;"})}"' if e["nome"] else ""
        inc = "".join(f"<bpmn:incoming>{f[0]}</bpmn:incoming>" for f in self.flows if f[2] == i)
        out = "".join(f"<bpmn:outgoing>{f[0]}</bpmn:outgoing>" for f in self.flows if f[1] == i)
        dados = ""
        for a in self.assoc:
            if a[4] == "in" and a[2] == i:
                dados += (f'<bpmn:property id="P_{a[0]}" name="__targetRef_placeholder" />'
                          f'<bpmn:dataInputAssociation id="{a[0]}"><bpmn:sourceRef>{a[1]}</bpmn:sourceRef>'
                          f'<bpmn:targetRef>P_{a[0]}</bpmn:targetRef></bpmn:dataInputAssociation>')
        for a in self.assoc:
            if a[4] == "out" and a[1] == i:
                dados += (f'<bpmn:dataOutputAssociation id="{a[0]}"><bpmn:targetRef>{a[2]}</bpmn:targetRef>'
                          f'</bpmn:dataOutputAssociation>')
        tipo = e["tipo"]
        mi = '<bpmn:multiInstanceLoopCharacteristics isSequential="true" />' if e["extra"].get("mi") else ""
        if tipo == "start":
            return f'<bpmn:startEvent id="{i}"{nome}>{out}</bpmn:startEvent>'
        if tipo == "tstart":
            return f'<bpmn:startEvent id="{i}"{nome}>{out}<bpmn:timerEventDefinition id="TD_{i}" /></bpmn:startEvent>'
        if tipo == "pgw":
            return f'<bpmn:parallelGateway id="{i}"{nome}>{inc}{out}</bpmn:parallelGateway>'
        if tipo == "end":
            return f'<bpmn:endEvent id="{i}"{nome}>{inc}</bpmn:endEvent>'
        if tipo == "errend":
            return f'<bpmn:endEvent id="{i}"{nome}>{inc}<bpmn:errorEventDefinition id="ED_{i}" /></bpmn:endEvent>'
        if tipo == "berr":
            return (f'<bpmn:boundaryEvent id="{i}"{nome} attachedToRef="{e["extra"]["anexo"]}">{out}'
                    f'<bpmn:errorEventDefinition id="ED_{i}" /></bpmn:boundaryEvent>')
        if tipo == "gw":
            return f'<bpmn:exclusiveGateway id="{i}"{nome}>{inc}{out}</bpmn:exclusiveGateway>'
        if tipo == "task":
            tag = e["extra"].get("tag", "task")
            return f'<bpmn:{tag} id="{i}"{nome}>{inc}{out}{dados}</bpmn:{tag}>'
        if tipo == "call":
            return f'<bpmn:callActivity id="{i}"{nome} calledElement="{e["extra"]["chama"]}">{inc}{out}</bpmn:callActivity>'
        if tipo == "store":
            ref = f' dataStoreRef="{e["extra"]["ref"]}"' if e["extra"].get("ref") else ""
            return f'<bpmn:dataStoreReference id="{i}"{nome}{ref} />'
        if tipo == "dobj":
            return f'<bpmn:dataObjectReference id="{i}"{nome} dataObjectRef="DO_{i}" /><bpmn:dataObject id="DO_{i}" />'
        if tipo == "ann":
            return f'<bpmn:textAnnotation id="{i}"><bpmn:text>{escape(e["nome"])}</bpmn:text></bpmn:textAnnotation>'
        if tipo in ("sub", "trans"):
            tag = "transaction" if tipo == "trans" else "subProcess"
            return f'<bpmn:{tag} id="{i}"{nome}>{inc}{out}{dados}{mi}{filhos_xml}</bpmn:{tag}>'
        raise ValueError(tipo)

    def _conteudo(self, pai):
        xml = ""
        for i in self.ordem:
            if self.el[i]["pai"] == pai:
                xml += self._no(i, self._conteudo(i) if self.el[i]["tipo"] in ("sub", "trans") else "")
        for f in self.flows:
            if f[5] == pai:
                nome = f' name="{escape(f[3])}"' if f[3] else ""
                xml += f'<bpmn:sequenceFlow id="{f[0]}"{nome} sourceRef="{f[1]}" targetRef="{f[2]}" />'
        for a in self.assoc:
            if a[4] == "ann" and a[5] == pai:
                xml += f'<bpmn:association id="{a[0]}" sourceRef="{a[1]}" targetRef="{a[2]}" />'
        return xml

    def processo(self):
        lanes = ""
        if self.lanes:
            lanes = f'<bpmn:laneSet id="{"LS" if self.part == "Pool" else "LS_" + self.pid}">'
            for lid, nome, y, h in self.lanes:
                refs = "".join(f"<bpmn:flowNodeRef>{i}</bpmn:flowNodeRef>" for i in self.ordem
                               if self.el[i]["pai"] is None and self.el[i]["tipo"] not in ("ann", "store", "dobj")
                               and y <= self.el[i]["y"] + self.el[i]["h"] / 2 < y + h)
                lanes += f'<bpmn:lane id="{lid}" name="{escape(nome)}">{refs}</bpmn:lane>'
            lanes += "</bpmn:laneSet>"
        return f'<bpmn:process id="{self.pid}" isExecutable="false">{lanes}{self._conteudo(None)}</bpmn:process>'

    def participante(self):
        return f'<bpmn:participant id="{self.part}" name="{escape(self.pool_name)}" processRef="{self.pid}" />'

    def di(self):
        di = []
        px, py, pw, ph = self.pool
        di.append(f'<bpmndi:BPMNShape id="{self.pid}_pool_di" bpmnElement="{self.part}" isHorizontal="true">'
                  f'<dc:Bounds x="{px}" y="{py}" width="{pw}" height="{ph}" /></bpmndi:BPMNShape>')
        for lid, nome, y, h in self.lanes:
            di.append(f'<bpmndi:BPMNShape id="{lid}_di" bpmnElement="{lid}" isHorizontal="true">'
                      f'<dc:Bounds x="{px + 30}" y="{y}" width="{pw - 30}" height="{h}" /></bpmndi:BPMNShape>')
        for i in self.ordem:
            e = self.el[i]
            exp = ' isExpanded="true"' if e["tipo"] in ("sub", "trans") else ""
            lab = e["extra"].get("lab") or ((e["x"] + 40, e["y"] + 24, 30, 14) if e["tipo"] == "berr" and e["nome"] else None)
            labx = (f'<bpmndi:BPMNLabel><dc:Bounds x="{lab[0]}" y="{lab[1]}" width="{lab[2]}" height="{lab[3]}" />'
                    f'</bpmndi:BPMNLabel>') if lab else ""
            di.append(f'<bpmndi:BPMNShape id="{i}_di" bpmnElement="{i}"{exp}>'
                      f'<dc:Bounds x="{e["x"]}" y="{e["y"]}" width="{e["w"]}" height="{e["h"]}" />{labx}</bpmndi:BPMNShape>')
        for f in self.flows:
            di.append(f'<bpmndi:BPMNEdge id="{f[0]}_di" bpmnElement="{f[0]}">'
                      + "".join(f'<di:waypoint x="{x:.0f}" y="{y:.0f}" />' for x, y in f[4])
                      + (f'<bpmndi:BPMNLabel><dc:Bounds x="{self.flab[f[0]][0]}" y="{self.flab[f[0]][1]}" width="{self.flab[f[0]][2]}" height="{self.flab[f[0]][3]}" /></bpmndi:BPMNLabel>' if f[0] in self.flab else "")
                      + "</bpmndi:BPMNEdge>")
        for a in self.assoc:
            el = a[0]
            di.append(f'<bpmndi:BPMNEdge id="{el}_di" bpmnElement="{el}">'
                      + "".join(f'<di:waypoint x="{x:.0f}" y="{y:.0f}" />' for x, y in a[3]) + "</bpmndi:BPMNEdge>")
        return di

    def xml(self):
        return documento(self.pid, [self])


def documento(nome, ds, globais=""):
    """Colaboração com um participante (pool) por processo; `globais`: elementos de raiz (por exemplo, um dataStore
    partilhado pelos processos)."""
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<bpmn:definitions xmlns:bpmn="http://www.omg.org/spec/BPMN/20100524/MODEL" xmlns:bpmndi="http://www.omg.org/spec/BPMN/20100524/DI" xmlns:dc="http://www.omg.org/spec/DD/20100524/DC" xmlns:di="http://www.omg.org/spec/DD/20100524/DI" id="Defs_{nome}" targetNamespace="https://github.com/visuelle-tendencias/esd" exporter="gerar.py (BPMN 2.0)" exporterVersion="1.0">
<bpmn:collaboration id="Collab_{nome}">{"".join(d.participante() for d in ds)}</bpmn:collaboration>
{globais}{chr(10).join(d.processo() for d in ds)}
<bpmndi:BPMNDiagram id="Diag_{nome}"><bpmndi:BPMNPlane id="Plane_{nome}" bpmnElement="Collab_{nome}">
{chr(10).join(x for d in ds for x in d.di())}
</bpmndi:BPMNPlane></bpmndi:BPMNDiagram>
</bpmn:definitions>
'''


# ====================================================================== Figura 6.2: fontes internas
def fig6_2():
    d = D("carga_fontes_internas", "ETL — etapa factos_internos (src/main_etl.py)")
    L1, L2 = (0, 230), (230, 640)
    d.lanes = [("Lane_orq", "Orquestrador", *L1), ("Lane_carga", "Carga por fonte", *L2)]
    d.add("S", "start", "Pedido de carga (modo, data de referência)", 90, 62)
    d.add("GW", "gw", "Modo válido (inicial, retoma ou incremental)?", 180, 55, lab=(140, 4, 130, 44))
    d.add("E_rec", "end", "Carga recusada (código 2)", 187, 160)
    d.add("CA", "call", "Carregar dimensões (Fig. 6.4)", 300, 42, chama="carga_dimensoes")
    d.add("E_ok", "end", "Etapa concluída", 2010, 62, lab=(1925, 66, 80, 28))
    d.add("A_rec", "ann", "Recusa antes de qualquer escrita: nada é gravado, nem em ctl.execucao. Na retoma, as fontes já concluídas à mesma data são ignoradas", 245, 132, 255, 84)
    d.flow("F1", "S", "GW")
    d.flow("F2", "GW", "CA", "sim")
    d.flow("F3", "GW", "E_rec", "não", [d.b("GW"), d.t("E_rec")], lab=(212, 118, 24, 14))
    d.link("AS1", "E_rec", "A_rec", [d.r("E_rec"), (245, 178)], "ann")

    # subprocesso multi-instância (uma instância por fonte, em sequência)
    d.add("SP", "sub", "Carregar fonte interna (multi-instância sequencial: talões → reposições → relatório; na retoma da carga inicial, só as fontes por concluir)",
          340, 270, 1640, 470, mi=True)
    d.flow("F4", "CA", "SP", "", [d.r("CA"), (520, 80), (520, 270)])
    d.add("SP_s", "start", "Início", 370, 312, pai="SP")
    d.add("T_reg", "task", "Registar execução 'em_curso' (transação própria)", 430, 295, pai="SP")
    d.add("DS_ctl", "store", "ctl: execução, erro, watermark, quarentena", 600, 305, pai="SP")
    d.flow("F5", "SP_s", "T_reg")
    d.link("AO1", "T_reg", "DS_ctl", [d.r("T_reg"), (600, 330)], "out")

    d.add("TR", "trans", "Transação no DW", 400, 410, 1330, 200, pai="SP")
    d.flow("F6", "T_reg", "TR", "", [d.b("T_reg"), (490, 410)])
    passos = [("T1", "Bloquear a fonte e ler o watermark (FOR UPDATE)"),
              ("T2", "Extrair a janela ]watermark, ref[ (só leitura)"),
              ("T3", "Gravar o incremento em raw"),
              ("T4", "Transformar e validar (regras da fonte)"),
              ("T5", "Carregar stg (TRUNCATE + COPY)"),
              ("T6", "Registar problemas na quarentena (+ Q08)"),
              ("T7", "Inserir ou atualizar o facto (ON CONFLICT … WHERE mudou)"),
              ("T8", "Avançar o watermark")]
    d.add("TR_s", "start", "Início", 420, 492, pai="TR")
    ant = "TR_s"
    for k, (i, nome) in enumerate(passos):
        d.add(i, "task", nome, 480 + k * 150, 475, pai="TR")
        d.flow(f"FT{k}", ant, i)
        ant = i
    d.add("TR_e", "end", "COMMIT", 1680, 492, pai="TR")
    d.flow("FT8", ant, "TR_e")

    d.add("DS_or", "store", "visuelle_origem (só leitura)", 665, 640, pai="SP")
    d.link("AI1", "DS_or", "T2", [d.t("DS_or"), d.b("T2")], "in")
    d.add("DS_dw", "store", "visuelle_dw: raw, stg, dw", 1415, 640, pai="SP")
    d.link("AO2", "T7", "DS_dw", [d.b("T7"), d.t("DS_dw")], "out")

    d.add("A_tr", "ann", "Regras por fonte — talões: Q03 rejeita duplicados, Q05, Q06, cliente 0 · "
                         "reposições: semana ISO, Q04 soma, Q06 · relatório: junta vendas, descontos e preço, Q01, Q02",
          700, 290, 400, 74, pai="SP")
    d.link("AS2", "T4", "A_tr", [(945, 475), (945, 364)], "ann")

    d.add("B_tr", "berr", "Erro", 782, 592, pai="SP", anexo="TR")
    d.add("T_fal", "task", "Registar erro (ctl.erro) e marcar 'falha'", 740, 650, pai="SP")
    d.add("SP_err", "errend", "Falha da fonte", 910, 667, pai="SP")
    d.flow("F7", "B_tr", "T_fal", "", [d.b("B_tr"), d.t("T_fal")])
    d.flow("F8", "T_fal", "SP_err")
    d.add("A_rb", "ann", "ROLLBACK: raw, stg, quarentena, facto e watermark da fonte ficam como estavam",
          975, 652, 200, 64, pai="SP")
    d.link("AS3", "SP_err", "A_rb", [d.r("SP_err"), (975, 685)], "ann")

    d.add("T_suc", "task", "Marcar execução 'sucesso'", 1770, 295, pai="SP")
    d.add("SP_e", "end", "Fonte concluída", 1915, 312, pai="SP")
    d.flow("F9", "TR", "T_suc", "", [d.r("TR"), (1830, 510), d.b("T_suc")])
    d.flow("F10", "T_suc", "SP_e")

    d.flow("F11", "SP", "E_ok", "", [d.r("SP"), (2028, 505), d.b("E_ok")])
    d.add("B_sp", "berr", "Erro", 1482, 722, anexo="SP")
    d.add("E_int", "errend", "Etapa interrompida", 1590, 787)
    d.flow("F12", "B_sp", "E_int", "", [d.b("B_sp"), (1500, 805), d.l("E_int")])
    d.add("A_int", "ann", "As fontes já confirmadas mantêm-se; as seguintes não são processadas",
          1680, 770, 300, 46)
    d.link("AS4", "E_int", "A_int", [d.r("E_int"), (1680, 805)], "ann")
    d.pool = (0, 0, 2100, 870)
    return d


# ====================================================================== Figura 6.3: Google Trends
def fig6_3():
    d = D("carga_google_trends", "ETL — etapa google_trends (src/main_etl.py, extract_gtrends.py)")
    d.lanes = [("Lane_orq", "Orquestrador", 0, 230), ("Lane_carga", "Carga do ficheiro externo", 230, 560)]
    d.add("S", "start", "Pedido de carga (modo, data de referência)", 90, 62)
    d.add("GW", "gw", "Modo compatível e dim_atributo com termos?", 180, 55, lab=(140, 4, 130, 44))
    d.add("E_rec", "end", "Carga recusada (código 2)", 187, 160)
    d.add("A_rec", "ann", "Recusa antes de qualquer escrita", 250, 160, 200, 36)
    d.add("E_ok", "end", "Carga concluída", 2252, 62, lab=(2160, 66, 85, 28))
    d.flow("F1", "S", "GW")
    d.flow("F2", "GW", "E_rec", "não", [d.b("GW"), d.t("E_rec")], lab=(212, 118, 24, 14))
    d.link("AS1", "E_rec", "A_rec", [d.r("E_rec"), (250, 178)], "ann")

    d.add("T_reg", "task", "Registar execução 'em_curso' (ctl)", 330, 280)
    d.flow("F3", "GW", "T_reg", "sim", [d.r("GW"), (390, 80), d.t("T_reg")])
    d.add("DO_csv", "dobj", "vis2_gtrends_data.csv (original, nunca alterado)", 512, 410, lab=(470, 465, 125, 40))
    d.add("T_ler", "task", "Ler o ficheiro uma vez para memória", 480, 280)
    d.link("AI1", "DO_csv", "T_ler", [d.t("DO_csv"), d.b("T_ler")], "in")
    d.add("GW2", "gw", "SHA-256 = manifesto?", 640, 290, lab=(590, 252, 75, 28))
    d.add("T_fal1", "task", "Registar erro (ctl.erro) e marcar 'falha'", 605, 420)
    d.add("E_alt", "errend", "Ficheiro alterado (código 2; nada carregado nem copiado)", 760, 437)
    d.add("T_cop", "task", "Cópia datada para a pasta de aterragem (só se o conteúdo for novo)", 740, 280)
    d.add("DO_land", "dobj", "Cópia de aterragem", 900, 410, lab=(942, 420, 62, 28))
    d.add("T_long", "task", "Converter de largo (96 termos) para longo, sem alterar valores", 890, 280)
    d.flow("F4", "T_reg", "T_ler")
    d.flow("F5", "T_ler", "GW2")
    d.flow("F6", "GW2", "T_cop", "sim")
    d.flow("F6b", "T_cop", "T_long")
    d.flow("F7", "GW2", "T_fal1", "não", [d.b("GW2"), d.t("T_fal1")])
    d.flow("F8", "T_fal1", "E_alt")
    d.link("AO1", "T_cop", "DO_land", [d.b("T_cop"), (860, 435), (900, 435)], "out")

    d.add("TR", "trans", "Transação no DW (COMMIT no fim; ROLLBACK em caso de erro)", 1050, 260, 1130, 300)
    d.flow("F9", "T_long", "TR")
    passos = [("T1", "Bloquear a fonte e ler o watermark (FOR UPDATE)"),
              ("T2", "Registar o ficheiro em ctl.ficheiro_externo (um por conteúdo)"),
              ("T3", "Janela semana + 7 ≤ ref → raw (−1 preservado)"),
              ("T4", "Q09: −1, vazio ou fora de [0, 100] → NULL; 0 mantém-se → stg"),
              ("T5", "Quarentena: Q09 por termo; Q08"),
              ("T6", "Inserir ou atualizar o facto (ON CONFLICT … WHERE mudou)")]
    d.add("TR_s", "start", "Início", 1065, 322, pai="TR")
    ant = "TR_s"
    for k, (i, nome) in enumerate(passos):
        d.add(i, "task", nome, 1115 + k * 150, 300, w=134, h=80, pai="TR")
        d.flow(f"FT{k}", ant, i)
        ant = i
    # gateway "semanas novas?" na 2.ª linha da transação (da direita para a esquerda)
    d.add("GW3", "gw", "Chegaram semanas novas?", 2095, 455, pai="TR", lab=(2040, 512, 90, 28))
    d.flow("FT6", "T6", "GW3", "", [d.b("T6"), (1930, 400), (2120, 400), d.t("GW3")])
    d.add("T_q10", "task", "Recalcular qualidade_gt e Q10 (dim_atributo)", 1920, 445, pai="TR")
    d.add("GW4", "gw", "", 1820, 455, pai="TR")
    d.add("T_wm", "task", "Avançar o watermark", 1660, 445, pai="TR")
    d.add("TR_e", "end", "COMMIT", 1580, 462, pai="TR")
    d.flow("FT7", "GW3", "T_q10", "sim", [d.l("GW3"), d.r("T_q10")])
    d.flow("FT8", "GW3", "GW4", "não", [d.b("GW3"), (2120, 548), (1845, 548), d.b("GW4")], lab=(1960, 532, 24, 14))
    d.flow("FT9", "T_q10", "GW4", "", [d.l("T_q10"), d.r("GW4")])
    d.flow("FT10", "GW4", "T_wm", "", [d.l("GW4"), d.r("T_wm")])
    d.flow("FT11", "T_wm", "TR_e", "", [d.l("T_wm"), d.r("TR_e")])

    d.add("B_tr", "berr", "Erro", 1300, 542, anexo="TR")
    d.add("T_fal2", "task", "Registar erro (ctl.erro) e marcar 'falha'", 1258, 620)
    d.add("E_fal", "errend", "Falha (ROLLBACK; o watermark não avança)", 1440, 637)
    d.flow("F10", "B_tr", "T_fal2", "", [d.b("B_tr"), d.t("T_fal2")])
    d.flow("F11", "T_fal2", "E_fal")
    d.add("A_land", "ann", "A cópia é feita antes da transação: se a carga falhar, fica no disco sem registo; "
                           "na repetição é reutilizada e registada", 860, 530, 180, 100)
    d.link("AS2", "DO_land", "A_land", [d.b("DO_land"), (918, 530)], "ann")
    d.add("DS_dw", "store", "visuelle_dw: raw, stg, dw, ctl", 1695, 625)
    d.link("AO2", "T_wm", "DS_dw", [d.b("T_wm"), d.t("DS_dw")], "out")

    d.add("T_suc", "task", "Marcar execução 'sucesso'", 2210, 280)
    d.flow("F12", "TR", "T_suc", "", [d.r("TR"), (2195, 410), (2195, 315), d.l("T_suc")])
    d.flow("F13", "T_suc", "E_ok", "", [d.t("T_suc"), d.b("E_ok")])
    d.pool = (0, 0, 2400, 790)
    return d


# ====================================================================== Figura 6.4: dimensões
def fig6_4():
    d = D("carga_dimensoes", "ETL — etapa dimensoes (src/main_etl.py)")
    d.lanes = [("Lane_orq", "Orquestrador", 0, 170), ("Lane_carga", "Carga das dimensões", 170, 470)]
    d.add("S", "start", "Pedido de carga ou chamada por factos_internos", 90, 62, lab=(95, 114, 170, 28))
    d.add("A_s", "ann", "Sem modo: a etapa é idempotente e pode ser repetida", 170, 50, 230, 60)
    d.link("AS1", "S", "A_s", [d.r("S"), (170, 80)], "ann")
    d.add("T_reg", "task", "Registar execução 'em_curso' (ctl)", 50, 245)
    d.flow("F1", "S", "T_reg", "", [d.l("S"), (75, 80), (75, 245)])
    d.add("TR", "trans", "Transação no DW (COMMIT no fim; ROLLBACK em caso de erro)", 220, 210, 1110, 200)
    d.flow("F2", "T_reg", "TR")
    passos = [("T1", "Extrair produtos, lojas e marcos disponíveis à data (só leitura)"),
              ("T2", "Transformar: produtos, atributos, calendário 2015–2022, catálogo de modelos"),
              ("T3", "Gravar em raw só versões novas ou alteradas"),
              ("T4", "Carregar stg.produto e stg.loja"),
              ("T5", "Carregar as 5 dimensões (ON CONFLICT, SCD tipo 1, chaves estáveis)"),
              ("T6", "Q07: produtos sem atributos → membros −1 e quarentena")]
    d.add("TR_s", "start", "Início", 240, 292, pai="TR")
    ant = "TR_s"
    for k, (i, nome) in enumerate(passos):
        d.add(i, "task", nome, 300 + k * 160, 270, w=130, h=80, pai="TR")
        d.flow(f"FT{k}", ant, i)
        ant = i
    d.add("TR_e", "end", "COMMIT", 1270, 292, pai="TR")
    d.flow("FT6", ant, "TR_e")
    d.add("DS_or", "store", "visuelle_origem (só leitura)", 340, 450)
    d.link("AI1", "DS_or", "T1", [d.t("DS_or"), (365, 350)], "in")
    d.add("DS_dw", "store", "visuelle_dw: raw, stg, dw, ctl", 1005, 450)
    d.link("AO1", "T5", "DS_dw", [(1030, 350), d.t("DS_dw")], "out")
    d.add("B_tr", "berr", "Erro", 652, 392, anexo="TR")
    d.add("T_fal", "task", "Registar erro (ctl.erro) e marcar 'falha'", 610, 460)
    d.add("E_fal", "errend", "Falha (ROLLBACK)", 790, 477)
    d.flow("F3", "B_tr", "T_fal", "", [d.b("B_tr"), d.t("T_fal")])
    d.flow("F4", "T_fal", "E_fal")
    d.add("T_suc", "task", "Marcar execução 'sucesso'", 1370, 275)
    d.add("E_ok", "end", "Dimensões carregadas", 1530, 62, lab=(1420, 66, 100, 28))
    d.flow("F5", "TR", "T_suc")
    d.flow("F6", "T_suc", "E_ok", "", [d.r("T_suc"), (1548, 310), d.b("E_ok")])
    d.pool = (0, 0, 1640, 640)
    return d


# ====================================================================== Figura 6.5: reviews (dois processos)
def fig6_5():
    # 1) importação para o MongoDB: processo de arranque, fora do ETL (src/bootstrap/importar_reviews.py)
    a = D("importacao_reviews", "Importação no MongoDB (arranque, fora do ETL)", part="Pool_importacao")
    a.add("I_S", "start", "Pedido de importação (importar_reviews.py)", 90, 132, lab=(45, 172, 126, 28))
    a.add("I_T_sha", "task", "Verificar os dois ficheiros contra o manifesto (SHA-256 e tamanho)", 170, 115)
    a.add("I_DO", "dobj", "Ficheiros Amazon_Fashion: reviews e metadados (JSON Lines comprimidos)", 212, 255,
          lab=(150, 310, 160, 42))
    a.link("I_AI1", "I_DO", "I_T_sha", [a.t("I_DO"), a.b("I_T_sha")], "in")
    a.add("I_GW", "gw", "Iguais ao manifesto?", 330, 125, lab=(305, 90, 100, 28))
    a.add("I_E_alt", "errend", "Ficheiros alterados: nada carregado (código 2)", 337, 255, lab=(305, 296, 100, 42))
    a.flow("I_F1", "I_S", "I_T_sha")
    a.flow("I_F2", "I_T_sha", "I_GW")
    a.flow("I_F3", "I_GW", "I_E_alt", "não", [a.b("I_GW"), a.t("I_E_alt")], lab=(362, 205, 24, 14))
    a.add("I_SP", "sub", "Escrita em lotes de 5000 documentos (sem transação)", 430, 50, 620, 200)
    a.flow("I_F4", "I_GW", "I_SP", "sim", lab=(388, 130, 24, 14))
    a.add("I_SP_s", "start", "Início", 450, 132, pai="I_SP")
    for k, (i, nome) in enumerate([("I_T_rev", "Ler as reviews: pressupostos, janela de 31/10/2016 a "
                                                "23/02/2020, supressão; repetidas uma vez"),
                                   ("I_T_oc", "Gravar _ocorrencias nas reviews repetidas"),
                                   ("I_T_prod", "Ler os metadados só dos produtos com reviews na janela")]):
        a.add(i, "task", nome, 510 + k * 170, 110, w=140, h=80, pai="I_SP")
        a.flow(f"I_FS{k}", ["I_SP_s", "I_T_rev", "I_T_oc"][k], i)
    a.add("I_SP_e", "end", "Escrito", 1005, 132, pai="I_SP")
    a.flow("I_FS3", "I_T_prod", "I_SP_e")
    a.add("I_A_ins", "ann", "1.ª carga (coleções vazias): inserção, com os índices secundários só no fim; nas "
                            "seguintes, upsert com $setOnInsert (repetir não altera nada)", 450, 288, 205, 92)
    a.link("I_AS1", "I_SP", "I_A_ins", [(575, 250), (575, 290)], "ann")
    a.add("I_B", "berr", "Pressuposto falhou", 700, 232, anexo="I_SP", lab=(740, 256, 90, 28))
    a.add("I_E_pf", "errend", "Carga parada (código 2)", 700, 305, lab=(668, 346, 100, 28))
    a.flow("I_F5", "I_B", "I_E_pf", "", [a.b("I_B"), a.t("I_E_pf")])
    a.add("I_A_pf", "ann", "O que já foi escrito fica e é válido; uma nova carga completa-o. Só uma carga "
                           "completa fica em cargas", 850, 290, 165, 90)
    a.link("I_AS2", "I_E_pf", "I_A_pf", [a.r("I_E_pf"), (850, 323)], "ann")
    a.add("I_T_idx", "task", "(Re)criar os índices secundários", 1080, 115)
    a.add("I_T_cg", "task", "Registar a carga em cargas (SHA-256 dos ficheiros e contagens)", 1240, 115)
    a.add("I_E", "end", "Reviews no MongoDB", 1400, 132)
    a.flow("I_F6", "I_SP", "I_T_idx")
    a.flow("I_F7", "I_T_idx", "I_T_cg")
    a.flow("I_F8", "I_T_cg", "I_E")
    a.add("I_DS", "store", "MongoDB: reviews, produtos e cargas", 1138, 300, ref="DS_mongo", lab=(1088, 354, 150, 28))
    a.link("I_AO1", "I_SP", "I_DS", [(1030, 250), (1030, 325), a.l("I_DS")], "out")
    a.link("I_AO2", "I_T_cg", "I_DS", [a.b("I_T_cg"), (1300, 325), a.r("I_DS")], "out")
    a.pool = (0, 0, 2500, 400)

    # 2) etapa reviews do ETL (src/main_etl.py, etapa_reviews)
    d = D("carga_reviews", "ETL — etapa reviews (src/main_etl.py)", part="Pool_etl")
    d.lanes = [("Lane_rev_orq", "Orquestrador", 420, 240), ("Lane_rev_carga", "Carga das reviews", 660, 480)]
    d.add("S", "start", "Pedido de carga (modo, data de referência)", 90, 502)
    d.add("GW", "gw", "Modo compatível, termos em dim_atributo e carga do MongoDB igual ao manifesto?", 180, 495,
          lab=(115, 432, 180, 56))
    d.add("E_rec", "end", "Carga recusada (código 2)", 187, 570)
    d.add("A_rec", "ann", "Recusa antes de qualquer escrita, nem em ctl.execucao; também se o MongoDB estiver "
                          "inacessível", 255, 556, 150, 84)
    d.flow("F1", "S", "GW")
    d.flow("F2", "GW", "E_rec", "não", [d.b("GW"), d.t("E_rec")], lab=(212, 548, 24, 14))
    d.link("AS1", "E_rec", "A_rec", [d.r("E_rec"), (255, 588)], "ann")
    d.add("T_reg", "task", "Registar execução 'em_curso' (ctl)", 330, 815)
    d.flow("F3", "GW", "T_reg", "sim", [d.r("GW"), (430, 520), (430, 815)], lab=(240, 500, 24, 14))

    d.add("TR", "trans", "Transação no DW (COMMIT no fim; ROLLBACK em caso de erro)", 480, 700, 1835, 300)
    d.flow("F4", "T_reg", "TR")
    d.add("TR_s", "start", "Início", 500, 852, pai="TR")
    d.add("R1", "task", "Bloqueio consultivo da fonte; ler o watermark (FOR UPDATE) e confirmar o modo",
          555, 830, w=125, h=80, pai="TR")
    d.add("R2", "task", "Janela de semanas novas e terminadas; esvaziar a stg",
          705, 830, w=125, h=80, pai="TR")
    d.flow("FT0", "TR_s", "R1")
    d.flow("FT1", "R1", "R2")
    d.add("SP", "sub", "Por bloco de 13 semanas (multi-instância sequencial)", 860, 760, 925, 220, pai="TR", mi=True)
    d.flow("FT2", "R2", "SP")
    d.add("SP_s", "start", "Início", 880, 852, pai="SP")
    blocos = [("B1", "Extrair as reviews do bloco ($match e $project; sem os utilizadores suprimidos)"),
              ("B2", "Extrair os produtos das reviews ($group e $lookup em produtos)"),
              ("B3", "Gravar em raw a projeção das reviews e os produtos com conteúdo novo"),
              ("B4", "Transformar: filtro de vestuário, termos, atributo × semana; Q11–Q13"),
              ("B5", "Carregar stg.opiniao_atributo; Q11–Q13 na quarentena")]
    ant = "SP_s"
    for k, (i, nome) in enumerate(blocos):
        d.add(i, "task", nome, 935 + k * 160, 830, w=135, h=80, pai="SP")
        d.flow(f"FB{k}", ant, i)
        ant = i
    d.add("SP_e", "end", "Bloco carregado", 1730, 852, pai="SP", lab=(1718, 892, 60, 28))
    d.flow("FB5", ant, "SP_e")
    passos = [("R4", "Q08: termo ou semana sem membro nas dimensões → quarentena"),
              ("R5", "Inserir ou atualizar o facto (ON CONFLICT … WHERE mudou)"),
              ("R6", "Avançar o watermark (última semana processada)")]
    ant = "SP"
    for k, (i, nome) in enumerate(passos):
        d.add(i, "task", nome, 1810 + k * 150, 830, w=125, h=80, pai="TR")
        d.flow(f"FT{k + 3}", ant, i)
        ant = i
    d.add("TR_e", "end", "COMMIT", 2260, 852, pai="TR")
    d.flow("FT6", ant, "TR_e")

    d.add("DS_mg", "store", "MongoDB (utilizador reviews_leitura)", 1138, 480, ref="DS_mongo", lab=(1192, 490, 130, 28))
    d.link("AI1", "DS_mg", "B1", [d.l("DS_mg"), (1002, 505), d.t("B1")], "in")
    d.link("AI2", "DS_mg", "B2", [d.b("DS_mg"), d.t("B2")], "in")
    d.add("A_tx", "ann", "O MongoDB e o PostgreSQL não partilham transações: a extração só lê, e a consistência "
                         "apoia-se na idempotência das duas cargas", 1400, 470, 330, 50)
    d.link("AS2", "SP", "A_tx", [(1700, 760), (1700, 520)], "ann")
    d.add("DS_dw", "store", "visuelle_dw: raw, stg, dw, ctl", 1998, 1050)
    d.link("AO1", "R5", "DS_dw", [d.b("R5"), d.t("DS_dw")], "out")

    d.add("B_tr", "berr", "Erro", 1000, 982, anexo="TR")
    d.add("T_fal", "task", "Registar erro (ctl.erro) e marcar 'falha'", 958, 1045)
    d.add("E_fal", "errend", "Falha (ROLLBACK; o watermark não avança)", 1140, 1062, lab=(1182, 1066, 150, 28))
    d.flow("F5", "B_tr", "T_fal", "", [d.b("B_tr"), d.t("T_fal")])
    d.flow("F6", "T_fal", "E_fal")
    d.add("T_suc", "task", "Marcar execução 'sucesso'", 2345, 815)
    d.add("E_ok", "end", "Carga concluída", 2387, 502, lab=(2300, 506, 80, 28))
    d.flow("F7", "TR", "T_suc")
    d.flow("F8", "T_suc", "E_ok", "", [d.t("T_suc"), d.b("E_ok")])
    d.pool = (0, 420, 2500, 720)
    return documento("reviews", [a, d], '<bpmn:dataStore id="DS_mongo" name="MongoDB (base reviews)" />\n')


# ====================================================================== Figura 4.2: ciclo semanal (proposto)
def fig4_2():
    d = D("ciclo_semanal", "Ciclo semanal de decisão da ZAZA (proposto)")
    d.lanes = [("Lane_sis", "Sistema de dados", 0, 140), ("Lane_eng", "Engenheiro de dados", 140, 190),
               ("Lane_ges", "Gestor de categoria", 330, 160), ("Lane_cie", "Cientista de dados", 490, 130),
               ("Lane_pla", "Planeamento e reposição", 620, 150), ("Lane_mkt", "Marketing e CRM", 770, 120)]
    d.add("TS", "tstart", "Segunda-feira, depois do fecho da semana", 90, 52, lab=(50, 92, 116, 28))
    d.add("T_etl", "task", "Carga incremental da semana terminada (ETL)", 180, 35)
    d.add("T_an", "task", "Atualizar indicadores, alertas e previsões (análise)", 340, 35)
    d.flow("F1", "TS", "T_etl")
    d.flow("F2", "T_etl", "T_an")
    d.add("A_impl", "ann", "Implementado: ETL, análise e 7 dashboards; a tarefa semanal corre um micro-lote na base "
                           "de demonstração, com aviso passivo de falhas (RO7 parcial). Proposto: as raias dos "
                           "perfis, sem utilizadores reais", 500, 40, 440, 60)
    d.link("AS1", "T_an", "A_impl", [d.r("T_an"), (500, 70)], "ann")
    d.add("T_d6", "task", "Rever cargas, quarentena e execuções falhadas (dashboard 6)", 480, 155, w=135, h=80)
    d.flow("F3", "T_an", "T_d6", "", [d.b("T_an"), (400, 195), d.l("T_d6")])
    d.add("GW_ok", "gw", "Dados prontos?", 650, 170, lab=(630, 150, 90, 14))
    d.flow("F4", "T_d6", "GW_ok")
    d.add("T_cor", "task", "Corrigir ou reprocessar a carga e a análise", 730, 245)
    d.flow("F5", "GW_ok", "T_cor", "não", [d.b("GW_ok"), (675, 280), d.l("T_cor")], lab=(682, 250, 24, 14))
    d.add("GW_m", "gw", "", 890, 170)
    d.flow("F6", "GW_ok", "GW_m", "sim", lab=(770, 177, 24, 14))
    d.flow("F7", "T_cor", "GW_m", "", [d.r("T_cor"), (915, 280), d.b("GW_m")])
    d.add("PG_f", "pgw", "", 970, 385)
    d.flow("F8", "GW_m", "PG_f", "", [d.r("GW_m"), (995, 195), d.t("PG_f")])
    d.add("T_g1", "task", "Rever as anomalias por atributo e, se preciso, o sortido e as encomendas (dashboard 1)",
          1050, 370, w=135, h=80)
    d.add("T_g2", "task", "Rever a lista de produtos em alerta (dashboard 2)", 1215, 375)
    d.flow("F9", "PG_f", "T_g1")
    d.flow("F10", "T_g1", "T_g2")
    d.add("GW_dv", "gw", "Dúvidas sobre o modelo?", 1370, 385, lab=(1350, 348, 90, 28))
    d.flow("F11", "T_g2", "GW_dv")
    d.add("T_c", "task", "Explicar a validade e os limites do alerta", 1450, 520)
    d.add("GW_dm", "gw", "", 1600, 530)
    d.flow("F12", "GW_dv", "T_c", "sim", [d.b("GW_dv"), (1395, 555), d.l("T_c")], lab=(1402, 470, 24, 14))
    d.flow("F13", "T_c", "GW_dm")
    d.flow("F14", "GW_dv", "GW_dm", "não", [d.r("GW_dv"), (1625, 410), d.t("GW_dm")], lab=(1510, 392, 24, 14))
    d.add("T_p1", "task", "Aprovar o reforço da reposição dos produtos em alerta (dashboard 7, por loja)",
          1680, 655, w=135, h=80)
    d.add("T_p2", "task", "Ajustar as quantidades da reposição semanal por categoria (dashboard 3)",
          1845, 655, w=135, h=80)
    d.flow("F15", "GW_dm", "T_p1", "", [d.b("GW_dm"), (1625, 695), d.l("T_p1")])
    d.flow("F16", "T_p1", "T_p2")
    d.add("DO_reg", "dobj", "Registo das decisões sobre os alertas (proposto; fora do sistema)", 1730, 520,
          lab=(1772, 525, 150, 42))
    d.link("AO1", "T_p1", "DO_reg", [d.t("T_p1"), (1748, 570)], "out")
    d.add("T_m", "task", "Dar contexto às campanhas (dashboard 5, só descritivo)", 1050, 795)
    d.flow("F17", "PG_f", "T_m", "", [d.b("PG_f"), (995, 830), d.l("T_m")])
    d.add("PG_j", "pgw", "", 2010, 670)
    d.add("E_fim", "end", "Decisões da semana tomadas", 2100, 677)
    d.flow("F18", "T_p2", "PG_j")
    d.flow("F19", "T_m", "PG_j", "", [d.r("T_m"), (2035, 830), d.b("PG_j")])
    d.flow("F20", "PG_j", "E_fim")
    d.pool = (0, 0, 2180, 890)
    return d


if __name__ == "__main__":
    pasta = sys.argv[1]
    for nome, f in (("fig6_2_bpmn_fonte_interna", fig6_2), ("fig6_3_bpmn_google_trends", fig6_3),
                    ("fig6_4_bpmn_dimensoes", fig6_4), ("fig6_5_bpmn_reviews", fig6_5),
                    ("fig4_2_bpmn_ciclo_semanal", fig4_2)):
        x = f()
        open(f"{pasta}/{nome}.bpmn", "w", encoding="utf-8").write(x if isinstance(x, str) else x.xml())
        print(nome)
