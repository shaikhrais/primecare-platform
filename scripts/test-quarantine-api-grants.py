import importlib.util,json,sqlite3,unittest
from pathlib import Path
spec=importlib.util.spec_from_file_location('quarantine',Path(__file__).with_name('quarantine-api-grants.py'))
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

class QuarantineTest(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:');self.db.row_factory=sqlite3.Row
        self.db.executescript('''
        create table roles(id integer primary key);insert into roles values(1);
        create table runtime_artifacts(id integer primary key);insert into runtime_artifacts values(1);
        create table api_endpoints(id integer primary key,endpoint_code text,http_method text,route_path text,permission_key text);
        insert into api_endpoints values(1,'actual','GET','/actual','explicit');
        insert into api_endpoints values(3,'same','GET','/same','explicit');
        create table api_endpoint_registry(id integer primary key,api_id integer,endpoint_code text,method text,endpoint_path text);
        insert into api_endpoint_registry values(1,100,'other','GET','/other');
        insert into api_endpoint_registry values(2,101,'missing','GET','/missing');
        insert into api_endpoint_registry values(3,102,'same','GET','/same');
        create table api_permissions(id integer primary key autoincrement,api_id integer not null,role_id integer not null,runtime_artifact_id integer,permission_key text not null,can_access integer default 1,created_at text default current_timestamp,
        foreign key(api_id) references api_endpoints(id) on delete cascade,
        foreign key(role_id) references roles(id) on delete cascade,
        foreign key(runtime_artifact_id) references runtime_artifacts(id) on delete set null,unique(api_id,role_id));
        insert into api_permissions values(11,1,1,1,'api_permission_other',1,'exact timestamp');
        insert into api_permissions values(12,2,1,null,'api_permission_missing',1,null);
        insert into api_permissions values(13,3,1,1,'api_permission_same',1,'keep');
        ''')
    def tearDown(self):self.db.close()
    def plan(self):return m.preflight(self.db)[0]
    def test_exact_preservation_and_idempotency(self):
        original=[dict(r) for r in self.db.execute('select * from api_permissions where id in (11,12) order by id')]
        schema=m.validate_schema(self.db);p=self.plan();self.assertEqual(p['candidateRows'],2)
        result=m.apply(self.db,p['planDigest']);self.assertEqual(result['quarantinedRows'],2)
        stored=[json.loads(r[0]) for r in self.db.execute('select source_json from api_permission_quarantine order by source_id')]
        self.assertEqual(stored,original);self.assertEqual(m.validate_schema(self.db),schema)
        self.assertEqual(self.db.execute('select id from api_permissions').fetchone()[0],13)
        self.assertEqual(m.apply(self.db,p['planDigest'])['quarantinedRows'],0)
        self.assertEqual(self.db.execute('pragma foreign_keys').fetchone()[0],1)
        self.assertEqual(list(self.db.execute('pragma foreign_key_check')),[])
    def test_rollback_preserves_every_row_and_no_quarantine_table(self):
        p=self.plan()
        with self.assertRaisesRegex(RuntimeError,'Injected'):m.apply(self.db,p['planDigest'],fail_after=1)
        self.assertEqual(self.db.execute('select count(*) from api_permissions').fetchone()[0],3)
        self.assertIsNone(self.db.execute("select name from sqlite_master where name='api_permission_quarantine'").fetchone())
    def test_stale_plan_rejected(self):
        p=self.plan();self.db.execute("update api_permissions set can_access=0 where id=11");self.db.commit()
        with self.assertRaisesRegex(ValueError,'changed'):m.apply(self.db,p['planDigest'])
        self.assertEqual(self.db.execute('select count(*) from api_permissions').fetchone()[0],3)
    def test_unknown_key_origin_not_deleted(self):
        self.db.execute("update api_permissions set permission_key='unreviewed' where id=11");self.db.commit()
        p=self.plan();self.assertEqual(p['candidateRows'],1);m.apply(self.db,p['planDigest'])
        self.assertEqual(self.db.execute('select permission_key from api_permissions where id=11').fetchone()[0],'unreviewed')
    def test_incoming_fk_denied(self):
        self.db.execute('create table dependent(grant_id references api_permissions(id))')
        with self.assertRaisesRegex(ValueError,'Incoming'):self.plan()
    def test_unreviewed_trigger_denied(self):
        self.db.execute('create trigger keep_grants before delete on api_permissions begin select 1; end')
        with self.assertRaisesRegex(ValueError,'triggers'):self.plan()
    def test_changed_state_after_apply_not_accepted_as_idempotent(self):
        p=self.plan();m.apply(self.db,p['planDigest'])
        self.db.execute('update api_permissions set can_access=0');self.db.commit()
        with self.assertRaisesRegex(ValueError,'state changed'):m.apply(self.db,p['planDigest'])
    def test_runtime_consumer_gate(self):
        import tempfile
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);(root/'services').mkdir();(root/'services'/'runtime.dart').write_text('SELECT * FROM api_permissions')
            with self.assertRaisesRegex(ValueError,'Runtime consumers'):m.consumer_preflight(root)

    def test_exact_production_reader_review_and_source_drift(self):
        import tempfile,json,hashlib
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);relative='cloudflare/workers/src/business-tasks/endpoint-policy.ts'
            source=root/relative;source.parent.mkdir(parents=True);source.write_text('api_permissions production reader')
            review=root/'docs/business/evidence/communication-runtime-reader-review.json';review.parent.mkdir(parents=True)
            review.write_text(json.dumps({relative:{'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'authority':'pinned-production-postgresql','historicalCatalogAccess':False}}))
            self.assertEqual(m.consumer_preflight(root)['runtimeReferences'],[relative])
            source.write_text(source.read_text()+' changed')
            with self.assertRaisesRegex(ValueError,'Runtime consumers'):m.consumer_preflight(root)

    def test_preference_reader_exact_review_and_drift(self):
        import tempfile
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);repository=Path(__file__).resolve().parents[1]
            relative='cloudflare/workers/src/account-preferences.ts'
            source=root/relative;source.parent.mkdir(parents=True);source.write_bytes((repository/relative).read_bytes())
            review=root/'docs/business/evidence/communication-runtime-reader-review.json';review.parent.mkdir(parents=True)
            review.write_bytes((repository/'docs/business/evidence/communication-runtime-reader-review.json').read_bytes())
            self.assertEqual(m.consumer_preflight(root)['runtimeReferences'],[relative])
            source.write_text(source.read_text()+'\n// unreviewed drift')
            with self.assertRaisesRegex(ValueError,'Runtime consumers'):m.consumer_preflight(root)

class ProductionConsumerReviewTest(unittest.TestCase):
    def test_help_clock_revision_keeps_original_inspection_and_no_activation(self):
        import hashlib
        root=Path(__file__).resolve().parents[1]
        relative='packages/shared/src/help-reader/service.ts'
        entry=json.loads((root/'docs/business/evidence/communication-runtime-reader-review.json').read_text())[relative]['previousReview']
        self.assertEqual(entry['sha256'],'b546807b5cb7294c759a384d9201780688291ca4fbb1d8f938ad75753f3f4865')
        self.assertEqual(entry['reviewedRevision'],'c635640f1f46e4e547cac666e887004bf481a6ce')
        previous=entry['previousReview']
        self.assertEqual(previous['sha256'],'7243e10be98703dcf90fac847f5c993934635075fb886f5600b409e1cbbbbd73')
        self.assertEqual(previous['reviewScope'],entry['reviewScope'])
        for reviewed in (previous,entry):
            self.assertIs(reviewed['historicalCatalogAccess'],False)
            self.assertIs(reviewed['activation'],False)
            self.assertEqual(reviewed['authority'],'pinned-production-postgresql')
            self.assertEqual(reviewed['reviewType'],'source-inspection')
            self.assertEqual(reviewed['independentAcceptance'],'pending')

    def test_help_structural_runtime_revision_preserves_full_prior_inspection(self):
        import hashlib
        root=Path(__file__).resolve().parents[1]
        relative='packages/shared/src/help-reader/service.ts'
        entry=json.loads((root/'docs/business/evidence/communication-runtime-reader-review.json').read_text())[relative]
        self.assertEqual(entry['sha256'],hashlib.sha256((root/relative).read_bytes()).hexdigest())
        self.assertEqual(entry['reviewedSourceBase'],'9ca6b069dfd5805f5db097e7fcba706aae594f9c')
        previous_bytes=json.dumps(entry['previousReview'],sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
        self.assertEqual(hashlib.sha256(previous_bytes).hexdigest(),'0d2b83e24b13377a27dc7c0ace1811df2895edfd26eeaeab92f20541954130af')
        self.assertIs(entry['structuralValidationOnly'],True)
        self.assertIs(entry['historicalCatalogAccess'],False)
        self.assertIs(entry['activation'],False)
        self.assertEqual(entry['authority'],'pinned-production-postgresql')
        self.assertEqual(entry['reviewType'],'source-inspection')
        self.assertEqual(entry['independentAcceptance'],'pending')

    def test_ems_source_admission_does_not_grant_or_activate(self):
        import hashlib
        root=Path(__file__).resolve().parents[1]
        relative='cloudflare/workers/src/code-admin-ems-policy.ts'
        entry=json.loads((root/'docs/business/evidence/communication-runtime-reader-review.json').read_text())[relative]
        self.assertEqual(entry['sha256'],hashlib.sha256((root/relative).read_bytes()).hexdigest())
        self.assertEqual(entry['authority'],'pinned-production-postgresql')
        self.assertIs(entry['historicalCatalogAccess'],False)
        self.assertIs(entry['activation'],False)
        self.assertEqual(entry['independentAcceptance'],'pending')
        self.assertEqual(entry['reviewType'],'source-inspection')
        contract=json.loads((root/'packages/shared/src/endpoint-management/contract.json').read_text())
        self.assertEqual(contract['status'],'candidate-unregistered')
        self.assertEqual(contract['role'],'code_admin')
        self.assertEqual(len(contract['operations']),6)
        self.assertTrue(all(operation['method']=='GET' for operation in contract['operations']))
        pin=json.loads((root/'tools/governance-production/production-pin.json').read_text())
        self.assertIs(pin['readOnly'],True)
        self.assertIs(pin['sqliteFallback'],False)

    # Explicit test inventory: do not derive from the implementation allowlist.
    reviewed_paths = (
        'packages/shared/src/help-reader/service.ts',
        'cloudflare/workers/src/business-tasks/endpoint-policy.ts',
        'cloudflare/workers/src/vapi-administration-policy.ts',
        'cloudflare/workers/src/code-admin-ems-policy.ts',
        'cloudflare/workers/src/look/access.ts',
        'packages/database/migrations/20261025_internal_call_context.sql',
        'packages/database/migrations/20261025_internal_call_permission_indexes.sql',
        'packages/shared/src/communications/internal-call-context-query.mjs',
    )

    def test_each_reviewed_source_and_fail_closed_mutations(self):
        import tempfile, copy
        repository=Path(__file__).resolve().parents[1]
        reviews=json.loads((repository/'docs/business/evidence/communication-runtime-reader-review.json').read_text())
        for relative in self.reviewed_paths:
            with self.subTest(path=relative), tempfile.TemporaryDirectory() as directory:
                root=Path(directory);source=root/relative
                source.parent.mkdir(parents=True);original=(repository/relative).read_bytes();source.write_bytes(original)
                review=root/'docs/business/evidence/communication-runtime-reader-review.json';review.parent.mkdir(parents=True)
                entry=reviews[relative]
                review.write_text(json.dumps({relative:entry}))
                self.assertEqual(m.consumer_preflight(root)['runtimeReferences'],[relative])
                source.write_bytes(original+b'\n// unreviewed source drift')
                with self.assertRaisesRegex(ValueError,'Runtime consumers'):m.consumer_preflight(root)
                source.write_bytes(original)
                mutations=[{}, {relative:{}}]
                for field,values in (
                    ('sha256',['0'*64,None]),
                    ('authority',['historical-sqlite','other-production-postgresql',None]),
                    ('historicalCatalogAccess',[True,0,'false',None]),
                ):
                    for value in values:
                        changed=copy.deepcopy(entry);changed[field]=value;mutations.append({relative:changed})
                    changed=copy.deepcopy(entry);del changed[field];mutations.append({relative:changed})
                for changed in mutations:
                    with self.subTest(review=changed):
                        review.write_text(json.dumps(changed))
                        with self.assertRaisesRegex(ValueError,'Runtime consumers'):m.consumer_preflight(root)
                review.unlink()
                with self.assertRaisesRegex(ValueError,'Runtime consumers'):m.consumer_preflight(root)

    def test_manifest_alone_cannot_allow_unknown_sources(self):
        import tempfile, hashlib
        for area in ('cloudflare','services','packages','apps'):
            for suffix in ('.py','.ts','.dart','.js','.mjs','.sql'):
                with self.subTest(area=area,suffix=suffix), tempfile.TemporaryDirectory() as directory:
                    root=Path(directory);relative=area+'/unknown'+suffix;source=root/relative
                    source.parent.mkdir(parents=True);source.write_text('api_permissions')
                    review=root/'docs/business/evidence/communication-runtime-reader-review.json';review.parent.mkdir(parents=True)
                    review.write_text(json.dumps({relative:{'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
                        'authority':'pinned-production-postgresql','historicalCatalogAccess':False}}))
                    with self.assertRaisesRegex(ValueError,'Runtime consumers'):m.consumer_preflight(root)

    def test_repository_consumer_inventory_is_exact(self):
        root=Path(__file__).resolve().parents[1]
        self.assertEqual(set(m.consumer_preflight(root)['runtimeReferences']),
                         set(self.reviewed_paths)|{'cloudflare/workers/src/account-preferences.ts'})

if __name__=='__main__':unittest.main()
