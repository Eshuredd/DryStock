import claims from './evidence/claims.json';
import benchmark from './evidence/local-benchmark.json';
import initialization from './evidence/local-initialization.json';
import live from './evidence/live-functional-results.json';
import ledger from './evidence/live-request-ledger.json';

export const FILM = {width:1920,height:1080,fps:30,frames:5250};
export const SCENES = [
  {id:'YardProblem',title:'A plan before the rain',start:0,end:450,scope:'FICTIONAL YARD / PRODUCT ILLUSTRATION'},
  {id:'OfficialReview',title:'Review the whole workflow',start:450,end:1050,scope:'OFFICIAL SKILL / REVIEW COVERAGE'},
  {id:'PersistenceSplit',title:'Separate what changes',start:1050,end:1950,scope:'SAME TABLE / ARCHITECTURE ILLUSTRATION'},
  {id:'ModeledImpact',title:'Less repeated write work',start:1950,end:3150,scope:'LOCAL MODELED CAPACITY'},
  {id:'RecoveryAndTests',title:'Recover, then verify',start:3150,end:3900,scope:'LOCAL TIMING / PYTHON 3.12'},
  {id:'LiveProof',title:'From release to proof',start:3900,end:4950,scope:'SAVED LIVE AWS EVIDENCE / ONE WORKFLOW'},
  {id:'Close',title:'Deployed. Validated. Frozen.',start:4950,end:5250,scope:'FINAL HACKATHON RELEASE'},
] as const;
export const C={cream:'#f6f7f2',paper:'#ffffff',ink:'#21352b',muted:'#52644f',green:'#276746',light:'#e4eddf',line:'#dce4d7',amber:'#a66b28',amberLight:'#f5ead8',dark:'#102d22',mint:'#c6e1b7'};
const sample=benchmark.matrix.find(r=>r.scenario==='sample' && r.synthetic_padding_bytes===0)!;
const small=benchmark.matrix.find(r=>r.scenario==='small-custom' && r.synthetic_padding_bytes===0)!;
const before=initialization.summary['before-candidate'];
const after=initialization.summary['after-candidate'];
// Every engineering number shown by scenes comes from this one evidence binding.
export const M={
  reviewed:claims.reviewed_best_practices,findings:claims.consolidated_findings,
  wuBefore:sample.baseline_modeled_wu,wuAfter:sample.candidate_modeled_wu,reduction:claims.local_sample_workflow_modeled_wu_reduction_percent,
  getBefore:claims.local_generated_state_get_modeled_write_units_before,getAfter:claims.local_generated_state_get_modeled_write_units_after,
  getReduction:claims.local_generated_state_get_modeled_write_reduction_percent,getReadBefore:claims.local_generated_state_get_modeled_read_units_before,getReadAfter:claims.local_generated_state_get_modeled_read_units_after,
  callsBefore:sample.baseline_storage_calls,callsAfter:sample.candidate_storage_calls,
  latencyBefore:sample.baseline_local_median_ms,latencyAfter:sample.candidate_local_median_ms,
  latencyIncrease:100*(sample.candidate_local_median_ms/sample.baseline_local_median_ms-1),
  smallReadBefore:small.baseline_modeled_ru,smallReadAfter:small.candidate_modeled_ru,smallReadIncrease:small.modeled_ru_change_percent,
  workflows:claims.local_successful_workflows,requests:claims.local_successful_handler_requests,cohorts:benchmark.cohorts,workflowRequests:benchmark.workflow_requests,
  initBefore:before.import_ms.median,initAfter:after.import_ms.median,initReduction:claims.local_candidate_module_init_reduction_percent,
  firstBefore:before.first_compute_ms.median,firstAfter:after.first_compute_ms.median,
  backend:claims.backend_tests_passed_per_corrected_image,skips:claims.backend_existing_skips_per_image,frontend:claims.frontend_tests_passed,
  health:live.health_http_status,apiSeconds:live.first_approved_computation_api_elapsed_ms/1000,solverSeconds:live.reported_solver_seconds,
  preserved:live.resource_identities_preserved,phaseRequests:live.phase_requests,phaseSessions:live.phase_sessions,phaseComputations:live.phase_computations,
  errors:live.phase_observed_http_errors,throttles:live.phase_observed_http_throttles,
};
export const METRIC_SOURCES={claims:'public-evidence/claims.json',capacity:'public-evidence/local-benchmark.json',initialization:'public-evidence/local-initialization.json',live:'public-evidence/live-functional-results.json',ledger:'public-evidence/live-request-ledger.json'};
export const EVENTS=[
  ['Health','final-candidate-health'],['Generate','final-v2-first-generate'],['Approve','final-v2-approve'],
  ['Complete task','final-v2-complete'],['Reconcile history','final-v2-completed-history'],['Legacy isolation','final-legacy-isolation-history'],
].map(([title,label])=>({title,...ledger.requests.find(r=>r.label===label)!}));
export const FONT='"Segoe UI", Arial, sans-serif';
export const ANIM={reveal:24,transition:12};
export const format=(n:number,digits=0)=>n.toLocaleString('en-US',{minimumFractionDigits:digits,maximumFractionDigits:digits});
