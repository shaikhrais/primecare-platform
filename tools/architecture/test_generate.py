"""Dependency map partition regressions: every direct edge remains visible."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import generate

class ProjectMapsTest(unittest.TestCase):
    def test_partition_preserves_order_and_evidence(self):
        for total, pages_expected in ((0,1),(12,1),(13,2),(73,7)):
            with self.subTest(total=total), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                manifest = root/'pubspec.yaml'
                manifest.write_text('name: root\n')
                dep_names = [f'package_{i}' for i in range(total)]
                names = {d: {'manifest': 'pubspec.yaml'} for d in dep_names}
                project = {'root':'packages/root','name':'root','group':'packages',
                           'runtime':'Dart / Flutter','manifest':'pubspec.yaml',
                           'local_dependencies':dep_names}
                out = root/'generated'
                with patch.object(generate, 'ROOT',root),patch.object(generate,'OUT',out):
                    pages = generate.project_maps(project,names)
                self.assertEqual(len(pages),pages_expected)
                self.assertEqual(pages[0]['slug'],'packages-root')
                self.assertEqual(len({p['href'] for p in pages}),len(pages))
                seen = []
                for i,page in enumerate(pages,1):
                    spec = json.loads((out/page['slug']/'candidate.json').read_text())
                    nodes = spec['components']; edges = spec['connections']
                    self.assertEqual(nodes[0]['label'],'root')
                    self.assertLessEqual(len(edges),12)
                    self.assertEqual(len(edges),len(nodes)-1)
                    self.assertEqual([e['to'] for e in edges],[n['id'] for n in nodes[1:]])
                    self.assertTrue(all(e['from']=='project' for e in edges))
                    self.assertTrue(all(n['sources'][0]['path']=='pubspec.yaml' for n in nodes))
                    if pages_expected>1:
                        self.assertIn(f'part {i} of {pages_expected}',page['title'])
                    seen.extend(n['label'] for n in nodes[1:])
                self.assertEqual(seen,dep_names)

    def test_colocated_dart_node_manifest_and_path_dependencies(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            for name in ('source','target'):
                folder=root/'packages'/name
                folder.mkdir(parents=True)
                deps='dependencies:\n  dart_target:\n    path: ../target\n' if name=='source' else ''
                (folder/'pubspec.yaml').write_text(f'name: dart_{name}\n'+deps)
                (folder/'package.json').write_text(json.dumps({'name':f'@node/{name}','dependencies':{'@node/target':'workspace:*'} if name=='source' else {}}))
            with patch.object(generate,'ROOT',root), patch.object(generate,'OUT',root/'generated'):
                projects,names=generate.project_inventory()
                generate.assign_project_map_slugs(projects)
                maps=[m for project in projects for m in generate.project_maps(project,names)]
                self.assertEqual(names['dart_source']['local_dependencies'],['dart_target'])
                self.assertEqual(names['@node/source']['local_dependencies'],['@node/target'])
                self.assertEqual(names['@node/source']['map_slug'],'packages-source')
                self.assertEqual(names['dart_source']['map_slug'],'packages-source-dart')
                self.assertEqual(len({m['slug'] for m in maps}),4)
                for project in projects:
                    doc=json.loads((generate.OUT/project['map_slug']/'candidate.json').read_text())
                    self.assertEqual(doc['components'][0]['sources'][0]['path'],project['manifest'])

if __name__ == '__main__': unittest.main()
