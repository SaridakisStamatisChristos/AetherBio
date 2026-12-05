import os,sys,time,subprocess,socket,shutil,json,hashlib,math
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
            page.set_viewport_size({'width':1280,'height':720})
            manifest=[]
            def capture(name):
                file=path/(name+'.png');panel=page.locator('#ensemble' if name=='stochastic-ensemble' else '#plot');panel.screenshot(path=str(file))
                data=page.evaluate("()=>({project:project.project_id,revision,run_id:run?.id||null,model_hash:run?.meta?.model_hash||null,model:project.model})")
                manifest.append({'file':file.name,'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),**data})
            page.locator('#network [data-state]').first.press('Enter');assert page.locator('#network [data-state]').first.get_attribute('aria-pressed')=='true'
            page.get_by_role('button',name='Toggle theme').click();assert page.locator('body').get_attribute('class')=='dark';page.get_by_role('button',name='Toggle theme').click()
            capture('reaction-edited')
            # Invalid declared edits are never silently committed.
            page.get_by_label('forward unit',exact=True).fill('kg');page.get_by_label('forward unit',exact=True).press('Tab');page.locator('#validate').click();page.wait_for_function("()=>/expected|unit/i.test(document.querySelector('#status').textContent)&&!document.querySelector('#status').textContent.includes('Validated')",timeout=15000)
            page.locator('#undo').click();page.locator('#validate').click();page.locator('#status').get_by_text('Validated',exact=False).wait_for()
            page.get_by_role('button',name='Delete species A',exact=True).click();page.locator('#validate').click();page.wait_for_function("()=>/unknown|dangling/i.test(document.querySelector('#status').textContent)",timeout=15000)
            page.locator('#undo').click();page.locator('#validate').click();page.locator('#status').get_by_text('Validated',exact=False).wait_for()
            page.get_by_role('button',name='Add channel',exact=True).click();page.locator('#validate').click();page.locator('#status').get_by_text('Validated',exact=False).wait_for();page.wait_for_function("()=>document.querySelectorAll('#network [data-reaction]').length===3",timeout=15000)
            # Run the newly added channel, not only the earlier rate edit.
            previous_id=page.evaluate('()=>run.id');previous_points=page.locator('#plot polyline').first.get_attribute('points')
            page.locator('#run').click();page.wait_for_function("old=>run && run.id!==old && run.meta.status==='succeeded' && !document.querySelector('#run').disabled",arg=previous_id,timeout=60000)
            assert page.locator('#plot polyline').first.get_attribute('points')!=previous_points
            from aetherbio.schema import Project
            from aetherbio.sdk import simulate
            import numpy as np
            expected=simulate(Project.model_validate(page.evaluate('()=>project')));assert expected.status=='succeeded'
            observed=page.request.get(url+'/api/v1/runs/'+page.evaluate('()=>run.id')+'/arrays?start=0&limit=101').json()
            np.testing.assert_array_equal(observed['values'],expected.states)
            # Reopen the same persisted revision and exercise a real stale browser tab.
            page.locator('#save').click();page.locator('#status').get_by_text('Saved immutable revision',exact=False).wait_for();saved=page.evaluate('()=>({id:project.project_id,rev:revision})');other=browser.new_page();other.goto(url);other.locator('#saved').get_by_role('button',name=saved['id'],exact=True).click();other.locator('#status').get_by_text('Validated',exact=False).wait_for();assert other.evaluate('()=>revision')==saved['rev']
            page.get_by_label('Title',exact=True).fill('Revised transfer example');page.get_by_label('Title',exact=True).press('Tab');page.locator('#save').click();page.locator('#status').get_by_text('Saved immutable revision',exact=False).wait_for();assert page.evaluate('()=>revision')!=saved['rev']
            other.get_by_label('Title',exact=True).fill('Stale edit');other.get_by_label('Title',exact=True).press('Tab');other.locator('#save').click();other.locator('#status').get_by_text('stale expected revision',exact=False).wait_for();other.close()
            def choose(name):
                page.get_by_role('button',name=name,exact=True).click();page.locator('#status').get_by_text('Validated',exact=False).wait_for(timeout=30000)
            def run_model():
                old=page.locator('#runlabel').text_content();page.locator('#run').click();page.wait_for_function("old=>document.querySelector('#runlabel').textContent.includes('succeeded') && document.querySelector('#runlabel').textContent!==old && !document.querySelector('#run').disabled",arg=old,timeout=60000)
            def plan_run(plan):
                old=page.evaluate('()=>planId');page.locator('#plan').fill(json.dumps(plan));page.locator('#runplan').click();page.wait_for_function("old=>planId && planId!==old && !document.querySelector('#runplan').disabled && document.querySelector('#status').textContent.includes('succeeded') && document.querySelector('#cases button')",arg=old,timeout=60000)
            choose('stochastic decay');run_model();plan_run({'kind':'replicates','replicates':8,'seed':42});assert page.locator('#cases button').count()==8;assert page.locator('#ensemble polygon').count()>0;capture('stochastic-ensemble')
            # Actual paginated API values and visible table must match a separate SDK run.
            from aetherbio.schema import Project
            from aetherbio.sdk import simulate
            import numpy as np
            expected=simulate(Project.model_validate(page.evaluate('()=>project')));rid=page.evaluate('()=>run.id');values=page.request.get(url+'/api/v1/runs/'+rid+'/arrays?start=20&limit=20').json();np.testing.assert_array_equal(values['values'],expected.states[20:40]);page.locator('#next').click();assert page.locator('#table tr').nth(1).locator('td').nth(1).text_content()==str(int(expected.states[20,0]));page.locator('#prev').click()
            # Fail a bounded, benign decay job, then cancel a real lengthy plan.
            old_run=page.evaluate('()=>run.id');page.get_by_label('event_cap',exact=True).fill('1');page.get_by_label('event_cap',exact=True).press('Tab');page.locator('#run').click();page.wait_for_function("()=>document.querySelector('#status').textContent.includes('event budget exhausted') && !document.querySelector('#run').disabled",timeout=30000);assert page.evaluate('()=>run.id')==old_run
            page.get_by_label('event_cap',exact=True).fill('1000000');page.get_by_label('event_cap',exact=True).press('Tab');page.locator('#plan').fill(json.dumps({'kind':'replicates','replicates':200,'seed':42}));page.locator('#runplan').click();page.locator('#cancel').wait_for();page.wait_for_function("()=>!document.querySelector('#cancel').disabled",timeout=30000);jid=page.evaluate('()=>job.id');page.locator('#cancel').click();page.wait_for_function("()=>document.querySelector('#status').textContent.includes('cancelled') && !document.querySelector('#run').disabled",timeout=30000);terminal=page.request.get(url+'/api/v1/jobs/'+jid).json();assert terminal['status']=='cancelled' and not terminal['plan_available'] and page.evaluate('()=>run.id')==old_run

            choose('boolean clock');assert page.locator('#ensemble polygon').count()==0 and page.locator('#cases button').count()==0;run_model();assert 'period' in page.locator('#diagnostics').text_content();capture('boolean-clock')
            choose('closed compartments');assert page.locator('#plot polyline').count()==0;run_model();assert 'not empirical biological observations' in page.locator('.scope').text_content();capture('compartment-teaching')
            choose('logistic growth');run_model();plan_run({'kind':'sweep','axes':{'parameter:K':[5,10,20],'initial:N':[1,2,3,4]}});assert page.locator('#cases button').count()==12;capture('logistic-sweep')
            page.get_by_role('button',name='Evidence ZIP').click();link=page.get_by_role('link',name='Download NEUTRAL');link.wait_for(timeout=30000);response=page.request.get(url+link.get_attribute('href'));assert response.ok and response.body()[:2]==b'PK';capture('neutral-export')
            if os.environ.get('AETHERBIO_REQUIRE_VIDEO')=='1':
                page.locator('#fps').fill('4');page.locator('#duration').fill('1');page.locator('#animate').click();film=page.get_by_role('link',name='Download verified MP4');film.wait_for(timeout=60000);reply=page.request.get(url+film.get_attribute('href'));assert reply.ok and b'ftyp' in reply.body()[:20];capture('verified-film')
            # P05: actual rendered 256-state/512-channel model; frozen layout,
            # keyboard activation through the production handler, two painted frames.
            from aetherbio.cli import example
            raw=example('reversible-transfer').model_dump(by_alias=True);raw['project_id']='p05-browser-ring';raw['model']['species']=[{'id':f'S{i}','compartment':'well','initial':.1,'unit':'mol/L'} for i in range(256)];raw['model']['reactions']=[{'id':f'R{i}_{d}','reactants':{f'S{i}':1},'products':{f'S{(i+d)%256}':1},'rate':{'kind':'mass_action','k':.1,'unit':'s^-1'}} for i in range(256) for d in (-1,1)]
            page.locator('details').first.locator('summary').click();page.locator('#editor').fill(json.dumps(raw));page.locator('#apply').click();page.wait_for_function("()=>document.querySelectorAll('#network [data-state]').length===256 && document.querySelectorAll('#network [data-reaction]').length===512",timeout=60000)
            import psutil,threading,statistics
            parent=psutil.Process();stop=threading.Event()
            def process_rss():
                total=parent.memory_info().rss
                for child in parent.children(recursive=True):
                    try:total+=child.memory_info().rss
                    except (psutil.NoSuchProcess,psutil.AccessDenied):pass
                return total
            baseline=process_rss();peak=[baseline]
            def watch_rss():
                while not stop.wait(.005):peak[0]=max(peak[0],process_rss())
            watch=threading.Thread(target=watch_rss,daemon=True);watch.start()
            try:
                observed=page.evaluate("""async()=>{const nodes=[...document.querySelectorAll('#network [data-state]')],r=[];for(let i=0;i<32;i++){const g=nodes[i],start=performance.now();g.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',bubbles:true}));await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));if(g.getAttribute('aria-pressed')!=='true')throw Error('selection failed');r.push(performance.now()-start);}return r;}""")
            finally:stop.set();watch.join()
            cold,warmup,*times=observed;peak[0]=max(peak[0],process_rss())
            ordered=sorted(times);index=.95*(len(ordered)-1);p95=ordered[math.floor(index)]+(index%1)*(ordered[math.ceil(index)]-ordered[math.floor(index)])
            print(f'P05 measured browser p95: {p95:.3f} ms (budget 150 ms)',flush=True)
            (path/'P05-browser.json').write_text(json.dumps({'workload':'256 states, 512 channels, frozen layout','browser':browser.version,'cold_selection_ms':cold,'warmup_ms':warmup,'observations_ms':times,'median_ms':statistics.median(times),'range_ms':[min(times),max(times)],'baseline_rss_bytes':baseline,'peak_sampled_process_tree_rss_bytes':peak[0],'p95_ms':p95,'budget_ms':150,'budget_met':p95<150,'method':'keyboard activation through production handler plus two requestAnimationFrame callbacks; first action after model load recorded as cold selection; one warmup, 30 warm observations; linear p95; test+server+browser process tree RSS sampled at 5ms'},indent=2),encoding='utf-8')
            # Build a contact sheet from real rendered screenshots, with revision/run labels.
            from PIL import Image,ImageDraw
            sheet=Image.new('RGB',(960,math.ceil(len(manifest)/2)*350),'white');draw=ImageDraw.Draw(sheet)
            for i,item in enumerate(manifest):
                x=(i%2)*480;y=(i//2)*350
                with Image.open(path/item['file']) as image:
                    image.thumbnail((460,300));sheet.paste(image,(x+10,y+10))
                draw.text((x+10,y+312),item['file'][:60],fill='black');draw.text((x+10,y+327),'rev '+str(item['revision'])[:12]+' | run '+str(item['run_id'])[:12],fill='black')
            sheet.save(path/'contact-sheet.png')
            (path/'manifest.json').write_text(json.dumps({'screenshots':manifest,'requests':requests,'page_errors':errors},indent=2),encoding='utf-8')
            assert not errors,errors;assert all(r.startswith(url) for r in requests),requests;browser.close()
    finally:proc.terminate();proc.wait(timeout=10)
