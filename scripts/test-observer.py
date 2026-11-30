#!/usr/bin/env python3
"""Regression checks for readiness observation, without Kubernetes access."""
import contextlib, copy, importlib.util, io, json, os, subprocess, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
spec=importlib.util.spec_from_file_location('observe',Path(__file__).with_name('observe.py'))
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
SHA='a'*40
class ObservationTests(unittest.TestCase):
    def test_timeout_override_takes_precedence_over_dotenv(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'scripts').mkdir()
            (root/'scripts/lib.sh').write_text((Path(__file__).with_name('lib.sh')).read_text())
            (root/'versions.env').write_text('')
            (root/'.env').write_text('WAIT_TIMEOUT=600\n')
            env=os.environ.copy();env.pop('WAIT_TIMEOUT',None)
            cmd=['bash','-c','source "$1"; printf "%s" "$WAIT_TIMEOUT"','timeout-test',str(root/'scripts/lib.sh')]
            self.assertEqual(subprocess.check_output(cmd,text=True,env=env),'600')
            env['WAIT_TIMEOUT']='300'
            self.assertEqual(subprocess.check_output(cmd,text=True,env=env),'300')
    def test_old_revision_does_not_pass(self):
        rows=[['now','b'*40,'Synced','Healthy',2,2,True],['later',SHA,'Synced','Healthy',2,2,True]]
        with tempfile.TemporaryDirectory() as tmp,patch.object(m,'ROOT',Path(tmp)),patch.object(m,'state',side_effect=[({}, {}, r) for r in rows]) as read,patch.object(m.time,'sleep'),contextlib.redirect_stdout(io.StringIO()):
            m.wait(SHA)
            self.assertEqual(read.call_count,2)
            result=json.loads(next(Path(tmp).rglob('result.json')).read_text())
            self.assertEqual(result['status'],'PASS')
    def test_old_deployment_generation_not_ready(self):
        app={'status':{'sync':{'revision':SHA,'status':'Synced'},'health':{'status':'Healthy'}}}
        dep={'metadata':{'generation':2},'spec':{'replicas':2},'status':{'observedGeneration':1,'updatedReplicas':2,'readyReplicas':2,'availableReplicas':2,'replicas':2}}
        with patch.object(m,'obj',side_effect=[app,dep]):self.assertFalse(m.state()[2][-1])
    def test_disabled_auto_sync_prevents_mutation(self):
        app={'spec':{'syncPolicy':{'automated':{'enabled':False,'selfHeal':True}}}}
        row=['now',SHA,'Synced','Healthy',2,2,True]
        with patch.object(m,'state',return_value=(app,{},row)),patch.object(m,'revision',return_value=SHA),patch.object(m,'k') as api:
            with self.assertRaises(SystemExit):m.self_heal()
            api.assert_not_called()
    def test_failed_capture_is_preserved_and_reported(self):
        def capture(cmd,**kwargs):
            failed='events' in cmd
            return subprocess.CompletedProcess(cmd,1 if failed else 0,stdout='' if failed else 'recorded',stderr='Forbidden' if failed else '')
        with tempfile.TemporaryDirectory() as tmp,patch.object(m,'ROOT',Path(tmp)),patch.object(m.subprocess,'run',side_effect=capture),patch.object(m,'revision',return_value=SHA),contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(SystemExit):m.snapshot('T06')
            meta=json.loads(next(Path(tmp).rglob('metadata.json')).read_text())
            self.assertEqual(meta['capture_status'],'PARTIAL')
            self.assertEqual(meta['failed_captures'],['events.txt'])
            self.assertIn('Forbidden',next(Path(tmp).rglob('events.txt')).read_text())
            self.assertTrue(next(Path(tmp).rglob('deployment-images.tsv')).exists())
    def test_complete_capture_records_images_and_service_accounts(self):
        with tempfile.TemporaryDirectory() as tmp,patch.object(m,'ROOT',Path(tmp)),patch.object(m.subprocess,'run',return_value=subprocess.CompletedProcess([],0,'recorded','')) as run,patch.object(m,'revision',return_value=SHA),contextlib.redirect_stdout(io.StringIO()):
            m.snapshot('T04')
            meta=json.loads(next(Path(tmp).rglob('metadata.json')).read_text())
            self.assertEqual(meta['capture_status'],'COMPLETE')
            self.assertEqual(meta['failed_captures'],[])
            self.assertTrue(any('deployments,pods,services,serviceaccounts' in c.args[0] for c in run.call_args_list))
if __name__=='__main__':unittest.main()
