"""Gera ficheiros BPMN 2.0 (semântica + DI) para as Figuras 6.2–6.4 do relatório."""
from __future__ import annotations
import sys
from xml.sax.saxutils import escape

DIM = {"start": (36, 36), "end": (36, 36), "errend": (36, 36), "task": (120, 70), "call": (130, 76),
       "gw": (50, 50), "store": (50, 50), "dobj": (36, 50), "berr": (36, 36)}


class D:
    def __init__(self, pid, pool_name):
        self.pid, self.pool_name = pid, pool_name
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
            return f'<bpmn:dataStoreReference id="{i}"{nome} />'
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

    def xml(self):
        lanes = ""
        if self.lanes:
            lanes = "<bpmn:laneSet id=\"LS\">"
            for lid, nome, y, h in self.lanes:
                refs = "".join(f"<bpmn:flowNodeRef>{i}</bpmn:flowNodeRef>" for i in self.ordem
                               if self.el[i]["pai"] is None and self.el[i]["tipo"] not in ("ann", "store", "dobj")
                               and y <= self.el[i]["y"] + self.el[i]["h"] / 2 < y + h)
                lanes += f'<bpmn:lane id="{lid}" name="{escape(nome)}">{refs}</bpmn:lane>'
            lanes += "</bpmn:laneSet>"
        di = []
        px, py, pw, ph = self.pool
        di.append(f'<bpmndi:BPMNShape id="{self.pid}_pool_di" bpmnElement="Pool" isHorizontal="true">'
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
        return f'''<?xml version="1.0" encoding="UTF-8"?>
<bpmn:definitions xmlns:bpmn="http://www.omg.org/spec/BPMN/20100524/MODEL" xmlns:bpmndi="http://www.omg.org/spec/BPMN/20100524/DI" xmlns:dc="http://www.omg.org/spec/DD/20100524/DC" xmlns:di="http://www.omg.org/spec/DD/20100524/DI" id="Defs_{self.pid}" targetNamespace="https://github.com/visuelle-tendencias/esd" exporter="gerar.py (BPMN 2.0)" exporterVersion="1.0">
<bpmn:collaboration id="Collab_{self.pid}"><bpmn:participant id="Pool" name="{escape(self.pool_name)}" processRef="{self.pid}" /></bpmn:collaboration>
<bpmn:process id="{self.pid}" isExecutable="false">{lanes}{self._conteudo(None)}</bpmn:process>
<bpmndi:BPMNDiagram id="Diag_{self.pid}"><bpmndi:BPMNPlane id="Plane_{self.pid}" bpmnElement="Collab_{self.pid}">
{chr(10).join(di)}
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


if __name__ == "__main__":
    pasta = sys.argv[1]
    for nome, f in (("fig6_2_bpmn_fonte_interna", fig6_2), ("fig6_3_bpmn_google_trends", fig6_3),
                    ("fig6_4_bpmn_dimensoes", fig6_4)):
        open(f"{pasta}/{nome}.bpmn", "w", encoding="utf-8").write(f().xml())
        print(nome)
