// Fast test-input til Sandkassen: falske dashboard-data + en falsk window.claude.
// Bruges af dashboard-test.js. Ingen rigtige data, intet sendes nogen steder.
const data = {
  virksomheder: [
    { id: 'personlig-assistent', navn: 'Personlig assistent', beskrivelse: 'Mailsortering', raekkefoelge: 1 },
    { id: 'ai-radar', navn: 'AI-radar', beskrivelse: 'Ugentligt AI-nyhedsbrev', raekkefoelge: 2 },
    { id: 'vielsesguiden', navn: 'Vielsesguiden', beskrivelse: 'Vielse i DK', raekkefoelge: 3 },
    { id: 'jobsoegning', navn: 'Jobsøgning', raekkefoelge: 4 }
  ],
  agenter: [
    { id: 'agent-boss', navn: 'Agent Boss', virksomhed: null, status: 'klar', model: 'auto', nu: 'Næste runde kl. 6:00', skills: ['boss-styring', 'boss-modelvalg', 'boss-runde'] },
    { id: 'sandkasse', navn: 'Sandkasse Mode', virksomhed: 'boss', status: 'klar', model: 'opus' },
    { id: 'overvaagning', navn: 'Overvågning', virksomhed: 'boss', status: 'klar' },
    { id: 'ea-1-mailsortering', navn: 'Mailsortering (EA-1)', virksomhed: 'personlig-assistent', status: 'pause', model: 'haiku', modelLaas: 'haiku', skills: ['mailagent-grundregler', 'mailsortering'] },
    { id: 'ar-1', navn: 'AI-radar (AR-1)', virksomhed: 'ai-radar', status: 'arbejder', sidstAktiv: Date.now(), model: 'sonnet', nu: 'Researcher', skills: ['news-researcher-v2', 'ai-radar-redaktion'] },
    { id: 'vg-juridisk', navn: 'Juridisk rådgiver', virksomhed: 'vielsesguiden', status: 'klar', model: 'opus', skills: ['aegteskab-raadgivning'] }
  ],
  log: [{ id: 'l1', tid: '2026-12-14T20:50:00Z', agent: 'agent-boss', niveau: 'info', tekst: 'Testlinje' }],
  forslag: [{ id: 'f1', status: 'afventer', titel: 'Testforslag', agent: 'ar-1', tid: '2026-12-14T20:00:00Z' }],
  evalueringer: [], sandkasse: [],
  beskeder: [
    { id: 'b0', til: 'ar-1', tilType: 'agent', tilNavn: 'AI-radar (AR-1)', tekst: 'Hvad skete der i sidste uge?', tid: '2026-12-14T19:00:00Z', status: 'svaret', svar: 'Tre store nyheder.', svarTid: '2026-12-14T19:03:00Z' },
    { id: 'b1', til: 'ar-1', tilType: 'agent', tilNavn: 'AI-radar (AR-1)', tekst: 'Find de 3 vigtigste nyheder i dag', tid: '2026-12-14T20:40:00Z', status: 'arbejder', nu: 'Læser kilder' },
    { id: 'b2', til: 'vielsesguiden', tilType: 'virksomhed', tilNavn: 'Vielsesguiden', tekst: 'Hvilke papirer mangler vi?', tid: '2026-12-14T20:45:00Z', status: 'fejl', fejl: 'Testfejl' }
  ]
};
// Faste testtilfælde: modtager med samtale, virksomhed, og agent uden samtale.
const cases = [
  { navn: 'agent med samtale', pick: 'agent:ar-1' },
  { navn: 'virksomhed', pick: 'virksomhed:vielsesguiden', open: '[data-co-open="ai-radar"]' },
  { navn: 'agent uden samtale', pick: 'agent:vg-juridisk' }
];
const stub = `window.claude={use:async(n)=>{if(n!=='db')throw new Error('no');const D=${JSON.stringify(data)};
function q(c){const o={orderBy:()=>o,limit:()=>o,where:()=>o,onSnapshot:(f)=>{const docs=(D[c]||[]).map(d=>({id:d.id,data:()=>d}));setTimeout(()=>f({docs,forEach:x=>docs.forEach(x),size:docs.length,empty:!docs.length}),50);return()=>{}},get:async()=>({docs:(D[c]||[]).map(d=>({id:d.id,data:()=>d}))})};return o}
return {collection:q,doc:()=>({update:async()=>{},set:async()=>{},get:async()=>({exists:false,data:()=>null})})}}};`;
module.exports = { data, cases, stub };
