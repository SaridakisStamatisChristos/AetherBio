import os,sys,time,subprocess,socket,shutil
import pytest
from pathlib import Path

@pytest.mark.browser
def test_real_editor_roundtrip(tmp_path):
    pw=pytest.importorskip('playwright.sync_api');s=socket.socket();s.bind(('127.0.0.1',0));port=s.getsockname()[1];s.close();url=f'http://127.0.0.1:{port}'
    env=os.environ.copy();env['PYTHONPATH']=str(Path(__file__).resolve().parents[1]/'src')
    proc=subprocess.Popen([sys.executable,'-m','aetherbio.cli','serve','--workspace',str(tmp_path/'lab'),'--port',str(port)],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        import urllib.request
        for _ in range(100):
            try:
                urllib.request.urlopen(url+'/health/ready',timeout=.5).close();break
            except OSError:time.sleep(.1)
        else:pytest.fail('server failed to start')
        with pw.sync_playwright() as p:
            opts={'headless':True};exe=shutil.which('chromium')
            if exe:opts.update(executable_path=exe,args=['--no-sandbox'])
            browser=p.chromium.launch(**opts);page=browser.new_page(viewport={'width':1280,'height':720});requests=[];errors=[];page.on('request',lambda r:requests.append(r.url));page.on('pageerror',lambda e:errors.append(str(e)));page.goto(url)
            page.get_by_role('button',name='reversible transfer',exact=True).click();page.locator('#status').get_by_text('Validated',exact=False).wait_for();page.get_by_role('button',name='Run saved model').click();page.locator('#runlabel').get_by_text('succeeded',exact=False).wait_for(timeout=30000);page.locator('#plot polyline').first.wait_for();before=page.locator('#plot polyline').first.get_attribute('points');label=page.locator('#runlabel').text_content()
            page.get_by_label('k',exact=True).first.fill('0.8');page.get_by_label('k',exact=True).first.press('Tab');page.get_by_role('button',name='Run saved model').click();page.wait_for_function("old=>document.querySelector('#runlabel').textContent.includes('succeeded') && document.querySelector('#runlabel').textContent!==old && !document.querySelector('#run').disabled",arg=label,timeout=30000);after=page.locator('#plot polyline').first.get_attribute('points');assert before!=after
            page.get_by_role('button',name='Compare previous run').click();assert page.locator('#plot polyline').count()>=4
            page.get_by_role('button',name='SVG',exact=True).click();page.get_by_role('link',name='Download SVG').wait_for();
            path=Path(os.environ.get('AETHERBIO_SCREENSHOTS',str(tmp_path)));path.mkdir(parents=True,exist_ok=True);page.screenshot(path=str(path/'reaction-workbench.png'),full_page=True);page.set_viewport_size({'width':390,'height':844});page.screenshot(path=str(path/'narrow-workbench.png'),full_page=True)
            assert not errors,errors;assert all(r.startswith(url) for r in requests),requests;browser.close()
    finally:proc.terminate();proc.wait(timeout=10)
