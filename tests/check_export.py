"""Exercise the visible export action and real downloads using a labelled technical tone fixture."""
import argparse,copy,json,sys,threading,urllib.request,urllib.error
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
sys.path.insert(0,str(ROOT/'tests'))
from project import create
from package import build_html
from lib.project_data import read,write,probe,sha
from render import browser_path
from voice import bind_audio
from serve import make_server
from run_checks import tone
from validate import report as delivery_report

def check(out):
    out=Path(out).resolve();out.mkdir(parents=True,exist_ok=True)
    path=create(out/'合成导出技术验证','合成导出技术验证',ROOT/'assets/profiles/generic-midcentury-serena.json')
    p=read(path);assert p['export']['captions'] is False
    report={'fixture':'synthetic technical tone; not narration or a teaching-quality review','viewports':[],'pageErrors':[]}
    p.pop('teaching',None);p['canvas']['fps']=6
    s=p['scenes'][0];s.update(narration='先查看问题。再查看原文。',leadIn=.2,gapAfter=.2,duration=1.8)
    s['audio']=bind_audio(tone(1.4),s['narration'],p['voice'],{'type':'synthetic-technical-tone','notNarration':True})
    s['audio']['cues']=[{'start':0,'end':.7,'text':'先查看问题。'},{'start':.7,'end':1.4,'text':'再查看原文。'}]
    s['layers']=[
        {'id':'brand','type':'shape','exportRole':'background','shape':'rect','x':0,'y':0,'width':1280,'height':720,'fill':'#472296'},
        {'id':'object','type':'shape','shape':'rect','x':80,'y':150,'width':280,'height':180,'fill':'#8ACFC6','keyframes':[{'at':0,'x':80},{'at':1.8,'x':480}]},
        {'id':'actor','type':'shape','exportRole':'actor','shape':'circle','x':1020,'y':240,'width':160,'height':240,'fill':'#E8B43A'},
    ]
    write(path,p);build_html(path)
    server=make_server(path);threading.Thread(target=server.serve_forever,daemon=True).start()
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=browser_path(path.parent))
            page=browser.new_page(viewport={'width':1440,'height':900},accept_downloads=True)
            page.on('pageerror',lambda error:report['pageErrors'].append(str(error)))
            page.goto(server.ktv_url);page.wait_for_function('!!window.KTVEditor')
            assert page.locator('#exportComposite').count()==1
            for width,height in [(1440,900),(1024,768),(390,844)]:
                page.set_viewport_size({'width':width,'height':height})
                result=page.locator('#exportComposite').evaluate('''b=>{const r=b.getBoundingClientRect();return {width:innerWidth,height:innerHeight,firstScreen:r.x>=0&&r.y>=0&&r.right<=innerWidth&&r.bottom<=innerHeight,uncovered:document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)===b,outsideAside:!b.closest('aside'),scrollY}}''')
                assert result['firstScreen'] and result['uncovered'] and result['outsideAside'] and result['scrollY']==0,result
                report['viewports'].append(result)
            page.set_viewport_size({'width':1440,'height':900})
            page.locator('.export-toolbar').screenshot(path=str(out/'首屏导出按钮.png'))
            page.click('#exportComposite');assert '合成尚未配置' in page.locator('#status').inner_text()
            report['unconfiguredCompositeExplainsMissingSetup']=True
            p['export']['allowComposite']=True;write(path,p);build_html(path);before=copy.deepcopy(read(path))
            page.reload();page.wait_for_function('!!window.KTVEditor')
            with page.expect_download(timeout=180000) as item:page.click('#exportComposite')
            movie=out/'按钮下载.mp4';item.value.save_as(str(movie))
            assert movie.stat().st_size>5000
            info=probe(movie,path.parent);streams=info['streams']
            assert any(x.get('codec_name')=='h264' for x in streams)
            assert any(x.get('codec_name')=='aac' for x in streams)
            assert abs(float(info['format']['duration'])-1.8)<.2
            after=read(path);assert after['export']==before['export'] and after['scenes'][0]['narration']==before['scenes'][0]['narration']
            assert page.evaluate('KTVEditor.getProject().export.mode')=='knowledge'
            report.update(actualMP4Download=True,downloadName=item.value.suggested_filename,downloadBytes=movie.stat().st_size,downloadSHA256=sha(movie.read_bytes()),originalProjectPreserved=True)
            with page.expect_download() as item:page.click('#exportSRT')
            subtitle=out/'按钮下载.srt';item.value.save_as(str(subtitle));txt=subtitle.read_text(encoding='utf-8-sig')
            assert '先查看问题' in txt and '再查看原文' in txt and '。' not in txt
            assert '00:00:00,200 --> 00:00:00,900' in txt
            report['separateShortSRTDownload']=True
            page.select_option('#outputMode','composite');page.check('#showCaptions');page.click('#export')
            page.wait_for_function('document.getElementById("status").textContent.startsWith("已导出：")',timeout=180000)
            result=delivery_report(path,True,True)
            assert not result['errors'],result['errors']
            report['currentModeCompositeAlsoPackagesAndValidates']=True
            page.locator('#narration').fill('已修改旁白。');page.click('#exportComposite')
            assert '更新当前配音' in page.locator('#status').inner_text()
            report['staleNarrationBlocksOldExport']=True
            page.reload();page.wait_for_function('!!window.KTVEditor')
            with page.expect_download() as item:page.click('#saveHTML')
            portable=out/'保存当前HTML.html';item.value.save_as(str(portable))
            page.goto(portable.as_uri());page.wait_for_function('!!window.KTVEditor');page.click('#exportComposite')
            assert '启动编辑器入口' in page.locator('#status').inner_text()
            report['offlineSaveExplainsLocalRenderingRequirement']=True
            assert not report['pageErrors'];browser.close()
        try:urllib.request.urlopen(f'http://127.0.0.1:{server.server_port}/api/downloads/missing')
        except urllib.error.HTTPError as error:assert error.code==403
        else:raise AssertionError('download requires session token')
        report['downloadsRequireSessionToken']=True
    finally:server.shutdown();server.server_close()
    report['status']='pass';write(out/'导出检查.json',report);print(json.dumps(report,ensure_ascii=False,indent=2))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--out',required=True)
    check(parser.parse_args().out)
