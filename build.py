# 用法：python3 build.py   （在放著 board-source.html 的資料夾執行）
# 作用：把 board-source.html（原始碼）裡的兩個預留位置換成圖片與 PDF 函式庫，輸出 index.html（可直接使用的完整版）
# 前置：需要 Python 3 與 npm，且電腦能連網（會下載 heic-to@1.6.7 與 pdfjs-dist@3.11.174，兩個版本都固定，避免日後套件更新讓組裝失敗）
import re, os, glob, subprocess, tarfile, tempfile
work = tempfile.mkdtemp()
subprocess.run(['npm','pack','heic-to@1.6.7','pdfjs-dist@3.11.174'], cwd=work, check=True)
for t in glob.glob(work+'/*.tgz'):
    d = os.path.join(work, os.path.basename(t)[:-4]); os.makedirs(d); tarfile.open(t).extractall(d)
heic = glob.glob(work+'/heic-to*/package/dist/csp/heic-to.min.js')[0]
pdfm = glob.glob(work+'/pdfjs-dist*/package/build/pdf.min.js')[0]
pdfw = glob.glob(work+'/pdfjs-dist*/package/build/pdf.worker.min.js')[0]
s = open('board-source.html', encoding='utf-8').read()
h = open(heic, encoding='utf-8').read().rstrip()
tail = h[h.rindex('export{'):]
m = re.match(r'export\{(\w+) as heicTo,(\w+) as isHeic\};', tail); assert m, tail
h = h[:h.rindex('export{')] + 'window.__heicTo={heicTo:%s,isHeic:%s};' % (m.group(1), m.group(2))
s = s.replace('<!--HEIC_LIB-->','<script type="module">'+h+'</script>')
s = s.replace('<!--PDF_LIB-->','<script>'+open(pdfm, encoding='utf-8').read()+'</script>\n<script>'+open(pdfw, encoding='utf-8').read()+'\nwindow.pdfjsWorker = window["pdfjs-dist/build/pdf.worker"];</script>')
open('index.html','w', encoding='utf-8').write(s); print('built', len(s))
