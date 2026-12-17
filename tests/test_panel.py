import unittest, sys, json, base64
from pathlib import Path
import pandas as pd
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from panel import generate, build_panel, validate, analyse, DATA, OUT, ROOT

class PanelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=generate()
        cls.p=build_panel(cls.d)
        cls.m,cls.a=analyse(cls.p)

    def test_quotas(self):
        for c,n in [('Household',1500),('Vendor',600),('Intermediary',60)]:
            self.assertEqual(self.p[self.p.cohort==c].groupby('wave').size().tolist(),[n]*3)
        self.assertEqual(len(self.m),27)
        self.assertEqual(len(self.a),18)

    def test_corruptions_rejected(self):
        for k,v in [('veg_days',8),('person_id','bad'),('market',23),('sales_kes',2),('design_w',0)]:
            bad=self.d.copy()
            bad.loc[0,k]=v
            with self.assertRaises(ValueError):validate(bad)
        bad=self.d.copy()
        bad.loc[bad.replacement.eq(1),'replaces']=''
        with self.assertRaises(ValueError):validate(bad)
        with self.assertRaises(ValueError):validate(pd.concat([self.d.iloc[:-1],self.d.iloc[:1]]))

    def test_replacement_invariance(self):
        altered=self.d.copy()
        altered.loc[(altered.replacement==1)&(altered.cohort=='Vendor'),'sales_kes']=9999999
        other,_=analyse(build_panel(altered))
        np.testing.assert_allclose(self.m.change,other.change)
        np.testing.assert_allclose(self.m.adjusted,other.adjusted)
        self.assertGreater(abs(other.all_mean-self.m.all_mean).max(),1000)

    def test_weights_recover_cells(self):
        cells=self.p.groupby(['cohort','wave','area','low_base'])
        np.testing.assert_allclose(cells.ipw.sum(),cells.design_w.sum())
        self.assertTrue((self.p.loc[self.p.replacement==1,'ipw']==0).all())

    def test_returning_and_matched(self):
        sets=[set(self.d[self.d.wave==w].person_id) for w in range(3)]
        self.assertEqual(len((sets[0]-sets[1])&sets[2]),self.p.returned.sum())
        self.assertEqual(len(sets[0]&sets[2]),1791)
        np.testing.assert_allclose(self.m.change,self.m.paired_now-self.m.paired_base,atol=1e-8)

    def test_stata_export(self):
        a=pd.read_stata(DATA/'panel.dta')
        pd.testing.assert_frame_equal(a,self.p,check_dtype=False)

    def test_powerbi_snapshot(self):
        model=json.loads((ROOT/'powerbi/Vegetables.SemanticModel/model.bim').read_text())
        tab=model['model']['tables'][0]
        encoded=tab['partitions'][0]['source']['expression'][1].split('"')[1]
        self.assertEqual(base64.b64decode(encoded),(OUT/'indicators.csv').read_bytes())
        names={m['name'] for m in tab['measures']}
        self.assertEqual(len(names),33)
        pages=ROOT/'powerbi/Vegetables.Report/definition/pages'
        order=json.loads((pages/'pages.json').read_text())['pageOrder']
        self.assertEqual(len(set(order)),3)
        bound=set()
        for page in order:
            spec=json.loads((pages/page/'page.json').read_text())
            views=[json.loads(p.read_text()) for p in (pages/page).rglob('visual.json')]
            self.assertEqual(len(views),15)
            targets,boxes,cards,sources=[],[],set(),set()
            for view in views:
                pos=view['position']
                x,y=pos['x'],pos['y']
                right,bottom=x+pos['width'],y+pos['height']
                self.assertTrue(0<=x<right<=spec['width'] and 0<=y<bottom<=spec['height'])
                for a,b,c,d in boxes:
                    self.assertTrue(right<=a or bottom<=b or c<=x or d<=y,view['name'])
                boxes.append((x,y,right,bottom))
                visual=view['visual']
                kind=visual['visualType']
                if kind=='actionButton':
                    link=visual['visualContainerObjects']['visualLink'][0]['properties']
                    self.assertEqual(link['type']['expr']['Literal']['Value'],"'PageNavigation'")
                    targets.append(link['navigationSection']['expr']['Literal']['Value'].strip("'"))
                    destination=json.loads((pages/targets[-1]/'page.json').read_text())['displayName']
                    for key in ('text','fill','icon','outline'):
                        entries=visual['objects'][key]
                        base,=[e['properties'] for e in entries if 'selector' not in e]
                        self.assertEqual(base['show']['expr']['Literal']['Value'],
                                         'true' if key in ('text','fill') else 'false')
                        if key=='text':
                            for entry in entries:
                                label=entry['properties']['text']['expr']['Literal']['Value']
                                self.assertEqual(label,repr(destination))
                    continue
                if kind=='textbox':
                    continue
                if kind=='card':
                    cards.add(view['name'])
                    f=view['filterConfig']['filters'][0]
                    self.assertEqual(f['field']['Column']['Property'],'wave')
                    condition=f['filter']['Where'][0]['Condition']['In']
                    self.assertEqual(condition['Values'],[[{'Literal':{'Value':'2L'}}]])
                else:
                    sources.add(view['name'])
                for role in visual['query']['queryState'].values():
                    for proj in role['projections']:
                        if 'Measure' in proj['field']:
                            bound.add(proj['field']['Measure']['Property'])
            self.assertCountEqual(targets,order)
            self.assertEqual((len(cards),len(sources)),(4,5))
            self.assertEqual({(i['source'],i['target']) for i in spec['visualInteractions']
                              if i['type']=='NoFilter'}, {(s,c) for s in sources for c in cards})
        self.assertEqual(bound,names)

if __name__=='__main__': unittest.main()
