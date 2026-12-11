import fs from 'node:fs';
import { extractIntake } from '../apps/web/src/intake/extractor.ts';

const cases = JSON.parse(fs.readFileSync(new URL('./cases.json', import.meta.url), 'utf8')).patient;
const rows = cases.map(c => {
  try {
    const result = extractIntake(c.text, '2026-12-10');
    const actual = result.symptoms.map(x => [x.name, x.status]);
    const checks = c.expected.map(([name, status]) => ({
      name, status, pass: actual.some(([n, s]) => n === name && s === status)
    }));
    return { id:c.id, text:c.text, expected:c.expected, actual, checks,
      extra:actual.filter(([n,s]) => !c.expected.some(([en,es]) => en === n && es === s)),
      others:result.others_symptoms, not_had:result.not_had,
      unrecognized:result.unrecognized_fragments };
  } catch(e) { return { id:c.id, text:c.text, expected:c.expected, error:String(e), checks:[], extra:[] }; }
});
const total = rows.reduce((n,r) => n+r.checks.length,0);
const hits = rows.reduce((n,r) => n+r.checks.filter(x=>x.pass).length,0);
const out = {source:'minu2246/MedMap main 9df6ca671907b6d279522cd3d1c8ab18735b18a5',
  cases:rows.length, required_hits:hits, required_total:total, rows};
fs.writeFileSync(new URL('./patient_results.json', import.meta.url), JSON.stringify(out,null,2));
console.log('required symptom/status matches',hits,'/',total,'extra output',rows.reduce((n,r)=>n+r.extra.length,0));

