import subprocess, glob, sys
from PIL import Image
pdf='relatorio_consolidado_provisorio.pdf'; a,b,res=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]) if len(sys.argv)>3 else 40
subprocess.run(['pdftoppm','-r',str(res),'-png','-f',str(a),'-l',str(b),pdf,'verif/p'])
fs=sorted(glob.glob('verif/p-*.png'))
ims=[Image.open(f) for f in fs]; W=max(i.size[0] for i in ims); H=max(i.size[1] for i in ims); cols=6
c=Image.new('RGB',(W*cols,H*((len(ims)+cols-1)//cols)),'white')
for i,im in enumerate(ims): c.paste(im,((i%cols)*W,(i//cols)*H))
c.save(f'verif/folha_{a}_{b}.png'); [__import__('os').remove(f) for f in fs]
