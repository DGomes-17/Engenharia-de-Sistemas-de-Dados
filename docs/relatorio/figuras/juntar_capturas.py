"""Registo do procedimento usado para juntar as capturas do Metabase (Figuras 7.3 a 7.8, 31/10/2026).
Cada dashboard foi desenhado com 1 560 px de largura e capturado em partes de 780 x 1 100 px no browser da
aplicação; este script cola as partes nas suas posições. As partes de origem não estão no repositório."""
from PIL import Image
T="/root/.claude/projects/-home-claude/093847e9-0967-5dc0-83d6-944f4b5e43aa/tool-results/mcp-remote-devices-blob-"
D="/home/claude/work/Trabalho1/visuelle-tendencias/docs/relatorio/figuras/"
dash={
 "fig7_3_dashboard1_tendencias":(2207,[(0,0,"1793484395584-zvv0q6"),(780,0,"1793484395584-omhar1"),(0,1100,"1793484395584-k4h3wo"),(780,1100,"1793484395584-7uisth")]),
 "fig7_4_dashboard2_deteccao":(2393,[(0,0,"1793484427464-7ol0ui"),(780,0,"1793484427464-eughod"),(0,1100,"1793484427464-elkm80"),(780,1100,"1793484427465-qel0k2"),(0,1293,"1793484436874-yty2z1"),(780,1293,"1793484436874-npajp0")]),
 "fig7_5_dashboard3_previsoes":(2207,[(0,0,"1793484638690-cy04zo"),(780,0,"1793484638690-x3p2ew"),(0,1100,"1793484464550-ijpz5w"),(780,1100,"1793484464551-3dryo4")]),
 "fig7_6_dashboard4_avaliacao":(2269,[(0,0,"1793484487504-3mtha4"),(780,0,"1793484487504-tnm2g4"),(0,1100,"1793484487504-571w35"),(780,1100,"1793484487504-r72gw9"),(0,1169,"1793484512154-fhxpjj"),(780,1169,"1793484512154-xweed6")]),
 "fig7_7_dashboard5_google_trends":(1649,[(0,0,"1793484512154-fbxt2j"),(780,0,"1793484512154-v2tkf3"),(0,549,"1793484512154-zy6esz"),(780,549,"1793484512154-43fqyf")]),
 "fig7_8_dashboard6_qualidade":(1876,[(0,0,"1793484561547-j9sanx"),(780,0,"1793484561547-8sp30p"),(0,776,"1793484561547-o48ffb"),(780,776,"1793484561547-wle7nl")]),
}
S=1
for nome,(H,tiles) in dash.items():
    W=1545  # corta a barra de deslocamento à direita
    img=Image.new("RGB",(W*S//1,(H-30)*S//1),"white")
    for x,y,f in tiles:
        t=Image.open(T+f+".jpg").convert("RGB")
        if f=="1793484638690-x3p2ew":   # gráfico de linhas desenhado 8 px abaixo na metade direita: realinha só o interior do gráfico
            t.paste(t.crop((0,658,800,1090)),(0,650))
        t=t.resize((780*S,1100*S),Image.LANCZOS)
        img.paste(t,(x*S,y*S))
    img=img.crop((0,0,W*S,(H-40)*S))
    img.save(D+nome+".png",optimize=True)
    print(nome,img.size)
