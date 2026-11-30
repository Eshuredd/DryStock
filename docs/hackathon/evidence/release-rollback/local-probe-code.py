import time,json,sys,resource
start=time.perf_counter(); cpu=time.process_time()
import app.cloud_handler as h
elapsed=(time.perf_counter()-start)*1000; cpu_ms=(time.process_time()-cpu)*1000
t=time.perf_counter()
response=h.handler({'requestContext':{'http':{'method':'GET'}},'rawPath':'/api/health'},None)
print(json.dumps({'import_ms':elapsed,'import_cpu_ms':cpu_ms,'handler_ms':(time.perf_counter()-t)*1000,
 'health_status':response['statusCode'],'store_uninitialized':h._store is None,
 'cp_model_imported':'ortools.sat.python.cp_model' in sys.modules,
 'pandas_imported':'pandas' in sys.modules,'numpy_imported':'numpy' in sys.modules,
 'python':sys.version.split()[0],'max_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}))
