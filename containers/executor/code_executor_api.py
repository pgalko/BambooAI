from flask import Flask, request, jsonify, send_file, send_from_directory
import io
import os
import sys
import traceback
import matplotlib
import json
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import base64
import ctypes
from contextlib import redirect_stdout
import pyarrow as pa
import pyarrow.parquet as pq
import zlib
import threading
import queue
from threading import Lock
from collections import Counter, OrderedDict
from datetime import datetime
import pandas as pd
import numpy as np
import tempfile
import csv
import sweatstack as ss

# Intervals imports
import requests
from fitparse import FitFile
import gzip
from concurrent.futures import ThreadPoolExecutor, as_completed, ProcessPoolExecutor
import uuid
import re
import hashlib
import shutil
from datetime import datetime, timedelta, timezone
from intervals_store import Store, stores_under, RETENTION_DAYS as STORE_RETENTION_DAYS   # the Intervals.icu store (2026-10-15)
from intervals_store import athlete_rel, athlete_record, remember_athlete, adopt_mark_folder, athlete_folders, views_rel, adopt_views, VIEWS_DIR   # the athlete's folder (2026-10-29)
from intervals_store import cache_tree, forget as forget_store, prune_views, absorb_mark_folders, update_record, SOURCES as STORE_SOURCES, APP_FOLDERS as STORE_APP_FOLDERS   # the tree, forgetting, the views' age (step 3)
from intervals_store import purge_earlier_loads, record_covered   # earlier loads deleted at start; the window each dataset's loads covered (2026-10-29, the dialog redesigned)

# Set the number of CPU cores for pyarrow
pa.set_cpu_count(3)

intervals_jobs = {}

EXECUTOR_BUILD = '2026-12-30 v81 (a step that raises returns what it had printed up to then, beside its error - the kernel read the output only of a step that ended without error; /cache/export hands the main table back as parquet, or a file beside it as its bytes - one read-only route, for the lock of training mode, since v80; the size the cache gives a frame is its arrays and each object once, from a sample of its rows - no row by row count at every put, since v79;  the kernel saves a large state in half the time and less - text columns in blocks, hashing in threads - and freed memory goes back to the system after a load, since v78; a state gone back to holds the rows of the dataset in the order a cell gave them, since v77; a RESULT names what its bounds are - interval="range" - where they are no confidence interval, since v76; since v75 the kernel keeps its whole state after every cell - data, functions, classes, the random generators - and goes back to any of them, /kernel/goto; cloudpickle in the image; a load asked for one athlete under another athlete\'s key is refused since v74; the window each dataset covered on the record since v73, so a load to today reads as ending today; the Dataset cache dialog redesigned in v72: one line per dataset with its columns, a load of one dataset alone (with_frame off), earlier loads deleted at start; a load from the store alone since v71; the feeds in the store since v68, datasets by subject since v67)'   # bumped with every image-bearing ship; reported by /health

app = Flask(__name__)

def log_info(message):
    """Helper function for consistent logging format"""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    print(f"[INFO] {timestamp} - {message}", flush=True)
    sys.stdout.flush()

def configure_pandas_optimizations():
    """Configure pandas performance optimizations"""
    
    # Enable numexpr
    try:
        import numexpr
        pd.set_option('compute.use_numexpr', True)
        numexpr.set_num_threads(3)
        log_info("Numexpr enabled (3 threads)")
    except ImportError:
        pass
    
    # Enable bottleneck
    try:
        import bottleneck
        pd.set_option('compute.use_bottleneck', True)
        log_info("Bottleneck enabled")
    except ImportError:
        pass
    
    # Enable Copy-on-Write (Pandas 2.0+)
    if hasattr(pd.options.mode, 'copy_on_write'):
        pd.options.mode.copy_on_write = True
        log_info("Copy-on-Write enabled")

def get_container_ram_gb():
    """Get actual container RAM limit from cgroups"""
    try:
        with open('/sys/fs/cgroup/memory.max', 'r') as f:
            mem_bytes = f.read().strip()
            if mem_bytes != 'max':  # 'max' means unlimited
                return int(int(mem_bytes) / (1024**3))
    except:
        pass
    
    # Fallback if can't read cgroup
    return 16


def release_freed_memory():
    """Give the memory this process has freed back to the system (0354). Assembling a window takes three times what
    its frame does, and what was let go stayed with the allocator - counted against the container - until something
    asked for it: after a year of second-by-second rides the process held 1.4 GB over a frame of 0.4 GB. glibc's
    malloc_trim asks, in milliseconds. Another libc has no such call, and nothing is done."""
    try:
        ctypes.CDLL(None).malloc_trim(0)
    except Exception:
        pass


SIZE_SAMPLE = 1 << 14       # the rows of an index or a column of objects that are looked at for its size


def objects_bytes(values):
    """The bytes of the Python objects an index or a column holds, each object once however many rows hold it (0356);
    0 where it holds none - numbers, dates, text kept in Arrow memory: their arrays are the whole of them. Up to
    SIZE_SAMPLE rows every object is looked at and the count is exact. Past that the rows looked at are picked at
    random, the same ones each time, and the objects they did not meet are estimated from those met once and twice
    (after Chao and Lin 2012, for a sample drawn without putting back) at the size of those met once: exact where
    every row holds an object of its own and where a few objects are shared by all the rows, near in between."""
    if values.dtype != object and getattr(values.dtype, 'storage', None) != 'python':
        return 0
    held = values.to_numpy(dtype=object)
    rows = len(held)
    if rows > SIZE_SAMPLE:
        held = held[np.random.default_rng(0).choice(rows, SIZE_SAMPLE, replace=False)]
    held = held.tolist()
    met = Counter(map(id, held))
    size = dict(zip(map(id, held), map(sys.getsizeof, held)))
    total = sum(size.values())
    once = [size[one] for one, times in met.items() if times == 1]
    if once and rows > len(held):
        twice = sum(times == 2 for times in met.values())
        unmet = len(once) ** 2 / (2 * twice + len(once) * len(held) / (rows - len(held)))
        total += unmet * sum(once) / len(once)
    return total


def frame_mb(df):
    """What a frame holds in memory, in MB (0356): its arrays as they are, and the objects of its index and of its
    columns once each (objects_bytes). `memory_usage(deep=True)` stood here. It asks every row of every column of
    objects for its size - 1.2 s for a year of second-by-second rides, at every put - and counts a text again for
    every row that holds it: 911 MB for a frame that takes 412."""
    index = df.index.levels if isinstance(df.index, pd.MultiIndex) else [df.index]
    held = df.memory_usage(deep=False).sum() + sum(map(objects_bytes, (*index, *(column for _, column in df.items()))))
    return held / (1024 * 1024)

#### DATAFRAME CACHE ####

class DataFrameCache:
    def __init__(self, max_size=3):
        self.cache = OrderedDict()
        self.lock = Lock()
        self.max_size = max_size
        log_info(f"DataFrame cache initialized with max size: {max_size}")
    
    def get(self, df_id):
        if df_id is None:
            return None
        with self.lock:
            if df_id in self.cache:
                # Move to end to mark as recently used
                entry = self.cache.pop(df_id)
                self.cache[df_id] = entry  # Re-add the FULL entry
                
                # Update access tracking
                entry['access_count'] = entry.get('access_count', 0) + 1
                entry['last_accessed'] = datetime.now()
                
                log_info(f"Retrieved DataFrame from cache: ID={df_id}")
                return entry['dataframe']  # Return just the DataFrame
            log_info(f"Cache miss for DataFrame: ID={df_id}")
            return None
    
    def put(self, df_id, df, metadata=None):
        if df_id is None:
            return
        with self.lock:
            # Create cache entry with metadata
            entry = {
                'dataframe': df,
                'metadata': metadata or {},
                'cached_at': datetime.now(),
                'last_accessed': datetime.now(),
                'access_count': 0,
                'memory_mb': frame_mb(df)
            }
            
            if df_id in self.cache:
                # Preserve existing metadata if updating
                existing_entry = self.cache[df_id]
                entry['access_count'] = existing_entry.get('access_count', 0)
                entry['cached_at'] = existing_entry.get('cached_at', entry['cached_at'])
                # Merge metadata (new metadata takes precedence)
                if existing_entry.get('metadata'):
                    entry['metadata'] = {**existing_entry['metadata'], **(metadata or {})}
                self.cache.pop(df_id)
            elif len(self.cache) >= self.max_size:
                removed_id = next(iter(self.cache))
                self.cache.popitem(last=False)
                log_info(f"Evicted DataFrame from cache: ID={removed_id}")
            
            self.cache[df_id] = entry
            log_info(f"Stored DataFrame in cache: ID={df_id}, Size={entry['memory_mb']:.2f} MB")
        release_freed_memory()              # a frame came in - loaded, or written back by a run - and what making it took is let go
    
    def get_all_metadata(self):
        """Return metadata for all cached DataFrames"""
        with self.lock:
            result = []
            for df_id, entry in self.cache.items():
                df = entry['dataframe']
                meta = {
                    'df_id': df_id,
                    'shape': list(df.shape),
                    'columns': df.columns.tolist()[:10],  # First 10 columns
                    'memory_mb': entry['memory_mb'],
                    'cached_at': entry['cached_at'].isoformat(),
                    'last_accessed': entry['last_accessed'].isoformat(),
                    'access_count': entry['access_count'],
                    **entry.get('metadata', {})  # Include custom metadata
                }
                result.append(meta)
            return result

# Call this function to configure pandas optimizations
configure_pandas_optimizations()            

# Initialize cache
df_cache = DataFrameCache()

# Earlier loads leave on the first start after the upgrade (2026-10-29, the product owner: not consolidated, not listed -
# deleted): the folders of loads from before the athlete was known and the window files at the users' folders themselves
_gone_at_start = purge_earlier_loads('datasets')
if _gone_at_start:
    log_info(f"earlier loads deleted at start: {len(_gone_at_start)} - {', '.join(_gone_at_start[:8])}{', ...' if len(_gone_at_start) > 8 else ''}")

# --- delv-e persistent kernel -------------------------------------------------
# The kernel is RELOCATED here, not reimplemented: kernel.py, executor.py,
# dataio.py is vendored from delv-e unchanged, and
# kernel_service only adds session management and a wire protocol. Crash
# isolation, checkpointing and transactional rollback stay inside
# PersistentKernel where they already work.
try:
    from kernel_service import kernel_bp, init_kernel_service

    def _evict_df(df_id):
        with df_cache.lock:
            return df_cache.cache.pop(df_id, None)

    init_kernel_service(get_df=df_cache.get, evict_df=_evict_df, release=release_freed_memory)
    app.register_blueprint(kernel_bp)
    KERNEL_SERVICE = {"available": True, "error": None}
    log_info("Persistent kernel service registered at /kernel")
except Exception as _kernel_err:
    # A container without the delv-e modules still serves normal mode, which is
    # the path that must never break. But the failure is reported on /health:
    # a Dockerfile that forgot a COPY otherwise produces a container that builds,
    # starts, passes its health check, and simply has no deep mode.
    KERNEL_SERVICE = {"available": False, "error": str(_kernel_err)}
    log_info(f"Kernel service unavailable ({_kernel_err}); /execute unaffected")


def _sandbox_facts():
    """The box as the kernel sees it from inside (kernel.sandbox_facts), for /health; {} when the kernel modules are absent."""
    try:
        from kernel import sandbox_facts
        return sandbox_facts()
    except Exception:                                   # noqa: BLE001
        return {}
# ------------------------------------------------------------------------------

#### CACHE CONTENT INSPECTION ENDPOINTS ####

@app.route('/cache/inspect', methods=['GET'])
def inspect_cache():
    """
    Returns information about cached DataFrames, auxiliary datasets, and generated datasets
    """
    try:
        user_id = request.args.get('user_id', 'default')
        
        # Get cached DataFrames info
        cached_dataframes = df_cache.get_all_metadata()
        
        # Get auxiliary datasets info: the user's folder (uploads) and the load folders under it - the athletes' by
        # source (datasets/<user>/<source>/<athlete id>/, 2026-10-29, docs/DATASETS_DESIGN.md) and the marks of loads
        # from before the athlete was known (2026-10-11); the generated and routines folders are the app's own and are
        # not auxiliary datasets. Each file says which folder it is in and, when the folder is an athlete's, whose.
        auxiliary_datasets = []
        user_datasets_dir = os.path.join('datasets', user_id)
        subjects = []
        
        if os.path.exists(user_datasets_dir):
            folders = [('', {})] + athlete_folders(user_datasets_dir)
            for rel, rec in folders:
                folder = os.path.join(user_datasets_dir, rel) if rel else user_datasets_dir
                who = {'source': rec.get('source', ''), 'id': rec.get('id', ''), 'name': rec.get('name', '')} if rec else None
                if rec:
                    subjects.append(dict(folder=rel, **who, marks=list(rec.get('marks') or []), kinds=list(rec.get('kinds') or []), first_seen=rec.get('first_seen'), last_load=rec.get('last_load'),
                                         covered=dict(rec.get('covered') or {})))       # the window each dataset's loads covered (2026-10-29): the lines' spans
                # a load's window files live under the folder's views/ (2026-10-29); a file at the folder itself is one an
                # earlier executor wrote there, or an upload at the user's folder
                places = [folder] + ([os.path.join(folder, VIEWS_DIR)] if rel and os.path.isdir(os.path.join(folder, VIEWS_DIR)) else [])
                for place in places:
                    for filename in sorted(os.listdir(place)):
                        filepath = os.path.join(place, filename)
                        if os.path.isfile(filepath) and filename != 'subject.json' and not filename.startswith('.'):     # a dotfile (.DS_Store) is the system's
                            file_stat = os.stat(filepath)
                            
                            auxiliary_datasets.append({
                                'filename': filename,
                                'path': filepath,
                                'key_mark': rel if rel and '/' not in rel else '',
                                'folder': rel,
                                'subject': who,
                                'view': place != folder,              # a load's window file (2026-10-29): listed for the routines' cache check, not in the dialog's tree
                                'size_mb': file_stat.st_size / (1024 * 1024),
                                'created_at': datetime.fromtimestamp(file_stat.st_ctime).isoformat(),
                                'modified_at': datetime.fromtimestamp(file_stat.st_mtime).isoformat()
                            })
        
        # Get generated datasets info
        generated_datasets = []
        generated_dir = os.path.join('datasets', user_id, 'generated')
        
        if os.path.exists(generated_dir):
            for filename in os.listdir(generated_dir):
                filepath = os.path.join(generated_dir, filename)
                if os.path.isfile(filepath):
                    file_stat = os.stat(filepath)
                    
                    generated_datasets.append({
                        'filename': filename,
                        'path': filepath,
                        'size_mb': file_stat.st_size / (1024 * 1024),
                        'created_at': datetime.fromtimestamp(file_stat.st_ctime).isoformat(),
                        'modified_at': datetime.fromtimestamp(file_stat.st_mtime).isoformat()
                    })
        
        # Sort datasets by modified time (newest first)
        auxiliary_datasets.sort(key=lambda x: x['modified_at'], reverse=True)
        generated_datasets.sort(key=lambda x: x['modified_at'], reverse=True)
        
        # Calculate total cache memory usage
        total_cache_mb = sum(df['memory_mb'] for df in cached_dataframes)
        
        stores = stores_under(user_datasets_dir)
        for s in stores:
            s['columns_of'] = dataset_columns(user_datasets_dir, s['folder'])      # every dataset's columns in the dialog (2026-10-29)
        return jsonify({
            'cached_dataframes': cached_dataframes,
            'auxiliary_datasets': auxiliary_datasets,
            'generated_datasets': generated_datasets,  # Add this line
            'stores': stores,                            # what each store holds (2026-10-15), by athlete since 2026-10-29
            'subjects': subjects,                        # the athletes with a folder: source, id, name, the marks that loaded them
            'tree': cache_tree(cached_dataframes, auxiliary_datasets, stores, subjects),   # source → athlete → feed, for the dialog (docs/DATASETS_DESIGN.md §8)
            'cache_stats': {
                'total_memory_mb': total_cache_mb,
                'max_cache_size': df_cache.max_size,
                'current_cache_size': len(cached_dataframes)
            }
        }), 200
        
    except Exception as e:
        log_info(f"Error inspecting cache: {str(e)}")
        return jsonify({'error': f'Failed to inspect cache: {str(e)}'}), 500
    
@app.route('/cache/preview/<df_id>', methods=['GET'])
def preview_cached_dataframe(df_id):
    """
    Get a preview of a specific cached DataFrame
    """
    try:
        df = df_cache.get(df_id)
        if df is None:
            return jsonify({'error': 'DataFrame not found in cache'}), 404
        
        # Get metadata for this specific df_id
        all_metadata = df_cache.get_all_metadata()
        df_metadata = next((m for m in all_metadata if m['df_id'] == df_id), {})
        
        # Basic info only - fast and lean
        preview = {
            'df_id': df_id,
            'metadata': df_metadata,
            'shape': list(df.shape),
            'columns': df.columns.tolist(),
            'dtypes': {col: str(df[col].dtype) for col in df.columns}
        }
        
        return jsonify(preview), 200
        
    except Exception as e:
        log_info(f"Error previewing DataFrame {df_id}: {str(e)}")
        return jsonify({'error': f'Failed to preview DataFrame: {str(e)}'}), 500

@app.route('/cache/export', methods=['GET'])
def export_from_cache():
    """What is on the Data tab, handed back as a file (the lock of training mode, docs/TRAINING_DESIGN.md section 8): with
    df_id, the main table as it stands in memory, as parquet - its column types go with it; with path, a file under
    datasets/ as its bytes (/file_utils/read_aux_dataset gives text, and stops at 8 MB). It reads, and changes nothing."""
    df_id, path = request.args.get('df_id'), request.args.get('path') or ''
    try:
        if df_id:
            df = df_cache.get(df_id)
            if df is None:
                return jsonify({'error': 'DataFrame not found in cache'}), 404
            held = io.BytesIO()
            df.to_parquet(held, engine='pyarrow')
            held.seek(0)
            return send_file(held, mimetype='application/octet-stream')
        base = os.path.abspath(os.getcwd())
        full = os.path.abspath(os.path.join(base, path))
        if not path or not full.startswith(os.path.join(base, 'datasets') + os.sep) or not os.path.isfile(full):
            return jsonify({'error': 'file not found'}), 404
        return send_file(full, mimetype='application/octet-stream')
    except Exception as exc:                                # noqa: BLE001
        log_info(f"Error exporting {df_id or path}: {exc}")
        return jsonify({'error': str(exc)}), 500

@app.route('/cache/preview_aux', methods=['POST'])
def preview_aux_dataset():
    """
    Get a preview of an auxiliary dataset file
    """
    try:
        data = request.json
        file_path = data.get('file_path')
        user_id = data.get('user_id', 'default')
        
        if not file_path:
            return jsonify({'error': 'file_path is required'}), 400
        
        # Security validation
        executor_base_dir = os.path.abspath(os.getcwd())
        allowed_user_dir = os.path.abspath(os.path.join(executor_base_dir, 'datasets', user_id))
        requested_file_abs = os.path.abspath(file_path)
        
        if not requested_file_abs.startswith(allowed_user_dir):
            return jsonify({'error': 'Access denied - invalid file path'}), 403
        
        if not os.path.exists(file_path):
            return jsonify({'error': 'File not found'}), 404
        
        file_ext = os.path.splitext(file_path)[1].lower()
        
        # Get file stats
        file_stat = os.stat(file_path)
        
        preview = {
            'path': file_path,
            'filename': os.path.basename(file_path),
            'size_mb': file_stat.st_size / (1024 * 1024),
            'created_at': datetime.fromtimestamp(file_stat.st_ctime).isoformat(),
            'modified_at': datetime.fromtimestamp(file_stat.st_mtime).isoformat()
        }
        
        # Add file-specific info based on type
        if file_ext == '.csv':
            # Just get shape and columns for CSV
            with open(file_path, 'r', newline='', encoding='utf-8') as f:
                reader = csv.reader(f)
                columns = next(reader, [])
                row_count = sum(1 for _ in reader) + 1  # +1 for header
            
            preview['shape'] = [row_count, len(columns)]
            preview['columns'] = columns
            
        elif file_ext in ['.parquet', '.pq']:
            # Get schema info for Parquet
            parquet_file = pq.ParquetFile(file_path)
            preview['shape'] = [parquet_file.metadata.num_rows, len(parquet_file.schema)]
            preview['columns'] = parquet_file.schema.names

        elif file_ext == '.json':
            df_temp = pd.read_json(file_path)
            preview['shape'] = list(df_temp.shape)
            preview['columns'] = df_temp.columns.tolist()
            del df_temp

        elif file_ext in ['.xlsx', '.xls']:
            df_temp = pd.read_excel(file_path, engine='openpyxl')
            preview['shape'] = list(df_temp.shape)
            preview['columns'] = df_temp.columns.tolist()
            del df_temp

        elif file_ext in ['.txt', '.tsv']:
            # a tab-separated table when it reads as one; otherwise the file's basic information stands (2026-10-06)
            try:
                df_temp = pd.read_csv(file_path, sep='\t')
                if df_temp.shape[1] > 1:
                    preview['shape'] = list(df_temp.shape)
                    preview['columns'] = df_temp.columns.tolist()
                del df_temp
            except Exception:
                pass
        
        return jsonify(preview), 200
        
    except Exception as e:
        log_info(f"Error previewing aux dataset: {str(e)}")
        return jsonify({'error': f'Failed to preview aux dataset: {str(e)}'}), 500

#### CODE EXECUTION ENDPOINTS ####

@app.route('/execute', methods=['POST'])
def execute_code():
    data = request.json
    code = data.get('code')
    df_id = data.get('df_id')
    # Default TRUE: quick mode relies on the write-back, and an older
    # client that does not send the flag must keep working.
    persist_df = bool(data.get('persist_df', True))  # Can be None
    patch_code = data.get('patch_code')
    plots_dir = data.get('plots_dir')
    plot_format = data.get('plot_format')
    generated_datasets_path = data.get('generated_datasets_path', [])
    timeout_seconds = data.get('timeout', 300)  # Default 5 minutes

    log_info(f"Received execution request for DataFrame ID={df_id if df_id else 'None'}")

    # Ensure the plots directory exists
    if plots_dir and not os.path.exists(plots_dir):
        try:
            os.makedirs(plots_dir)
        except Exception as e:
            log_info(f"Error creating plots directory {plots_dir}: {str(e)}")

    # Only try to get DataFrame from cache if df_id is provided
    df = df_cache.get(df_id) if df_id is not None else None

    original_df = df.copy() if df is not None else None
    output_buffer = io.StringIO()
    plot_images = []
    generated_files = []
    partial_output = ''                      # what a failed script printed before it failed
    
    # Track existing files before execution
    existing_files = set()
    if generated_datasets_path is not None:
        # Ensure that the directory exists
        if not os.path.isdir(generated_datasets_path):
            try:
                os.makedirs(generated_datasets_path)
            except Exception as e:
                log_info(f"Error creating directory {generated_datasets_path}: {str(e)}")
        else:
            # Capture existing files with their modification times
            existing_files = {
                os.path.join(generated_datasets_path, f): os.path.getmtime(os.path.join(generated_datasets_path, f))
                for f in os.listdir(generated_datasets_path)
                if os.path.isfile(os.path.join(generated_datasets_path, f))
            }

    try:
        plt.close('all')
        
        # Execute with timeout using threading
        result_queue = queue.Queue()
        exception_queue = queue.Queue()
        
        def execute_target():
            try:
                # Create a separate output buffer for the thread
                thread_output_buffer = io.StringIO()
                
                log_info(f"Executing code")          # to the container's log, not into the script's output (2026-10-16)
                with redirect_stdout(thread_output_buffer):
                    local_vars = {
                        'df': df,
                        '_plots_dir': plots_dir,
                        '_generated_files': generated_files,
                        '_generated_dir': generated_datasets_path      # the replay stub's DS.save writes here (2026-10-06)
                    }
                
                    exec(patch_code + code, local_vars)
                    
                    # Put results in queue
                    local_vars['_output'] = thread_output_buffer.getvalue()
                    result_queue.put(local_vars)
                    
            except Exception as e:
                # the output printed before the failure rides with the exception (2026-10-16): a routine's run compares
                # the RESULT lines its cells printed before the one that failed, and the record keeps them
                exception_queue.put((e, thread_output_buffer.getvalue()))
        
        # Start execution thread as daemon
        thread = threading.Thread(target=execute_target, daemon=True)
        thread.start()
        thread.join(timeout_seconds)
        
        # Check if thread is still alive (timeout occurred)
        if thread.is_alive():
            log_info(f"Code execution timed out after {timeout_seconds} seconds")
            
            # Restore original DataFrame state immediately
            if df_id is not None and original_df is not None:
                df_cache.put(df_id, original_df)
            
            # Clean up matplotlib state
            plt.close('all')
            
            # The daemon thread will be abandoned and eventually cleaned up
            # Since it's a daemon thread, it won't prevent the process from functioning
            
            return jsonify({
                'results': None,
                'error': f'TIMEOUT: Code execution exceeded {timeout_seconds} seconds. '
                        f'Available resources: {get_container_ram_gb()}GB RAM, ~0.4-4 CPU cores (varies with load), '
                        f'single-threaded execution recommended. Consider optimizing algorithms, '
                        f'reducing data size, or using chunked processing.',
                'plot_images': [],
                'generated_datasets': [],
                'timeout': True
            })
        
        # Check for exceptions from the execution thread
        if not exception_queue.empty():
            failed, partial_output = exception_queue.get()
            raise failed
        
        # Get results from execution thread
        if not result_queue.empty():
            local_vars = result_queue.get()
            df = local_vars['df']
            generated_files = local_vars['_generated_files']
            # Transfer output from thread buffer to main buffer
            output_buffer.write(local_vars.get('_output', ''))
        else:
            raise RuntimeError("Execution completed but no results returned")
        
        # Update cache with modified DataFrame on success.
        #
        # `persist_df` lets the caller decline. The write-back exists so a
        # follow-up question can build on what the last script did, which fits
        # a short quick-mode script. It does NOT fit a consolidated deep-mode
        # script: that one is told the dataframe arrives exactly as the user
        # uploaded it, so silently persisting its derived columns contradicts
        # its own contract - and a script that binned anything left a
        # categorical in the cache that broke every later preview.
        if df_id is not None and persist_df:
            if df is not original_df:
                df_cache.put(df_id, df)
        
        # Handle matplotlib figures
        figs = [plt.figure(i) for i in plt.get_fignums()]
        if figs:
            log_info(f"Processing {len(figs)} matplotlib figures")
        for fig in figs:
            if len(fig.axes) > 0:
                buf = io.BytesIO()
                fig.savefig(buf, format='png')
                buf.seek(0)
                plot_images.append({
                    'data': base64.b64encode(buf.getvalue()).decode('utf-8'),
                    'format': 'png'
                })
                buf.close()
            plt.close(fig)
        
        # Handle plotly figures
        if os.path.isdir(plots_dir):
            for file_path in sorted(generated_files):
                try:
                    # First try UTF-8
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            file_content = f.read()
                    except UnicodeDecodeError:
                        # If UTF-8 fails, read as latin-1 and encode back to UTF-8
                        with open(file_path, 'r', encoding='latin-1') as f:
                            raw_content = f.read()
                            # Convert to UTF-8
                            file_content = raw_content.encode('utf-8', errors='replace').decode('utf-8')
                    
                    # Validate JSON can be parsed before adding to plot_images
                    if plot_format == 'json':
                        json.loads(file_content)  # This will raise an exception if JSON is invalid
                        
                    plot_images.append({
                        'data': file_content,
                        'format': plot_format
                    })
                    log_info(f"Processed plotly figure: {file_path}")
                except Exception as e:
                    log_info(f"Error processing plotly figure {file_path}: {str(e)}")
                    continue

        # Find only newly generated datasets
        generated_datasets = []
        if generated_datasets_path is not None and os.path.isdir(generated_datasets_path):
            for filename in os.listdir(generated_datasets_path):
                file_path = os.path.join(generated_datasets_path, filename)
                if os.path.isfile(file_path):
                    # Check if file is new or modified
                    if file_path not in existing_files:
                        # New file
                        generated_datasets.append(file_path)
                        log_info(f"New generated dataset: {file_path}")
                    else:
                        # Check if file was modified
                        current_mtime = os.path.getmtime(file_path)
                        if current_mtime > existing_files[file_path]:
                            generated_datasets.append(file_path)
                            log_info(f"Modified generated dataset: {file_path}")

        return jsonify({
            'results': output_buffer.getvalue(),
            'error': None,
            'plot_images': plot_images,
            'generated_datasets': generated_datasets
        })

    except Exception as error:
        exc_type, exc_value, tb = sys.exc_info()
        full_traceback = traceback.format_exc()
        exec_traceback = filter_exec_traceback(code, patch_code, full_traceback, exc_type.__name__, str(exc_value))
        
        # Always restore original state in cache on error
        if df_id is not None and original_df is not None:
            df_cache.put(df_id, original_df)
        
        return jsonify({
            'results': partial_output or None,
            'error': exec_traceback,
            'plot_images': [],
            'generated_datasets': []
        })

    finally:
        plt.close('all')
        output_buffer.close()

#### DATASET UPLOAD ENDPOINT ####

# This endpoint allows users to upload a dataset file (CSV or Parquet) and store it in the cache
@app.route('/upload_dataset', methods=['POST'])
def upload_dataset():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
        
    file = request.files['file']
    df_id = request.form.get('df_id')
    
    if not df_id:
        return jsonify({'error': 'No df_id provided'}), 400
    
    try:
        # Save file temporarily
        temp_path = os.path.join(tempfile.gettempdir(), f"{df_id}_{file.filename}")
        file.save(temp_path)
        
        # Load into DataFrame based on file type
        if file.filename.endswith('.csv'):
            df = pd.read_csv(temp_path, engine='pyarrow')
        elif file.filename.endswith('.parquet'):
            df = pd.read_parquet(temp_path, engine='pyarrow')
        elif file.filename.endswith('.json'):
            df = pd.read_json(temp_path)
        elif file.filename.endswith('.xlsx'):
            df = pd.read_excel(temp_path, engine='openpyxl')
        else:
            return jsonify({'error': 'Unsupported file type'}), 400
            
        # Clean up temp file
        os.remove(temp_path)

        log_info(f"Loaded file {file.filename}: Shape={df.shape}")     # its size is on the cache's line, where the frame goes in

        # Add descriptive metadata when caching
        metadata = {
            'source': 'csv',
            'original_filename': file.filename,
            'uploaded_at': datetime.now().isoformat()
        }
        
        # Store in cache
        df_cache.put(df_id, df, metadata)
        
        return jsonify({
            'message': 'Dataset uploaded and cached successfully',
            'df_id': df_id,
            'shape': df.shape,
            'columns': df.columns.tolist()
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

#### DATAFRAME UTILITY ENDPOINTS ####

@app.route('/cache/remove_primary', methods=['POST'])
def remove_primary_from_cache():
    """Remove a primary dataset from cache"""
    data = request.json
    df_id = data.get('df_id')
    
    if not df_id:
        return jsonify({'error': 'df_id is required'}), 400
    
    # Remove from cache if exists
    with df_cache.lock:
        if df_id in df_cache.cache:
            df_cache.cache.pop(df_id)
            release_freed_memory()
            log_info(f"Removed DataFrame {df_id} from cache")
            return jsonify({'message': 'DataFrame removed from cache'}), 200
        else:
            return jsonify({'error': 'DataFrame not found in cache'}), 404

@app.route('/cache/forget', methods=['POST'])
def forget_from_cache():
    """Delete a dataset from an athlete's store, or the athlete whole (docs/DATASETS_DESIGN.md §1, 2026-10-29): `folder` the
    athlete's (<source>/<id>), `feed` one of the dialog's lines - activities, laps, wellness, context, profile - or views,
    or none for the whole folder. The athlete's frames in memory go with the activities or the folder."""
    data = request.json or {}
    user_id = str(data.get('user_id') or 'default')
    folder = str(data.get('folder') or '').strip().replace('\\', '/')
    feed = str(data.get('feed') or '')
    parts = folder.split('/')
    ok = (len(parts) == 2 and parts[0] in STORE_SOURCES and re.fullmatch(r'[\w.@-]{1,120}', parts[1])) or (len(parts) == 1 and re.fullmatch(r'[0-9a-f]{12}', folder) and folder not in STORE_APP_FOLDERS)
    if not ok:
        return jsonify({'error': 'folder must be <source>/<athlete id> or a mark'}), 400
    user_dir = os.path.join('datasets', user_id)
    if not os.path.isdir(os.path.join(user_dir, folder)):
        return jsonify({'error': 'no such folder'}), 404
    out = forget_store(user_dir, folder, feed)
    dropped = []
    if out.get('removed') in ('subject', 'activities'):
        with df_cache.lock:
            for df_id, entry in list(df_cache.cache.items()):
                meta = entry.get('metadata') or {}
                if str(meta.get('folder') or meta.get('key_mark') or '') == folder:
                    df_cache.cache.pop(df_id)
                    dropped.append(df_id)
    if dropped:
        release_freed_memory()
    log_info(f"forgotten: {folder} {feed or '(whole)'} -> {out.get('removed')}; frames dropped: {dropped}")
    return jsonify(dict(out, folder=folder, frames_dropped=dropped)), 200


# This endpoint computes the index for the given DataFrame

def page_frame(df, offset=0, limit=50, order_by=None, ascending=True):
    """One page of a dataframe for the Data tab: rows as JSON-safe lists, the
    columns with their dtypes, the total row count. Sorting happens here, on the
    whole frame, so the last row of a sorted view costs the same as the first.
    The browser never holds more than one page."""
    import math
    import numpy as _np
    import pandas as _pd
    total = int(len(df))
    limit = max(1, min(int(limit or 50), 500))
    offset = max(0, min(int(offset or 0), max(0, total - 1)))
    frame = df
    if order_by and order_by in df.columns:
        try:
            frame = df.sort_values(order_by, ascending=bool(ascending), kind="mergesort", na_position="last")
        except Exception:                                   # noqa: BLE001 - an unsortable column: unsorted
            frame = df
    page = frame.iloc[offset:offset + limit]
    cols = [str(c) for c in df.columns]
    dtypes = [str(df[c].dtype) for c in df.columns]
    rows = []
    for rec in page.itertuples(index=False, name=None):
        out = []
        for v in rec:
            if v is None or (isinstance(v, float) and (math.isnan(v) or math.isinf(v))):
                out.append(None)
            elif isinstance(v, (_np.integer,)):
                out.append(int(v))
            elif isinstance(v, (_np.floating,)):
                out.append(None if (_np.isnan(v) or _np.isinf(v)) else float(v))
            elif isinstance(v, (_np.bool_, bool)):
                out.append(bool(v))
            elif isinstance(v, (_pd.Timestamp,)):
                out.append(None if _pd.isna(v) else v.isoformat(sep=" "))
            elif hasattr(v, "isoformat"):
                out.append(v.isoformat())
            else:
                try:
                    if _pd.isna(v):
                        out.append(None); continue
                except (TypeError, ValueError):
                    pass
                out.append(v if isinstance(v, (int, float, str)) else str(v))
        rows.append(out)
    return {"columns": cols, "dtypes": dtypes, "rows": rows, "offset": offset, "limit": limit, "total": total,
            "order_by": order_by if order_by in cols else None, "ascending": bool(ascending)}


_AUX_FRAMES = {}     # path -> (mtime, frame)

@app.route('/aux_page', methods=['POST'])
def aux_page_route():
    """One page of an auxiliary dataset file for the Data tab's grid (2026-09-08)."""
    data = request.get_json(silent=True) or {}
    path = data.get('path')
    if not path or not os.path.exists(path):
        return jsonify({'error': 'file not found'}), 404
    try:
        mtime = os.path.getmtime(path)
        cached = _AUX_FRAMES.get(path)
        if cached is None or cached[0] != mtime:
            ext = os.path.splitext(path)[1].lower()
            if ext == '.csv':
                frame = pd.read_csv(path)
            elif ext in ('.parquet', '.pq'):
                frame = pd.read_parquet(path)
            elif ext == '.json':
                frame = pd.read_json(path)
            elif ext in ('.xlsx', '.xls'):
                frame = pd.read_excel(path)
            else:
                return jsonify({'error': f'unsupported file type {ext}'}), 400
            if len(_AUX_FRAMES) > 8:
                _AUX_FRAMES.clear()
            _AUX_FRAMES[path] = (mtime, frame); cached = _AUX_FRAMES[path]
        page = page_frame(cached[1], int(data.get('offset', 0)), int(data.get('limit', 50)), data.get('order_by') or None, bool(data.get('ascending', True)))
        page['df_id'] = 'aux:' + path
        return jsonify(page)
    except Exception as exc:                                # noqa: BLE001
        return jsonify({'error': str(exc)}), 500

@app.route('/file_utils/read_aux_dataset', methods=['POST'])
def read_aux_dataset_route():
    """An auxiliary file whole, as text (2026-10-13): the app reads the context file this way - for the map in DATA
    and for the coding pass - instead of paging it. Only files under datasets/; capped at 8 MB."""
    data = request.get_json(silent=True) or {}
    path = str(data.get('file_path') or data.get('path') or '')
    base = os.path.abspath(os.getcwd())
    full = os.path.abspath(os.path.join(base, path)) if not os.path.isabs(path) else os.path.abspath(path)
    if not path or not full.startswith(os.path.join(base, 'datasets')) or not os.path.isfile(full):
        return jsonify({'error': 'file not found'}), 404
    try:
        size = os.path.getsize(full)
        if size > 8 * 1024 * 1024:
            return jsonify({'error': f'file too large ({size} bytes)'}), 413
        with open(full, 'r', encoding='utf-8', errors='replace') as f:
            text = f.read()
        return jsonify({'filename': os.path.basename(full), 'path': path, 'size': size, 'text': text})
    except Exception as exc:                                # noqa: BLE001
        return jsonify({'error': str(exc)}), 500

@app.route('/dataframe_page', methods=['POST'])
def dataframe_page_endpoint():
    """One page of the cached dataframe for the Data tab (2026-09-07)."""
    data = request.json or {}
    df_id = data.get('df_id')
    if not df_id:
        return jsonify({'error': 'No df_id provided'}), 400
    df = df_cache.get(df_id)
    if df is None:
        return jsonify({'error': 'DataFrame not found in cache'}), 404
    try:
        page = page_frame(df, data.get('offset', 0), data.get('limit', 50), data.get('order_by'), data.get('ascending', True))
        return jsonify(page)
    except Exception as exc:                                # noqa: BLE001
        return jsonify({'error': str(exc)}), 500


@app.route('/df_utils/compute_df_sample', methods=['POST'])
def compute_dataframe_sample():
    data = request.json
    df_id = data.get('df_id')
    
    if not df_id:
        return jsonify({'error': 'No df_id provided'}), 400
        
    df = df_cache.get(df_id)
    if df is None:
        return jsonify({'error': 'DataFrame not found in cache'}), 404
        
    try: 
        result_df = df.head(100)

        # .replace() RAISES on a categorical column: the replacement values are
        # not among its categories. A script that binned anything (pd.cut,
        # astype("category")) and had its frame written back to the cache made
        # every later preview fail here - the frame was always found, always
        # 200, and the client saw only 'error'. Cast those columns to object
        # first; this is a display sample, so the dtype does not matter.
        cat_cols = [c for c in result_df.columns
                    if str(result_df[c].dtype) == "category"]
        if cat_cols:
            result_df = result_df.copy()
            for c in cat_cols:
                result_df[c] = result_df[c].astype(object)

        try:
            result_df = result_df.replace({np.nan: None, np.inf: None, -np.inf: None})
        except Exception as exc:                            # noqa: BLE001
            # A sample the caller can render beats no sample at all.
            log_info(f"compute_df_sample: replace() failed ({exc}); "
                     f"sending the rows unreplaced")

        return jsonify({
            'data': result_df.to_dict(orient='records'),
            'columns': result_df.columns.tolist()
        })
        
    except Exception as e:
        # No 'data' here. The old handler returned the error AND the entire
        # dataframe, so a failure shipped megabytes the client discarded
        # unread - it checks for 'error' first and returns None.
        log_info(f"compute_df_sample failed for {df_id}: {e}")
        return jsonify({'error': f'Error computing index: {str(e)}'}), 500

# This  endpoint returns the df head as a JSON object
@app.route('/df_utils/df_to_string', methods=['POST'])
def dataframe_to_string_endpoint():
    data = request.json
    df_id = data.get('df_id')
    num_rows = data.get('num_rows', 5)
    
    if not df_id:
        return jsonify({'error': 'No df_id provided'}), 400
        
    df = df_cache.get(df_id)
    if df is None:
        return jsonify({'error': 'DataFrame not found in cache'}), 404
        
    try:
        first_row = 50
        last_row = first_row + num_rows
        
        with pd.option_context('display.max_columns', None, 
                             'display.width', None,
                             'display.max_colwidth', None):
            buffer = io.StringIO()
            df.iloc[first_row:last_row].to_string(buf=buffer, index=False)
            df_string = buffer.getvalue()
            buffer.close()
            
        return jsonify({'data': df_string})
    except Exception as e:
        return jsonify({
            'error': f'Error converting to string: {str(e)}',
            'data': df.iloc[first_row:last_row].to_string(index=False)
        })
    
# This endpoint returns the DataFrame summary as a JSON object
@app.route('/df_utils/df_summary', methods=['POST'])
def dataframe_summary_endpoint():
    data = request.json
    df_id = data.get('df_id')
    
    if not df_id:
        return jsonify({'error': 'No df_id provided'}), 400
        
    df = df_cache.get(df_id)
    if df is None:
        return jsonify({'error': 'DataFrame not found in cache'}), 404
        
    try:
        result = []
        
        # Define ID keywords once
        id_keywords = ['_id', 'id_', '_code', 'code_', '_index', 'index_', '_key', 'key_']
        
        # Dataset overview
        result.append(f"DATASET: {len(df)} rows x {len(df.columns)} columns")
        result.append("---")
        
        for col in df.columns:
            missing = df[col].isnull().sum()
            missing_pct = (missing / len(df)) * 100
            missing_info = f" missing={missing}({missing_pct:.1f}%)" if missing > 0 else ""
            
            # Check if this column should be treated as an identifier
            is_identifier = any(keyword in col.lower() for keyword in id_keywords)
            
            # --- Datetime detection (native) ---
            if pd.api.types.is_datetime64_any_dtype(df[col]):
                vals = df[col].dropna()
                if len(vals) == 0:
                    result.append(f"{col}: datetime all_missing")
                    continue
                date_min = vals.min()
                date_max = vals.max()
                span = date_max - date_min
                if len(vals) > 1:
                    diffs = vals.sort_values().diff().dropna()
                    median_diff = diffs.median()
                    granularity = str(median_diff)
                else:
                    granularity = "single value"
                result.append(f"{col}: datetime(n={len(vals)}) range=[{date_min} to {date_max}] "
                             f"span={span} granularity~{granularity}{missing_info}")
                continue
            
            # --- Numeric columns ---
            if pd.api.types.is_numeric_dtype(df[col]):
                vals = df[col].dropna()
                if len(vals) == 0:
                    result.append(f"{col}: numeric all_missing")
                    continue
                
                unique_count = vals.nunique()
                
                if is_identifier:
                    if unique_count > 100:
                        result.append(f"{col}: identifier(n={len(vals)}) unique={unique_count} "
                                    f"range={vals.min():.0f}-{vals.max():.0f}{missing_info}")
                    elif unique_count <= 10:
                        value_counts = vals.value_counts()
                        values_str = ', '.join([f"{int(v) if v == int(v) else v}({c})" 
                                               for v, c in value_counts.items()])
                        result.append(f"{col}: identifier(n={len(vals)}) unique={unique_count} "
                                    f"values=[{values_str}]{missing_info}")
                    else:
                        value_counts = vals.value_counts().head(5)
                        values_str = ', '.join([f"{int(v) if v == int(v) else v}({c})" 
                                               for v, c in value_counts.items()])
                        result.append(f"{col}: identifier(n={len(vals)}) unique={unique_count} "
                                    f"top_values=[{values_str}...]{missing_info}")
                
                elif unique_count <= 10:
                    # Low-cardinality numeric — treat as discrete/ordinal
                    value_counts = vals.value_counts().sort_index()
                    values_str = ', '.join([f"{int(v) if v == int(v) else v}({c})" 
                                           for v, c in value_counts.items()])
                    result.append(f"{col}: numeric_discrete(n={len(vals)}) unique={unique_count} "
                                f"values=[{values_str}]{missing_info}")
                
                else:
                    # Regular continuous numeric column
                    mean_val = vals.mean()
                    median_val = vals.median()
                    
                    # Zero-inflation check
                    zero_count = (vals == 0).sum()
                    zero_pct = (zero_count / len(vals)) * 100
                    zero_info = ""
                    nonzero_info = ""
                    if zero_pct > 5:
                        nonzero_vals = vals[vals != 0]
                        if len(nonzero_vals) > 0:
                            zero_info = f" zeros={zero_count}({zero_pct:.1f}%)"
                            nonzero_info = f" nonzero_mean={nonzero_vals.mean():.1f}"
                    
                    # Skew signal
                    skew_info = ""
                    if median_val != 0:
                        skew_ratio = abs(mean_val - median_val) / abs(median_val)
                        if skew_ratio > 0.15:
                            skew_info = " SKEWED"
                    
                    result.append(f"{col}: numeric(n={len(vals)}) range={vals.min():.1f}-{vals.max():.1f} "
                                f"mean={mean_val:.1f} median={median_val:.1f}"
                                f"{zero_info}{nonzero_info}{skew_info}{missing_info}")
            
            else:
                # --- Categorical/string columns ---
                unique_count = df[col].nunique()
                non_null = df[col].dropna()
                
                if is_identifier:
                    if unique_count > 100:
                        result.append(f"{col}: identifier(n={df[col].count()}) unique={unique_count}{missing_info}")
                    elif unique_count <= 10:
                        value_counts = df[col].value_counts()
                        values_str = ', '.join([f"{v}({c})" for v, c in value_counts.items()])
                        result.append(f"{col}: identifier(n={df[col].count()}) unique={unique_count} "
                                    f"values=[{values_str}]{missing_info}")
                    else:
                        value_counts = df[col].value_counts().head(5)
                        values_str = ', '.join([f"{v}({c})" for v, c in value_counts.items()])
                        result.append(f"{col}: identifier(n={df[col].count()}) unique={unique_count} "
                                    f"top_values=[{values_str}...]{missing_info}")
                else:
                    if unique_count <= 10:
                        # Show ALL values with counts — first/last not needed
                        value_counts = df[col].value_counts()
                        values_str = ', '.join([f"{v}({c})" for v, c in value_counts.items()])
                        samples = f" values=[{values_str}]"
                    elif unique_count <= 100:
                        # Show top 5 with counts + first/last for boundary context
                        value_counts = df[col].value_counts().head(5)
                        values_str = ', '.join([f"{v}({c})" for v, c in value_counts.items()])
                        first_val = non_null.iloc[0] if len(non_null) > 0 else 'N/A'
                        last_val = non_null.iloc[-1] if len(non_null) > 0 else 'N/A'
                        samples = f" top_values=[{values_str}...] first={first_val} last={last_val}"
                    else:
                        # High cardinality - top 3 with counts + first/last
                        value_counts = df[col].value_counts().head(3)
                        values_str = ', '.join([f"{v}({c})" for v, c in value_counts.items()])
                        first_val = non_null.iloc[0] if len(non_null) > 0 else 'N/A'
                        last_val = non_null.iloc[-1] if len(non_null) > 0 else 'N/A'
                        samples = f" top_values=[{values_str}...] first={first_val} last={last_val} (high cardinality)"
                    
                    result.append(f"{col}: categorical(n={df[col].count()}) unique={unique_count}{samples}{missing_info}")
        
        summary_string = '\n'.join(result)
        return jsonify({'data': summary_string})
        
    except Exception as e:
        log_info(f"Error generating DataFrame summary: {str(e)}")
        return jsonify({'error': f'Error generating summary: {str(e)}'})

# This returns the df columns as a JSON object
@app.route('/df_utils/df_columns', methods=['POST'])
def get_dataframe_columns():
    data = request.json
    df_id = data.get('df_id')
    
    if not df_id:
        return jsonify({'error': 'No df_id provided'}), 400
        
    df = df_cache.get(df_id)
    if df is None:
        return jsonify({'error': 'DataFrame not found in cache'}), 404
        
    try:
        columns_info = {
            'columns': df.columns.tolist(),
            'dtypes': {col: str(df[col].dtype) for col in df.columns}
        }
        return jsonify(columns_info)
    except Exception as e:
        return jsonify({'error': f'Error getting columns: {str(e)}'})
    
#### AUXILIARY FILE MANAGEMENT ENDPOINTS ####

@app.route('/file_utils/upload_aux_dataset', methods=['POST'])
def upload_aux_dataset_endpoint():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part in request'}), 400
    
    file = request.files['file']
    user_id = request.form.get('user_id', 'default')
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    try:
        # Create user-specific directory
        executor_datasets_dir = os.path.join('datasets', user_id)
        os.makedirs(executor_datasets_dir, exist_ok=True)
        
        filepath_on_executor = os.path.join(executor_datasets_dir, file.filename)
        file.save(filepath_on_executor)
        
        return jsonify({
            'message': 'Auxiliary dataset uploaded successfully to executor.',
            'filepath': filepath_on_executor
        }), 200
        
    except Exception as e:
        log_info(f"Error uploading auxiliary dataset to executor: {str(e)}")
        return jsonify({'error': f'Error uploading auxiliary dataset to executor: {str(e)}'}), 500

@app.route('/file_utils/remove_aux_dataset', methods=['POST'])
def remove_aux_dataset_endpoint():
    data = request.json
    file_path_on_executor = data.get('file_path')
    user_id = data.get('user_id', 'default')

    if not file_path_on_executor:
        return jsonify({'error': 'file_path is required'}), 400

    # Add security validation
    executor_base_dir = os.path.abspath(os.getcwd())
    allowed_user_dir = os.path.abspath(os.path.join(executor_base_dir, 'datasets', user_id))
    requested_file_abs = os.path.abspath(file_path_on_executor)
    
    if not requested_file_abs.startswith(allowed_user_dir):
        log_info(f"Security: User {user_id} denied access to {file_path_on_executor}")
        return jsonify({'error': 'Access denied - invalid file path'}), 403

    try:
        if os.path.exists(file_path_on_executor):
            os.remove(file_path_on_executor)
            log_info(f"Auxiliary dataset '{file_path_on_executor}' removed from executor.")
            return jsonify({'message': 'Auxiliary dataset removed successfully from executor.'}), 200
        else:
            return jsonify({'error': 'File not found on executor.'}), 404
            
    except Exception as e:
        log_info(f"Error removing auxiliary dataset from executor: {str(e)}")
        return jsonify({'error': f'Error removing auxiliary dataset from executor: {str(e)}'}), 500
    
#### DOCUMENT FILE ENDPOINTS ####
# A thread's documents (docs/DOCUMENTS_DESIGN.md): the app mirrors text.json, text.md and the tables of
# each document into datasets/<user>/documents/<D-id>/ at every chain start and before a replay, by content.
# The container forgets between restarts; these three routes are how it is told. Never the original file.

_DOC_PATH_RE = re.compile(r'^D\d+/(text\.json|text\.md|tables/\d+\.csv)$')
_USER_RE = re.compile(r'^[\w.@-]{1,120}$')


def _documents_root(user_id):
    return os.path.join('datasets', user_id, 'documents')


def _sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


@app.route('/file_utils/documents', methods=['GET'])
def documents_inventory_endpoint():
    """{relative path: sha256} of the documents folder, so the app sends only what is missing or changed."""
    user_id = request.args.get('user_id', 'default')
    if not _USER_RE.match(user_id):
        return jsonify({'error': 'invalid user_id'}), 400
    root = _documents_root(user_id)
    out = {}
    if os.path.isdir(root):
        for dirpath, _, files in os.walk(root):
            for name in files:
                p = os.path.join(dirpath, name)
                out[os.path.relpath(p, root).replace(os.sep, '/')] = _sha256(p)
    return jsonify({'files': out}), 200


@app.route('/file_utils/upload_document', methods=['POST'])
def upload_document_endpoint():
    """One file of a document, at its relative path (D3/text.md, D3/tables/2.csv)."""
    if 'file' not in request.files:
        return jsonify({'error': 'No file part in request'}), 400
    user_id = request.form.get('user_id', 'default')
    rel = request.form.get('path', '')
    if not _USER_RE.match(user_id):
        return jsonify({'error': 'invalid user_id'}), 400
    if not _DOC_PATH_RE.match(rel):
        return jsonify({'error': 'path must be D<n>/text.json, D<n>/text.md or D<n>/tables/<n>.csv'}), 400
    try:
        dst = os.path.join(_documents_root(user_id), *rel.split('/'))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        request.files['file'].save(dst)
        return jsonify({'message': 'stored', 'path': rel, 'sha256': _sha256(dst)}), 200
    except Exception as e:
        log_info(f"Error storing document file {rel}: {str(e)}")
        return jsonify({'error': f'Error storing document file: {str(e)}'}), 500


@app.route('/file_utils/remove_document', methods=['POST'])
def remove_document_endpoint():
    """Remove one file (D3/text.md) or a whole document (D3) from the documents folder."""
    data = request.json or {}
    user_id = data.get('user_id', 'default')
    rel = data.get('path', '')
    if not _USER_RE.match(user_id):
        return jsonify({'error': 'invalid user_id'}), 400
    if not (_DOC_PATH_RE.match(rel) or re.match(r'^D\d+$', rel)):
        return jsonify({'error': 'path must be a document id or one of its files'}), 400
    target = os.path.join(_documents_root(user_id), *rel.split('/'))
    try:
        if os.path.isdir(target):
            shutil.rmtree(target)
        elif os.path.exists(target):
            os.remove(target)
            parent = os.path.dirname(target)
            while parent != _documents_root(user_id) and os.path.isdir(parent) and not os.listdir(parent):
                os.rmdir(parent); parent = os.path.dirname(parent)
        else:
            return jsonify({'message': 'not present', 'path': rel}), 200
        return jsonify({'message': 'removed', 'path': rel}), 200
    except Exception as e:
        log_info(f"Error removing document path {rel}: {str(e)}")
        return jsonify({'error': f'Error removing document path: {str(e)}'}), 500

#### AUXILIARY FILE UTILITY ENDPOINTS ####

@app.route('/file_utils/aux_datasets_to_string', methods=['POST'])
def aux_datasets_to_string_endpoint():
    data = request.json
    file_paths = data.get('file_paths')
    num_rows = data.get('num_rows', 5)

    if not isinstance(file_paths, list):
        return jsonify({'error': 'file_paths must be a list'}), 400
    if not file_paths:
        return jsonify({'data': "No auxiliary datasets provided."}) # Consistent with local

    log_info(f"Processing aux_datasets_to_string for {len(file_paths)} files, num_rows={num_rows}")
    
    results_list = []
    for i, path in enumerate(file_paths, 1):
        file_ext = os.path.splitext(path)[1].lower()
        try:
            if not os.path.exists(path):
                results_list.append(f"{i}.\nPath: {path}\nError: File not found")
                continue

            if file_ext == '.csv':
                df = pd.read_csv(path, nrows=num_rows)
            elif file_ext in ['.parquet', '.pq']:
                parquet_file = pq.ParquetFile(path)
                if parquet_file.num_row_groups > 0:
                    df = parquet_file.read_row_group(0, columns=parquet_file.schema.names).to_pandas()
                    if len(df) > num_rows:
                        df = df.iloc[:num_rows]
                else:
                    df = pd.DataFrame(columns=parquet_file.schema.names)
            elif file_ext == '.json':
                df = pd.read_json(path)
                if len(df) > num_rows:
                    df = df.head(num_rows)
            elif file_ext in ['.xlsx', '.xls']:
                df = pd.read_excel(path, engine='openpyxl')
                if len(df) > num_rows:
                    df = df.head(num_rows)
            else:
                results_list.append(f"{i}.\nPath: {path}\nError: Unsupported file format")
                continue
            
            buffer = io.StringIO()
            with pd.option_context('display.max_columns', None, 
                                  'display.width', None,
                                  'display.max_colwidth', None):
                df.to_string(buf=buffer, index=False)
            results_list.append(f"{i}.\nPath: {path}\nHead:\n{buffer.getvalue()}")
        except Exception as e:
            log_info(f"Error processing {path} for aux_datasets_to_string: {str(e)}")
            results_list.append(f"{i}.\nPath: {path}\nError: {str(e)}")
            
    return jsonify({'data': "\n\n".join(results_list)})

@app.route('/file_utils/get_aux_datasets_columns', methods=['POST'])
def get_aux_datasets_columns_endpoint():
    data = request.json
    file_paths = data.get('file_paths')

    if not isinstance(file_paths, list):
        return jsonify({'error': 'file_paths must be a list'}), 400
    if not file_paths:
        return jsonify({'data': "No auxiliary datasets provided."})

    log_info(f"Processing get_aux_datasets_columns for {len(file_paths)} files")

    results_list = []
    for i, path in enumerate(file_paths, 1):
        file_ext = os.path.splitext(path)[1].lower()
        try:
            if not os.path.exists(path):
                results_list.append(f"{i}.\nPath: {path}\nError: File not found")
                continue

            if file_ext == '.csv':
                with open(path, 'r', newline='', encoding='utf-8') as csvfile:
                    reader = csv.reader(csvfile)
                    columns = next(reader) 
            elif file_ext in ['.parquet', '.pq']:
                parquet_file = pq.ParquetFile(path)
                columns = parquet_file.schema.names
            elif file_ext == '.json':
                # Read just enough to get columns
                df_temp = pd.read_json(path)
                columns = df_temp.columns.tolist()
                del df_temp
            elif file_ext in ['.xlsx', '.xls']:
                df_temp = pd.read_excel(path, engine='openpyxl', nrows=0)
                columns = df_temp.columns.tolist()
                del df_temp
            else:
                results_list.append(f"{i}.\nPath: {path}\nError: Unsupported file format")
                continue
            
            columns_str = ", ".join(columns)
            results_list.append(f"{i}.\nPath: {path}\nColumns:\n{columns_str}")
        except StopIteration: # Handles empty CSV
            results_list.append(f"{i}.\nPath: {path}\nError: CSV file is empty or has no header")
        except Exception as e:
            log_info(f"Error processing {path} for get_aux_datasets_columns: {str(e)}")
            results_list.append(f"{i}.\nPath: {path}\nError: {str(e)}")
            
    return jsonify({'data': "\n\n".join(results_list)})

@app.route('/file_utils/compute_aux_dataset_sample', methods=['POST'])
def compute_aux_dataset_sample_endpoint():
    data = request.json
    file_paths = data.get('file_paths')
    num_rows = data.get('num_rows', 100)

    if not isinstance(file_paths, list):
        return jsonify({'error': 'file_paths must be a list'}), 400
    
    log_info(f"Processing compute_aux_dataset_sample for {len(file_paths)} files, num_rows={num_rows}")

    html_results = []
    if not file_paths:
        error_df = pd.DataFrame([{"Error": "No auxiliary dataset paths provided."}])
        html_results.append(error_df.to_html(classes='dataframe', border=0, index=False))
        return jsonify({'html_results': html_results})

    for path in file_paths:
        file_ext = os.path.splitext(path)[1].lower()
        try:
            if not os.path.exists(path):
                df = pd.DataFrame([{"Error": f"File not found: {os.path.basename(path)}"}])
            elif file_ext == '.csv':
                df = pd.read_csv(path, nrows=num_rows)
            elif file_ext in ['.parquet', '.pq']:
                parquet_file = pq.ParquetFile(path)
                if parquet_file.num_row_groups > 0:
                    first_row_group_reader = parquet_file.reader.read_row_group(0)
                    df = first_row_group_reader.to_pandas(use_threads=True)
                    if len(df) > num_rows:
                        df = df.head(num_rows)
                else:
                    df = pd.DataFrame([{"Info": f"Parquet file is empty: {os.path.basename(path)}"}])
            elif file_ext == '.json':
                df = pd.read_json(path)
                if len(df) > num_rows:
                    df = df.head(num_rows)
            elif file_ext in ['.xlsx', '.xls']:
                df = pd.read_excel(path, engine='openpyxl', nrows=num_rows)
            else:
                df = pd.DataFrame([{"Error": f"Unsupported file format: {file_ext}"}])
            
            html = df.to_html(classes='dataframe', border=0, index=False)
            html_results.append(html)
        except Exception as e:
            log_info(f"Error processing {path} for compute_aux_dataset_sample: {str(e)}")
            error_df = pd.DataFrame([{"Error": f"Failed to process {os.path.basename(path)}: {str(e)}"}])
            html_results.append(error_df.to_html(classes='dataframe', border=0, index=False))
            
    return jsonify({'html_results': html_results})

#### GENERATED DATASET DOWNLOAD ENDPOINT ####

@app.route('/download_generated_dataset', methods=['GET'])
def download_generated_dataset_endpoint():
    file_path_param = request.args.get('path')
    user_id = request.args.get('user_id')

    if not file_path_param:
        log_info("Download request for generated dataset missing 'path' parameter.")
        return jsonify({'error': "Missing 'path' query parameter."}), 400
    
    if not user_id:
        log_info("Download request for generated dataset missing 'user_id' parameter.")
        return jsonify({'error': "Missing 'user_id' query parameter."}), 400

    log_info(f"Attempting to serve generated dataset: {file_path_param}")

    # Get the absolute path of the executor's current working directory
    executor_base_dir = os.path.abspath(os.getcwd())
    
    # Construct the full absolute path to the requested file
    requested_file_abs = os.path.abspath(os.path.join(executor_base_dir, file_path_param))

    # Define the allowed base directory for generated datasets on the executor
    allowed_generated_prefix = os.path.abspath(os.path.join(executor_base_dir, "datasets", user_id, "generated"))

    if not requested_file_abs.startswith(allowed_generated_prefix):
        log_info(f"Access denied for generated dataset download: {file_path_param}. Resolved path {requested_file_abs} is outside allowed prefix {allowed_generated_prefix}.")
        return jsonify({'error': 'Access denied or invalid file path for generated dataset.'}), 403
    
    if not os.path.exists(requested_file_abs) or not os.path.isfile(requested_file_abs):
        log_info(f"Generated dataset file not found on executor: {requested_file_abs}")
        return jsonify({'error': 'File not found on executor.'}), 404

    try:
        # send_from_directory needs the directory and the filename separately.
        directory, filename = os.path.split(requested_file_abs)
        log_info(f"Serving generated dataset from executor: directory='{directory}', filename='{filename}'")
        return send_from_directory(directory, filename, as_attachment=True)
    except Exception as e:
        log_info(f"Error serving generated dataset {file_path_param} from executor: {str(e)}")
        return jsonify({'error': f'Error serving file from executor: {str(e)}'}), 500
    
#### INTEGRATIONS ####

### SweatStack

@app.route('/fetch_sweatstack_data', methods=['POST'])
def fetch_sweatstack_data():
    """Fetch SweatStack data directly and cache it"""
    data = request.json
    
    access_token = data.get('access_token')
    df_id = data.get('df_id')
    fetch_params = data.get('fetch_params')
    
    if not all([access_token, df_id, fetch_params]):
        return jsonify({'error': 'Missing required parameters'}), 400
    
    try:
        log_info(f"Fetching SweatStack data for df_id: {df_id}")
        
        # Create SweatStack client
        sweatstack_client = ss.Client(api_key=access_token)
        
        # Extract parameters
        selected_sports = fetch_params['sports']
        selected_metrics = fetch_params['metrics'] 
        selected_users = fetch_params['users']
        start_date = datetime.strptime(fetch_params['start_date'], '%Y-%m-%d')
        end_date = datetime.strptime(fetch_params['end_date'], '%Y-%m-%d')
        
        # Fetch data for all users
        all_dfs = []
        for user_id in selected_users:
            try:
                delegated_client = sweatstack_client.delegated_client(user_id)
                df = delegated_client.get_longitudinal_data(
                    start=start_date,
                    end=end_date,
                    sports=selected_sports,
                    metrics=selected_metrics,
                )
                df['athlete_id'] = user_id
                user_info = delegated_client.get_user(user_id)
                df['athlete_name'] = user_info.display_name
                all_dfs.append(df)
            except Exception as e:
                log_info(f'Error loading data for user {user_id}: {str(e)}')
                continue
        
        if not all_dfs:
            return jsonify({'error': 'No data could be loaded'}), 400
            
        # Combine and transform data
        combined_df = pd.concat(all_dfs, ignore_index=False)
        transformed_df = transform_sweatstack_longitudinal_data(combined_df)

        # Add descriptive metadata when caching
        metadata = {
            'source': 'sweatstack',
            'sports': selected_sports,
            'metrics': selected_metrics,
            'date_range': f"{fetch_params['start_date']} to {fetch_params['end_date']}",
            'athletes': len(selected_users)
        }
        
        # Cache the DataFrame
        df_cache.put(df_id, transformed_df, metadata)
        
        log_info(f"SweatStack data cached successfully: {transformed_df.shape}")
        
        return jsonify({
            'message': 'SweatStack data fetched and cached successfully',
            'df_id': df_id,
            'shape': list(transformed_df.shape),
            'columns': transformed_df.columns.tolist()
        }), 200
        
    except Exception as e:
        log_info(f"Error fetching SweatStack data: {str(e)}")
        return jsonify({'error': f'Failed to fetch SweatStack data: {str(e)}'}), 500

def transform_sweatstack_longitudinal_data(df):
    """Transform SweatStack longitudinal data to the required format"""
    # 1. Convert timestamp column to local time and rename to "datetime"
    df["datetime"] = pd.to_datetime(df.index).tz_localize(None)  # Remove timezone info to convert to local time
    df = df.reset_index(drop=True)  # Remove the original timestamp index

    # 2. Convert activity_id column to integers (incrementing from oldest to newest activity per athlete)
    df = df.sort_values('datetime')

    # Check if we have athlete_id column (multi-user scenario)
    if 'athlete_id' in df.columns:
        # Create unique activity IDs per athlete
        unique_activities = df.groupby(['athlete_id', 'activity_id'])['datetime'].min().sort_values()
        activity_mapping = {}

        for athlete_id in df['athlete_id'].unique():
            athlete_activities = unique_activities[athlete_id]
            for new_id, (old_id, _) in enumerate(athlete_activities.items(), 1):
                activity_mapping[(athlete_id, old_id)] = new_id

        # Apply mapping using both athlete_id and activity_id
        df['activity_id'] = df.apply(lambda row: activity_mapping.get((row['athlete_id'], row['activity_id']), row['activity_id']), axis=1)

        # Convert athlete_id to integers (incrementing from first appearance)
        unique_athletes = sorted(df['athlete_id'].unique())
        athlete_mapping = {old_id: new_id for new_id, old_id in enumerate(unique_athletes, 1)}
        df['athlete_id'] = df['athlete_id'].map(athlete_mapping)
    else:
        # Single user scenario
        unique_activities = df.groupby('activity_id')['datetime'].min().sort_values()
        activity_mapping = {old_id: new_id for new_id, old_id in enumerate(unique_activities.index, 1)}
        df['activity_id'] = df['activity_id'].map(activity_mapping)

    # 3. Add cumulative distance column calculated from duration × speed
    if 'duration' in df.columns and 'speed' in df.columns:
        df['distance_increment'] = df['duration'].dt.total_seconds() * df['speed']

        # Calculate cumulative distance per activity (and per athlete if multi-user)
        if 'athlete_id' in df.columns:
            df['distance'] = df.groupby(['athlete_id', 'activity_id'])['distance_increment'].cumsum()
        else:
            df['distance'] = df.groupby('activity_id')['distance_increment'].cumsum()

        df = df.drop('distance_increment', axis=1)

    # 4. Remove duration column
    df = df.drop('duration', axis=1)

    # 5. Convert semicircles to degrees for GPS coordinates
    for col in ['longitude', 'latitude']:
        if col in df.columns:
            df[col] = df[col].where(df[col].isna(), df[col] * (180 / 2**31))

    # 6. Sort columns by athlete_id, datetime, activity_id, sport, then other columns
    priority_columns = ['athlete_id', 'datetime', 'activity_id', 'sport']
    existing_priority_columns = [col for col in priority_columns if col in df.columns]
    other_columns = [col for col in df.columns if col not in priority_columns]
    df = df[existing_priority_columns + sorted(other_columns)]
    
    return df

### Intervals ICU

@app.route('/fetch_intervals_data', methods=['POST'])
def fetch_intervals_data():
    """Start Intervals.icu data fetch job"""
    data = request.json
    
    # Validate required parameters
    if not all([data.get('api_key'), data.get('df_id'), data.get('start_date'), data.get('end_date')]):
        return jsonify({'error': 'Missing required parameters'}), 400
    
    # Clean up old jobs
    intervals_jobs.clear()
    
    # Create new job
    job_id = str(uuid.uuid4())
    intervals_jobs[job_id] = {
        'status': 'starting',
        'message': 'Initializing...',
        'created_at': datetime.now(),
        'progress': 0,
        'total': 0
    }
    
    # Start background thread
    thread = threading.Thread(
        target=fetch_intervals_background,
        args=(data, job_id),
        daemon=True
    )
    thread.start()
    
    # Return immediately with job_id
    return jsonify({'job_id': job_id}), 202

def get_with_retry(session, url, params=None, timeout=30, tries=3):
    """A GET that waits out a rate limit (429, Retry-After honoured) or a passing server fault (5xx) and tries again,
    `tries` times in all (2026-10-29: the wellness call of a live load failed right after a thousand calls for the
    files, laps and chats). Anything else is returned as it came."""
    import time as _time
    r = None
    for i in range(max(1, tries)):
        r = session.get(url, params=params, timeout=timeout)
        if r.status_code != 429 and r.status_code < 500:
            return r
        if i == tries - 1:
            break
        wait = 0
        try:
            wait = float(r.headers.get('Retry-After') or 0)
        except (TypeError, ValueError, AttributeError):
            wait = 0
        _time.sleep(min(max(wait, 2.0 * (i + 1)), 30))
    return r


def key_mark(api_key):
    """A short, one-way mark of an API key (2026-10-11): whose data a load is, without the key itself. The same
    formula as analyst.routines.key_fingerprint in the app, which compares the two."""
    import hashlib
    k = str(api_key or '').strip()
    return hashlib.sha256(k.encode('utf-8')).hexdigest()[:12] if k else ''


def fetch_intervals_background(data, job_id):
    """Background worker for fetching Intervals data"""
    try:
        # Extract parameters
        api_key = data.get('api_key')
        df_id = data.get('df_id')
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        selected_metrics = data.get('metrics', [])
        aux_datasets = data.get('aux_datasets', [])
        user_id = data.get('user_id', 'default')
        mark = key_mark(api_key)                # whose key: the frame carries it, the auxiliary files live under it
        # A load from the store alone (2026-10-29, the Dataset cache dialog's Load): nothing is fetched - the window is
        # made from what the athlete's store holds (the activity list's entries, the files, the laps, the chats, the
        # wellness log, the calendar, the newest profile). `folder` names the athlete; the key is not used.
        offline = bool(data.get('from_store'))
        folder_req = str(data.get('folder') or '').strip().replace('\\', '/')
        # A load of one dataset alone (2026-10-29, the dialog's Load <dataset>): `with_frame` off leaves the frame on the Data
        # tab as it is - no file downloaded, nothing assembled or cached - and writes only the files asked for
        with_frame = data.get('with_frame') is not False
        user_dir = os.path.join('datasets', user_id)
        warnings = []                                           # a dataset asked for that gave no file, and why (2026-10-29): on the result, said on the page
        
        # Update status
        intervals_jobs[job_id]['status'] = 'processing'
        intervals_jobs[job_id]['message'] = 'Reading the store...' if offline else 'Connecting to Intervals.icu...'
        
        log_info(f"Fetching Intervals.icu data for job_id: {job_id}" + (" (from the store alone)" if offline else ""))
        
        # Create session
        session = requests.Session()
        session.auth = ("API_KEY", api_key)
        base_url = "https://intervals.icu/api/v1"
        
        athlete = None
        if offline:
            if not re.fullmatch(r'intervals/[\w.@-]{1,120}', folder_req) or not os.path.isdir(os.path.join(user_dir, folder_req)):
                intervals_jobs[job_id]['status'] = 'error'
                intervals_jobs[job_id]['error'] = 'Nothing is held for this athlete; load from Intervals.icu first'
                return
            folder = folder_req
            athlete_id = folder.split('/')[1]
            athlete_name = str(athlete_record(user_dir, folder).get('name') or '')
            snap = Store(user_dir, folder).newest_profile()
            athlete = snap[1] if snap else None                 # the record as last fetched: the custom fields, the ticks, the zones
            remember_athlete(user_dir, folder, 'intervals', athlete_id, athlete_name, mark, kinds=aux_datasets if with_frame else None)
        else:
            # The subject's record first (2026-10-29, docs/DATASETS_DESIGN.md §2): the athlete's id names the folder the
            # load writes under - datasets/<user>/intervals/<id>/ - and the name goes on the record; the key's mark named
            # the folder before the athlete was known and stays as a credential's fingerprint. The record also decodes
            # the files' columns and tells authors apart (2026-10-16). Never fatal: without it the load writes under the
            # mark as before, and there is no profile.
            intervals_jobs[job_id]['message'] = "Fetching the subject's record..."
            try:
                ar = get_with_retry(session, f"{base_url}/athlete/0", timeout=30)
                ar.raise_for_status()
                athlete = ar.json() if isinstance(ar.json(), dict) else None
            except Exception as e:                          # noqa: BLE001
                log_info(f"the subject's record could not be fetched ({e})")
            athlete_id = str((athlete or {}).get('id') or '').strip()
            athlete_name = str((athlete or {}).get('name') or ' '.join(str((athlete or {}).get(k) or '') for k in ('firstname', 'lastname')).strip() or '').strip()
            folder = athlete_rel('intervals', athlete_id, mark)
            # The Dataset cache dialog names the athlete it loads for (folder_req); the data comes from whichever key the
            # Intervals.icu dialog holds. Another athlete's key used to fetch that athlete's data under the asked athlete's
            # window - two athletes on the Data tab, the page none the wiser (2026-10-29) - so the load is refused before
            # anything is written: the coach puts the right key in and loads again.
            if folder_req and athlete_id and folder != folder_req:
                asked = str(athlete_record(user_dir, folder_req).get('name') or folder_req.split('/')[-1])
                intervals_jobs[job_id]['status'] = 'error'
                intervals_jobs[job_id]['error'] = f"The Intervals.icu key stored is {athlete_name or athlete_id}'s, not {asked}'s: put {asked}'s key in the Intervals.icu dialog, then load again"
                return
            if folder_req and not athlete_id:
                intervals_jobs[job_id]['status'] = 'error'
                intervals_jobs[job_id]['error'] = "The athlete behind the stored key could not be checked (the profile call failed), so nothing was loaded; try again"
                return
            if athlete_id:
                moved = adopt_mark_folder(user_dir, mark, folder)
                if moved:
                    log_info(f"the key's folder moved under the athlete's: {mark} -> {folder} ({moved})")
                remember_athlete(user_dir, folder, 'intervals', athlete_id, athlete_name, mark, kinds=aux_datasets if with_frame else None)      # and the datasets a whole load asked for
        if adopt_views(user_dir, folder):                     # window files an earlier executor wrote at the folder itself (2026-10-29)
            log_info(f"the window files of {folder} moved under {VIEWS_DIR}/")
        views = views_rel(folder)                             # where this load's window files go
        who = {'source': 'intervals', 'id': athlete_id, 'name': athlete_name, 'folder': folder}      # the subject: the app's word for the athlete
        store = Store(user_dir, folder)

        # Fetch activities - or, from the store alone, the list's entries it kept from earlier loads (2026-10-29); a span the
        # store has no entries for (held from before the list was kept) takes one call for the list, and keeps it now
        intervals_jobs[job_id]['message'] = 'Reading the activity list from the store...' if offline else 'Fetching activity list...'
        activities = None
        if offline:
            activities = list(reversed(store.feed('entries').within(start_date, end_date)))      # newest first, as the list comes
            if not activities:
                log_info("the store has no activity list for this span: one call for it")
                warnings.append('the activity list came from Intervals.icu this once (the store held none for this span); it is kept now')
                activities = None
        if activities is None:
            activities_url = f"{base_url}/athlete/0/activities"
            activities_params = {'oldest': start_date, 'newest': end_date}
            
            response = get_with_retry(session, activities_url, params=activities_params, timeout=60)
            response.raise_for_status()
            activities = response.json()
            store.feed('entries').merge([a for a in activities if isinstance(a, dict)], key_of=lambda r: r.get('id'), day_of=lambda r: r.get('start_date_local'), start=start_date, end=end_date)
            store.save()
        
        # Filter activities
        activities_with_files = [
            act for act in activities 
            if act.get('file_type') in ['fit', 'tcx', 'gpx']
        ]
        
        if not activities_with_files and with_frame:
            intervals_jobs[job_id]['status'] = 'error'
            intervals_jobs[job_id]['error'] = 'No activities found with files in date range' + (' (in the store)' if offline else '')
            return
        
        total_activities = len(activities_with_files)
        intervals_jobs[job_id]['total'] = total_activities
        
        # The store (2026-10-15, docs/INCREMENTAL_LOADS_DESIGN.md): the window's list is the manifest of what
        # Intervals holds. Every activity the store already has, under the same file signature, is taken from it;
        # the rest are downloaded and kept; the frame is assembled from the store, cut to the metrics asked.
        # `refresh` fetches every file and every chat again.
        refresh = bool(data.get('refresh')) and not offline
        if athlete is not None and not offline:
            store.put_profile(athlete)                        # the record as fetched today, a snapshot when it changed (2026-10-29)
        held = [] if refresh or not with_frame else [act for act in activities_with_files if store.has_detail(act)]
        held_ids = {str(act.get('id')) for act in held}
        todo = [] if offline or not with_frame else [act for act in activities_with_files if str(act.get('id')) not in held_ids]
        if not with_frame:
            intervals_jobs[job_id]['message'] = 'The frame stays as it is; preparing the dataset asked for...'
        elif offline:
            intervals_jobs[job_id]['message'] = (f'The store holds all {total_activities} activities of this window' if len(held) == total_activities
                                                 else f'The store holds {len(held)} of {total_activities} activities of this window; the rest are not fetched')
        else:
            intervals_jobs[job_id]['message'] = (f'The store holds all {total_activities} activities of this window; nothing to download'
                                                 if not todo else f'The store holds {len(held)} of {total_activities} activities; downloading {len(todo)}...')
        log_info(f"Found {total_activities} activities to process; {len(held)} in the store, {len(todo)} to download" + (" (refresh)" if refresh else "") + (" (from the store alone)" if offline else ""))
        
        # Download and parse the files the store lacks, keeping each activity as it is parsed
        kept = download_and_parse_fits_with_progress(session, base_url, todo, job_id, store) if todo else []
        store.save()
        
        # The window's frame, from the store (not for a load of one dataset alone: the frame stays as it is)
        detail_df = pd.DataFrame()
        if with_frame:
            intervals_jobs[job_id]['message'] = 'Assembling the window from the store...'
            detail_df, unserved = store.assemble(activities_with_files, selected_metrics)
            if unserved:
                log_info(f"{len(unserved)} activities could not be served (download or parse failed): {unserved[:10]}")
        
        if detail_df.empty and with_frame:
            intervals_jobs[job_id]['status'] = 'error'
            intervals_jobs[job_id]['error'] = (f'The store holds none of the {total_activities} activities of this span; load it from the Intervals.icu dialog' if offline
                                               else 'No data could be extracted from activities')
            return
        
        # Process data
        if with_frame:
            intervals_jobs[job_id]['message'] = 'Processing data...'
            detail_df = transform_intervals_detail_data(detail_df)
        
        # Prepare metadata for caching
        metadata = {
            'source': 'intervals',
            'activities_count': len(activities_with_files),
            'date_range': f"{start_date} to {end_date}",
            'metrics': selected_metrics,
            'key_mark': mark,                   # whose key loaded it (2026-10-11): a cached window is reused only under the same key
            'subject': who,                     # whose data it is (2026-10-29): the source's athlete id and name, and the folder the files are under
            'folder': folder
        }
        
        # Cache the DataFrame with metadata
        if with_frame:
            df_cache.put(df_id, detail_df, metadata)
        
        # Handle auxiliary datasets
        aux_filepaths = []

        # the subject's record (fetched first, above): the custom fields' definitions decode the files' columns (0183), the
        # context tells authors apart and reads the custom fields by it, the rider profile is built from it
        custom_items = (athlete or {}).get('custom_items') or []

        laps_report = None
        if 'intervals' in aux_datasets:
            intervals_jobs[job_id]['message'] = 'Fetching activity intervals data...'
            intervals_df, laps_report = fetch_activity_intervals_data(session, base_url, activities, job_id, field_definitions(custom_items, 'INTERVAL_FIELD'),
                                                                      store=store, refresh=refresh, with_report=True, offline=offline)
            if not intervals_df.empty:
                intervals_path = save_aux_dataset(intervals_df, 'intervals', user_id, start_date, end_date, subdir=views)
                aux_filepaths.append(intervals_path)
            else:
                warnings.append('no activity intervals file: no laps came back for the window')
        
        if 'summary' in aux_datasets:
            intervals_jobs[job_id]['message'] = 'Preparing summary data...'
            summary_df = create_activity_summary(activities, field_definitions(custom_items, 'ACTIVITY_FIELD'))
            if not summary_df.empty:
                summary_path = save_aux_dataset(summary_df, 'summary', user_id, start_date, end_date, subdir=views)
                aux_filepaths.append(summary_path)
            else:
                warnings.append('no activity summary file: the window has no activities')
        
        wellness_records = None
        if 'wellness' in aux_datasets or 'context' in aux_datasets:
            intervals_jobs[job_id]['message'] = 'Fetching wellness data...'
            # the window's days come down each load (one call) and are merged into the store, whose span is then the
            # union of every load (2026-10-29); the file is the store's window. A call that fails leaves what the
            # store holds of the window to stand.
            fetched_w, w_failed = ([], '') if offline else fetch_wellness_records(session, base_url, start_date, end_date)
            if not w_failed and not offline:
                store.feed('wellness').merge(fetched_w, key_of=lambda r: r.get('id'), day_of=lambda r: r.get('id'), start=start_date, end=end_date)
            wellness_records = store.feed('wellness').within(start_date, end_date)
            wellness_df = wellness_frame(wellness_records, fields=field_definitions(custom_items, 'INPUT_FIELD'))
            if w_failed:
                log_info(f"wellness: {w_failed}; {len(wellness_records)} days held from earlier loads stand")
                warnings.append(w_failed + (f"; the {len(wellness_records)} days held from earlier loads stand" if wellness_records else ''))
            if 'wellness' in aux_datasets and not wellness_df.empty:
                wellness_path = save_aux_dataset(wellness_df, 'wellness', user_id, start_date, end_date, subdir=views)
                aux_filepaths.append(wellness_path)
            elif 'wellness' in aux_datasets:
                warnings.append('no wellness file: the window has no wellness days' + (' held in the store' if offline or w_failed else ''))
        
        # The context (2026-10-13): the words written beside the data, one file of passages. Never fatal to the
        # load - a call that fails is a sentence in the report, and a window without words is a file with no rows.
        # The calendar is fetched once here (2026-10-15) and serves both the context and the planned workouts file.
        context_report = None
        events, events_failed = None, ''
        if 'context' in aux_datasets or 'plan' in aux_datasets:
            intervals_jobs[job_id]['message'] = 'Reading the calendar from the store...' if offline else 'Fetching the calendar...'
            fetched_e, events_failed = ([], '') if offline else fetch_calendar(session, base_url, start_date, end_date)
            if not events_failed and not offline:             # merged into the store by entry; the window's entries are the store's (2026-10-29)
                store.feed('events').merge(fetched_e, key_of=lambda r: r.get('id'), day_of=lambda r: r.get('start_date_local'), start=start_date, end=end_date)
            events = store.feed('events').within(start_date, end_date)
            if events_failed and events:
                events_failed += f"; the {len(events)} entries held from earlier loads stand"
            if events_failed:
                warnings.append(events_failed)
        if 'context' in aux_datasets:
            intervals_jobs[job_id]['message'] = 'Fetching the words written beside the data...'
            rows, context_report = fetch_context_rows(session, base_url, activities, wellness_records or [], start_date, end_date,
                                                      job_id=job_id, athlete=athlete, store=store, refresh=refresh, events=events, events_failed=events_failed,
                                                      offline=offline, coach_ids=athlete_record(user_dir, folder).get('coaches') if offline else None)
            if athlete is None:
                context_report['failed'].insert(0, "the subject's record could not be fetched, so authors are not told apart and custom fields are not read")
            if not offline and athlete_id and context_report.get('coach_ids'):
                update_record(user_dir, folder, coaches=list(context_report['coach_ids']))      # the coaches a load learnt, for a load from the store alone
            context_path = save_aux_dataset(context_frame(rows), 'context', user_id, start_date, end_date, subdir=views)
            aux_filepaths.append(context_path)
            context_report['path'] = context_path
            log_info(f"context: {context_report['passages']} passages, {context_report['calls']} calls, {context_report.get('messages_reused', 0)} chats from the store, {len(context_report['failed'])} failed")

        # The planned workouts (2026-10-15): the prescription - every planned workout on the calendar, paired to its
        # activity when one was done, with the plan's numbers, its step lines and its structure - the numbers side of
        # what the context keeps as words. Written with the context (the page asks for both) or on its own.
        if 'plan' in aux_datasets or 'context' in aux_datasets:
            intervals_jobs[job_id]['message'] = 'Preparing the planned workouts...'
            plan_df = planned_workouts_frame(events or [], activities)
            plan_path = save_aux_dataset(plan_df, 'plan', user_id, start_date, end_date, subdir=views)
            aux_filepaths.append(plan_path)
            log_info(f"plan: {len(plan_df)} planned workouts, {int(plan_df['activity_id'].astype(bool).sum()) if len(plan_df) else 0} paired" + (f" ({events_failed})" if events_failed else ""))

        # The rider profile (2026-10-16, docs/RIDER_PROFILE_DESIGN.md): the settings the data is read against, from the
        # record - one long-form file; and the time in the account's custom zones per activity beside it, when the
        # account defines any. Never fatal: without the record there is no profile, and the result says so.
        profile_note = ''
        if 'rider' in aux_datasets:
            intervals_jobs[job_id]['message'] = 'Preparing the rider profile...'
            if athlete is None:
                profile_note = ("the store holds no record of the subject yet, so there is no rider profile in this load" if offline
                                else "the subject's record could not be fetched, so there is no rider profile in this load")
                log_info(f"rider profile: {profile_note}")
                warnings.append(profile_note)
            else:
                profile_df = profile_frame(athlete)
                aux_filepaths.append(save_aux_dataset(profile_df, 'rider', user_id, start_date, end_date, subdir=views))
                zones_df = custom_zone_times_frame(activities, athlete.get('custom_items'))
                if zones_df is not None:
                    aux_filepaths.append(save_aux_dataset(zones_df, 'zones', user_id, start_date, end_date, subdir=views))
                log_info(f"rider profile: {len(profile_df)} rows ({', '.join(f'{s} {n}' for s, n in profile_df['section'].value_counts().items())})"
                         + (f"; custom zone times: {len(zones_df)} rows" if zones_df is not None else "; no custom zone sets defined"))
        
        # Housekeeping: what is older than the retention and not in recent use leaves the store; the manifest is written
        retention = int(data.get('retention_days') or STORE_RETENTION_DAYS)
        gone = store.prune(days=retention)
        store.save()
        if athlete_id and not offline:
            # the window this load covered, per dataset, on the record (2026-10-29): a line's span is the window its loads
            # asked for - a load to today reads as ending today whatever the last day with data; the retention clips the start
            covered = {'summary': (start_date, end_date)}                       # the activity list came down for the window
            if with_frame:
                covered['activities'] = (start_date, end_date)
            if 'intervals' in aux_datasets:
                covered['laps'] = (start_date, end_date)
            if wellness_records is not None and not w_failed:
                covered['wellness'] = (start_date, end_date)
            if events is not None and not events_failed:
                covered['context'] = (start_date, end_date)
            record_covered(user_dir, folder, covered, cutoff=(datetime.now() - timedelta(days=retention)).strftime('%Y-%m-%d'))
        if gone:
            log_info(f"store: {gone} activities older than {retention} days left the store")
        gone_views = prune_views(user_dir, folder)             # window files not written within a month leave (docs/DATASETS_DESIGN.md §4)
        if gone_views:
            log_info(f"views: {gone_views} window files older than a month left {views}/")
        if athlete_id and not offline:
            # other keys' folders from before the athlete was known that hold one of this athlete's activities are the
            # athlete's own earlier loads (2026-10-29): absorbed now that the store holds this window, so nothing is listed
            # twice and nothing is downloaded again; the store is read afresh for the account below
            absorbed = absorb_mark_folders(user_dir, folder)
            if absorbed:
                log_info(f"earlier loads absorbed into {folder}: {absorbed}")
                adopt_views(user_dir, folder)
                store = Store(user_dir, folder)
        
        # Mark as completed
        intervals_jobs[job_id]['status'] = 'completed'
        intervals_jobs[job_id]['message'] = 'Data loaded successfully'
        intervals_jobs[job_id]['result'] = {
            'df_id': df_id if with_frame else None,
            'frame': with_frame,                # off: a load of one dataset alone (2026-10-29) - the app keeps its frame, replaces the files of the kinds asked
            'kinds': list(aux_datasets),        # ...the kinds asked for
            'shape': list(detail_df.shape),
            'columns': detail_df.columns.tolist(),
            'aux_datasets': aux_filepaths,
            'context': context_report,
            'profile_note': profile_note,
            'store': {'window': total_activities if with_frame else 0, 'held': len(held), 'fetched': len(kept), 'refresh': refresh, 'summary': store.summary(),
                      'laps': laps_report,      # the laps' account when the file was asked (2026-10-29): {window, held, fetched}
                      'offline': offline},      # from the store alone: nothing fetched (2026-10-29)
            'warnings': warnings,               # a dataset asked for that gave no file, and why (2026-10-29)
            'subject': who                      # whose data this load is (2026-10-29): the app keeps it on the load record
        }
        
        log_info(f"Intervals.icu data cached successfully: {detail_df.shape}" if with_frame else f"Intervals.icu datasets written without the frame: {[os.path.basename(p) for p in aux_filepaths]}")
        
    except requests.exceptions.HTTPError as e:
        log_info(f"HTTP error in job {job_id}: {str(e)}")
        intervals_jobs[job_id]['status'] = 'error'
        intervals_jobs[job_id]['error'] = f'API request failed: {str(e)}'
    except Exception as e:
        log_info(f"Error in job {job_id}: {str(e)}")
        intervals_jobs[job_id]['status'] = 'error'
        intervals_jobs[job_id]['error'] = f'Failed to fetch data: {str(e)}'
    finally:
        release_freed_memory()              # the files parsed, the window assembled, the datasets written: what they took


def download_and_parse_fits_with_progress(session, base_url, activities, job_id, store):
    """Download the files of `activities` (five at a time), parse them in parallel with every metric the file has,
    and keep each activity's rows in the store as it is parsed (2026-10-15). Returns the ids kept; the caller
    assembles the window from the store, cut to the metrics asked, so a later load asking for other metrics is
    served from the same files."""
    
    def download_single_fit(activity):
        """Download a single FIT file"""
        activity_id = activity['id']
        url = f"{base_url}/activity/{activity_id}/fit-file"
        
        try:
            response = session.get(url, timeout=30)
            response.raise_for_status()
            
            content = response.content
            # Check if gzipped
            if len(content) > 2 and content[0] == 0x1f and content[1] == 0x8b:
                fit_bytes = gzip.decompress(content)
            else:
                fit_bytes = content
            
            # Verify FIT file
            if len(fit_bytes) > 0 and fit_bytes[0] == 0x0e:
                return (activity_id, fit_bytes, activity)
            return None
            
        except Exception as e:
            log_info(f"Failed to download {activity_id}: {e}")
            return None
    
    # PHASE 1: Download (unchanged)
    fit_data = {}
    completed = 0
    total = len(activities)
    
    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = [executor.submit(download_single_fit, act) for act in activities]
        
        for future in as_completed(futures):
            completed += 1
            
            if job_id in intervals_jobs:
                intervals_jobs[job_id]['progress'] = completed
                intervals_jobs[job_id]['total'] = total
                intervals_jobs[job_id]['message'] = f'Downloading activities... ({completed}/{total})'
            
            result = future.result()
            if result:
                activity_id, fit_bytes, activity_meta = result
                fit_data[activity_id] = (fit_bytes, activity_meta)
    
    # Reset progress for parsing phase
    if job_id in intervals_jobs:
        intervals_jobs[job_id] = {
            'status': 'processing',
            'message': f'Parsing activity data... (0/{len(fit_data)})',
            'created_at': intervals_jobs[job_id].get('created_at'),
            'progress': 0,
            'total': len(fit_data),
            'percent': 0
        }
    
    # PHASE 2: Parse with multiprocessing (NEW); every metric the file has, each activity kept in the store
    kept = []
    parsed = 0
    total_to_parse = len(fit_data)
    
    # Use ProcessPoolExecutor for CPU-bound parsing
    with ProcessPoolExecutor(max_workers=4) as executor:
        # Submit all parsing tasks
        future_to_activity = {
            executor.submit(parse_fit_file_parallel, fit_bytes, activity_id, meta, None): (activity_id, meta)
            for activity_id, (fit_bytes, meta) in fit_data.items()
        }
    
        # Collect results as they complete
        for future in as_completed(future_to_activity):
            activity_id, meta = future_to_activity[future]
            try:
                df = future.result()
                if df is not None:
                    store.put_detail(meta, df)
                    kept.append(str(activity_id))
    
                # Update progress in main thread (thread-safe)
                parsed += 1
                if job_id in intervals_jobs:
                    intervals_jobs[job_id]['progress'] = parsed
                    intervals_jobs[job_id]['total'] = total_to_parse
                    intervals_jobs[job_id]['message'] = f'Parsing activity data... ({parsed}/{total_to_parse})'
                    intervals_jobs[job_id]['percent'] = int((parsed / total_to_parse) * 100)
                    
            except Exception as e:
                log_info(f"Failed to parse activity {activity_id}: {e}")
                # Still update progress for failed files
                parsed += 1
                if job_id in intervals_jobs:
                    intervals_jobs[job_id]['progress'] = parsed
    
    return kept


@app.route('/intervals_job/<job_id>', methods=['GET'])
def get_intervals_job(job_id):
    """Get status of Intervals fetch job"""
    
    if job_id not in intervals_jobs:
        return jsonify({'status': 'not_found'}), 404
    
    job = intervals_jobs[job_id]
    
    # Build response
    response = {
        'status': job['status'],
        'message': job.get('message', ''),
        'progress': job.get('progress', 0),
        'total': job.get('total', 0)
    }
    
    # Use explicit percent if available, otherwise calculate
    if 'percent' in job:
        response['percent'] = job['percent']
    elif job.get('total', 0) > 0:
        response['percent'] = int((job.get('progress', 0) / job['total']) * 100)
    else:
        response['percent'] = 0
    
    # Include result or error if completed
    if job['status'] == 'completed':
        response['result'] = job.get('result', {})
    elif job['status'] == 'error':
        response['error'] = job.get('error', 'Unknown error')
    
    return jsonify(response)


def parse_fit_file_parallel(fit_bytes, activity_id, activity_meta, selected_metrics):
    """Standalone parse function for multiprocessing - must be at module level"""
    try:
        fitfile = FitFile(io.BytesIO(fit_bytes))
        records = []
        
        # Define metrics mapping
        metric_mappings = {
            'timestamp': 'datetime',
            'position_lat': 'lat',
            'position_long': 'lon',
            'heart_rate': 'heart_rate',
            'power': 'power',
            'speed': 'speed',
            'enhanced_speed': 'speed',
            'cadence': 'cadence',
            'altitude': 'altitude',
            'temperature': 'temperature',
            'distance': 'distance',
            'left_right_balance': 'left_right_balance',
            'unknown_108': 'respiration_rate',
            'enhanced_respiration_rate': 'respiration_rate',
            'tidal_volume': 'tidal_volume',
            'tidal_volume_min': 'tidal_volume_minute'
        }
        
        for record in fitfile.get_messages('record'):
            data = {}
            
            for field in record:
                # Map field names to our standard names
                if field.name in metric_mappings:
                    standard_name = metric_mappings[field.name]
                    
                    # Skip if metrics are specified and this isn't in the list
                    if selected_metrics and standard_name not in selected_metrics and standard_name != 'datetime':
                        continue
                    
                    if field.value is not None:
                        if field.name == 'timestamp':
                            data['datetime'] = field.value
                        elif field.name == 'position_lat':
                            # Convert semicircles to degrees
                            data['lat'] = field.value * (180.0 / 2**31)
                        elif field.name == 'position_long':
                            data['lon'] = field.value * (180.0 / 2**31)
                        elif field.name == 'unknown_108': # Respiration rate scaling
                            data['respiration_rate'] = field.value / 100.0
                        else:
                            data[standard_name] = field.value
            
            if 'datetime' in data:
                records.append(data)
        
        if not records:
            return None
        
        df = pd.DataFrame(records)
        df['activity_id'] = activity_id
        df['activity_type'] = activity_meta.get('type', 'Unknown')
        df['activity_name'] = activity_meta.get('name', 'Unnamed')
        
        # Ensure datetime is proper type
        df['datetime'] = pd.to_datetime(df['datetime'])
        
        # Reorder columns
        priority_cols = ['activity_id', 'datetime']
        other_cols = [c for c in df.columns if c not in priority_cols]
        df = df[priority_cols + other_cols]
        
        return df
        
    except Exception as e:
        # Log errors but don't raise - return None for failed parses
        print(f"Failed to parse activity {activity_id}: {e}")
        return None


def transform_intervals_detail_data(df):
    """Transform Intervals.icu detail data for consistency and efficiency"""
    
    # Round GPS coordinates to 6 decimal places (0.11m precision)
    if 'lat' in df.columns:
        df['lat'] = df['lat'].round(6)
    if 'lon' in df.columns:
        df['lon'] = df['lon'].round(6)
    
    # Round altitude to 1 decimal place
    if 'altitude' in df.columns:
        df['altitude'] = df['altitude'].round(1)
    
    # Ensure consistent data types
    numeric_cols = ['power', 'heart_rate', 'speed', 'cadence', 'temperature', 'distance']
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
    
    # Sort by datetime descending (newest first)
    df = df.sort_values('datetime', ascending=False)
    
    return df

def fetch_activity_intervals_data(session, base_url, activities, job_id, fields=None, store=None, refresh=False, with_report=False, offline=False):
    """The laps of every activity of the window, as one frame. `fields`: the account's INTERVAL_FIELD definitions
    (field_definitions), whose values ride on the records under their codes (2026-10-16). With a `store` (2026-10-29)
    the laps of an older, unchanged activity are taken from it instead of fetched (the same rule as the chat's), and
    every answer fetched is kept there as the API gave it; `refresh` fetches them all. With `with_report`, returns
    (frame, {window, held, fetched})."""
    
    # Filter activities with IDs
    activities_with_ids = [act for act in activities if 'id' in act]
    report = {'window': len(activities_with_ids), 'held': 0, 'fetched': 0}
    
    if not activities_with_ids:
        return (pd.DataFrame(), report) if with_report else pd.DataFrame()
    
    held = {} if (store is None or refresh) else {str(act['id']): store.get_laps(act['id']) for act in activities_with_ids if offline or store.laps_fresh(act)}
    held = {k: v for k, v in held.items() if v is not None}
    todo = [] if offline else [act for act in activities_with_ids if str(act['id']) not in held]       # from the store alone: what it lacks is not fetched
    report['held'] = len(held)
    
    def fetch_intervals_for_activity(activity):
        """Download all intervals for a single activity; (the activity, the answer or None)"""
        activity_id = activity['id']
        url = f"{base_url}/activity/{activity_id}/intervals"
        
        try:
            response = session.get(url, timeout=10)
            if response.ok:
                data = response.json()
                return activity, (data if isinstance(data, dict) else None)
            return activity, None
        except Exception as e:
            log_info(f"Error fetching intervals for activity {activity_id}: {e}")
            return activity, None
    
    # the window's laps: the store's, then what the pool fetches - kept as it comes
    answers = dict(held)
    completed = 0
    total = len(todo)
    
    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = [executor.submit(fetch_intervals_for_activity, act) 
                  for act in todo]
        
        for future in as_completed(futures):
            completed += 1
            
            # Update progress
            if job_id in intervals_jobs:
                intervals_jobs[job_id]['message'] = \
                    f'Fetching laps {completed}/{total}' + (f' ({len(held)} activities from the store)' if held else '')
            
            activity, data = future.result()
            if data is not None:
                answers[str(activity['id'])] = data
                report['fetched'] += 1
                if store is not None:
                    store.put_laps(activity, data)
    if store is not None:
        store.save()
    
    all_intervals = []
    for act in activities_with_ids:
        data = answers.get(str(act['id']))
        if data:
            all_intervals.extend(process_interval_data(data, act['id'], fields))     # the flat rows, from the answer as kept
    
    if not all_intervals:
        return (pd.DataFrame(), report) if with_report else pd.DataFrame()
    
    # Convert to DataFrame and sort
    df = pd.DataFrame(all_intervals)
    
    # Sort by activity_id and lap_number
    if 'activity_id' in df.columns and 'lap_number' in df.columns:
        df = df.sort_values(['activity_id', 'lap_number'])
    
    return (df, report) if with_report else df

def process_interval_data(data, activity_id, fields=None):
    """Transform the JSON response into multiple flat records. The four columns read by name (label, RPE, lactate,
    lap_number) are one coach's codes and stay for the routines that read them; every INTERVAL_FIELD the account
    defines rides under its own code beside them, a select as its text with the number in <code>_value (2026-10-16,
    patch 0183, docs/RIDER_PROFILE_DESIGN.md)."""
    intervals_list = []
    
    if 'icu_intervals' in data and data['icu_intervals']:
        for interval in data['icu_intervals']:
            # Create a flat record for each interval
            record = {
                'activity_id': activity_id,
                'lap_number': interval.get('LapNumber'),
                'start_time': interval.get('start_time'),
                'end_time': interval.get('end_time'),
                'start_index': interval.get('start_index'),
                'end_index': interval.get('end_index'),
                'distance': interval.get('distance'),
                'moving_time': interval.get('moving_time'),
                'elapsed_time': interval.get('elapsed_time'),
                'joules': interval.get('joules'),
                'avg_lr_balance': interval.get('avg_lr_balance'),
                'average_watts': interval.get('average_watts'),
                'average_respiration': interval.get('average_respiration'),
                'average_tidal_volume': interval.get('average_tidal_volume'),
                'average_tidal_volume_min': interval.get('average_tidal_volume_min'),
                'average_speed': interval.get('average_speed'),
                'average_heartrate': interval.get('average_heartrate'),
                'average_cadence': interval.get('average_cadence'),
                'average_torque': interval.get('average_torque'),
                'min_altitude': interval.get('min_altitude'),
                'max_altitude': interval.get('max_altitude'),
                'total_elevation_gain': interval.get('total_elevation_gain'),
                'average_gradient': interval.get('average_gradient'),
                'average_weather_temp': interval.get('average_weather_temp'),
                'average_wind_speed': interval.get('average_wind_speed'),
                'average_wind_gust': interval.get('average_wind_gust'),
                'prevailing_wind_deg': interval.get('prevailing_wind_deg'),
                'average_yaw': interval.get('average_yaw'),
                'headwind_percent': interval.get('headwind_percent'),
                'tailwind_percent': interval.get('tailwind_percent'),
                'zone': interval.get('zone'),
                'label': interval.get('TVLlabelfield'),
                'RPE': interval.get('TVLRPEfield'),
                'lactate': interval.get('Lactate'),
            }
            record.update(custom_columns(interval, fields))
            intervals_list.append(record)
    
    return intervals_list


def create_activity_summary(activities, fields=None):
    """Create comprehensive summary DataFrame from activities list. `fields`: the account's ACTIVITY_FIELD definitions,
    whose values ride on the records under their codes (2026-10-16)."""
    
    # Field mapping for summary
    summary_fields = {
        # Basic info
        'id': 'activity_id',
        'name': 'name',
        'description': 'description',           # the words beside the numbers (2026-10-13): the join needs nothing but the frames
        'tags': 'tags',
        'coach_tick': 'coach_tick',
        'paired_event_id': 'paired_event_id',
        'icu_chat_id': 'chat_id',
        'type': 'type',
        'start_date_local': 'start_date_local',
        'start_date': 'start_date_utc',
        'timezone': 'timezone',
        
        # Duration and distance
        'elapsed_time': 'elapsed_time_sec',
        'moving_time': 'moving_time_sec',
        'distance': 'distance_m',
        
        # Power metrics
        'icu_ftp': 'ftp_watts',
        'icu_weighted_avg_watts': 'normalized_power',
        'icu_average_watts': 'avg_power',
        'icu_variability_index': 'variability_index',
        'icu_efficiency_factor': 'efficiency_factor',
        'icu_rolling_cp': 'critical_power',
        'icu_rolling_w_prime': 'w_prime_joules',
        'icu_rolling_p_max': 'max_power',
        'icu_joules': 'work_joules',
        'power_load': 'power_load',
        'avg_lr_balance': 'avg_left_right_balance',
        
        # Heart rate
        'average_heartrate': 'avg_hr',
        'max_heartrate': 'max_hr',
        'lthr': 'lactate_threshold_hr',
        'athlete_max_hr': 'max_hr_setting',     # the settings in force that day (2026-10-16, with the rider profile): the max HR, the power meter's FTP, the zone bounds
        'icu_pm_ftp': 'pm_ftp_watts',
        'icu_resting_hr': 'resting_hr',
        'hr_load': 'hr_load',
        
        # Training metrics
        'icu_training_load': 'training_load',
        'icu_atl': 'acute_training_load',
        'icu_ctl': 'chronic_training_load',
        'trimp': 'trimp',
        'strain_score': 'strain_score',
        'session_rpe': 'session_rpe',
        'icu_intensity': 'intensity',
        
        # Speed/Pace
        'average_speed': 'avg_speed_mps',
        'max_speed': 'max_speed_mps',
        'pace': 'pace',
        'gap': 'grade_adjusted_pace',
        'pace_load': 'pace_load',
        
        # Elevation
        'total_elevation_gain': 'elevation_gain_m',
        'total_elevation_loss': 'elevation_loss_m',
        'average_altitude': 'avg_altitude_m',
        'min_altitude': 'min_altitude_m',
        'max_altitude': 'max_altitude_m',
        
        # Cadence and dynamics
        'average_cadence': 'avg_cadence',
        'average_stride': 'avg_stride_length',
        
        # Nutrition and physiology
        'calories': 'calories',
        'carbs_used': 'carbs_used_g',
        'carbs_ingested': 'carbs_ingested_g',
        'icu_weight': 'athlete_weight_kg',
        
        # Feel and RPE
        'icu_rpe': 'rpe',
        'feel': 'feel_score',
        'perceived_exertion': 'perceived_exertion',
        
        # Weather (if available)
        'average_weather_temp': 'weather_temp_c',
        'min_weather_temp': 'min_weather_temp_c',
        'max_weather_temp': 'max_weather_temp_c',
        'average_wind_speed': 'wind_speed_mps',
        'average_wind_gust': 'wind_gust_mps',
        'headwind_percent': 'headwind_percent',
        'tailwind_percent': 'tailwind_percent',
        
        # Metadata
        'source': 'data_source',
        'device_name': 'device_name',
        'power_meter': 'power_meter_name',
        'trainer': 'is_trainer',
        'race': 'is_race',
        'commute': 'is_commute',
        'sub_type': 'sub_type',
        
        # Performance metrics
        'decoupling': 'aerobic_decoupling',
        'polarization_index': 'polarization_index',
        'compliance': 'workout_compliance',
        
        # Additional fields
        'gear': 'gear_name',
        'external_id': 'external_id',
        'strava_id': 'strava_id'
    }
    
    summary_data = []
    for activity in activities:
        row = {}
        
        # Extract standard fields
        for api_field, df_field in summary_fields.items():
            if api_field in activity and activity[api_field] is not None:
                value = activity[api_field]
                
                # Handle special cases
                if api_field == 'gear' and isinstance(value, dict):
                    value = value.get('name', '')
                elif api_field == 'tags' and isinstance(value, list):
                    value = '|'.join(str(t) for t in value) if value else None
                elif api_field == 'description':
                    value = plain_text(value) or None
                elif 'date' in api_field:
                    try:
                        value = pd.to_datetime(value)
                    except:
                        pass
                        
                row[df_field] = value
        
        # the account's activity fields under their codes, a select as its text with the number beside it (2026-10-16)
        row.update(custom_columns(activity, fields))
        
        # The zone bounds in force that day (2026-10-16): the record's lists, pipe-joined - a change of zones between
        # loads is in the file itself
        for api_field, df_field in (('icu_power_zones', 'power_zones'), ('icu_hr_zones', 'hr_zones'), ('pace_zones', 'pace_zones')):
            if isinstance(activity.get(api_field), list) and activity[api_field]:
                row[df_field] = '|'.join(str(v) for v in activity[api_field])
        
        # Add zone times if available
        if 'icu_zone_times' in activity and activity['icu_zone_times']:
            for zone in activity['icu_zone_times']:
                if isinstance(zone, dict):
                    zone_id = zone.get('id', '')
                    zone_secs = zone.get('secs', 0)
                    if zone_id:
                        row[f'zone_{zone_id}_sec'] = zone_secs
        
        # Add HR zone times if available
        if 'icu_hr_zone_times' in activity and isinstance(activity['icu_hr_zone_times'], list):
            for i, secs in enumerate(activity['icu_hr_zone_times']):
                if secs:
                    row[f'hr_zone_{i+1}_sec'] = secs
        
        # Add pace zone times if available
        if 'pace_zone_times' in activity and isinstance(activity['pace_zone_times'], list):
            for i, secs in enumerate(activity['pace_zone_times']):
                if secs:
                    row[f'pace_zone_{i+1}_sec'] = secs
        
        summary_data.append(row)
    
    df = pd.DataFrame(summary_data)
    
    # Remove columns with no data
    df = df.dropna(axis=1, how='all')
    
    # Sort by date
    if 'start_date_local' in df.columns:
        df['start_date_local'] = pd.to_datetime(df['start_date_local'])
        df = df.sort_values('start_date_local', ascending=False)
    
    return df


def fetch_wellness_records(session, base_url, start_date, end_date):
    """The wellness log of a window as the API gives it (one call): (records, '') or ([], a sentence saying why not)."""
    try:
        response = get_with_retry(session, f"{base_url}/athlete/0/wellness", params={'oldest': start_date, 'newest': end_date}, timeout=60)
        response.raise_for_status()
        data = response.json()
        return (data if isinstance(data, list) else []), ''
    except Exception as e:                                  # noqa: BLE001
        log_info(f"Error fetching wellness data: {e}")
        return [], f"the wellness log could not be fetched ({type(e).__name__}: {str(e)[:120]})"


def wellness_frame(records, fields=None):
    """The wellness file's frame from the records (2026-10-29: the store's window, merged from every load): the day
    as `date`, newest first, every column with data. `fields`: the account's INPUT_FIELD definitions - every one rides
    under its code already (the frame is the records); a select's column becomes its text, with the number in
    <code>_value (2026-10-16)."""
    if not records:
        return pd.DataFrame()
    df = pd.DataFrame(records)
    
    # Rename 'id' to 'date'
    if 'id' in df.columns:
        df.rename(columns={'id': 'date'}, inplace=True)
        df['date'] = pd.to_datetime(df['date'])
    df = decode_select_columns(df, fields)
    
    # Remove columns with no data
    df = df.dropna(axis=1, how='all')
    
    # Sort by date (newest first)
    if 'date' in df.columns:
        df = df.sort_values('date', ascending=False)
    
    return df


def fetch_wellness_data(session, base_url, start_date, end_date, with_records=False, fields=None):
    """Fetch wellness data from Intervals.icu, as a frame (the loader goes through the store since 2026-10-29; this
    stays for callers that want one call's answer as a frame). With `with_records`, returns (frame, the records)."""
    records, _failed = fetch_wellness_records(session, base_url, start_date, end_date)
    df = wellness_frame(records, fields)
    return (df, records) if with_records else df


def decode_select_columns(df, fields):
    """A frame whose columns are the records' keys: each select the account defines becomes its text, with the number
    in <code>_value beside it (when the options carry numbers); other fields are already under their codes."""
    for code, (_name, ftype, pairs) in (fields or {}).items():
        if ftype != 'select' or not pairs or code not in df.columns:
            continue
        decoded = [decode_select(v, pairs) for v in df[code]]
        df[code] = [t for t, _n in decoded]
        if any(n is not None for _t, n in decoded):
            df[f'{code}_value'] = [n for _t, n in decoded]
    return df


# ----------------------------------------------------------------------------------------------------------------
# The context (2026-10-13, docs/CONTEXT_DESIGN.md §3.1, §4 F1): the words written beside the data, one row per
# passage - a message under an activity, the activity's own note, the day's wellness comment, a calendar note,
# a planned workout's prose, an illness or race entry, a tag, a coach's tick, a custom text or select field -
# dated, with its author and kind, as a file of the load beside the summary and wellness files.
# ----------------------------------------------------------------------------------------------------------------
CONTEXT_STATUS_CATEGORIES = ('SICK', 'INJURED', 'HOLIDAY', 'RACE_A', 'RACE_B', 'RACE_C', 'SEASON_START', 'TARGET')
CONTEXT_KIND_ORDER = ('status', 'day_note', 'plan_note', 'activity_note', 'activity_message', 'activity_private_note',
                      'wellness_note', 'custom_field', 'coach_tick', 'tag')
CONTEXT_COLUMNS = ['id', 'kind', 'date', 'time', 'end_date', 'activity_id', 'event_id', 'source_id', 'author_id',
                   'author_name', 'author_role', 'private', 'lang', 'text', 'text_en', 'chars', 'activity_date', 'copy_of']
# a passage on an activity carries the activity's own day beside the day it was written (2026-10-18: one message in seven
# was written a day or more after the activity it is about, and "today" in it is the activity's day); a text of at least
# COPY_MIN_CHARS that repeats an earlier passage word for word carries that passage's id (a workout description copied
# into the activity, a plan note used again) - the words are the earlier passage's, not a second writing of them
COPY_MIN_CHARS = 80
_HTML_TAG_RE = re.compile(r'<[^>]+>')
# a planned workout's structured step lines ("-10m 220w", "2x -10s CZSS sprint", "-3h40m CZEE", "10m 60%"): a
# line that begins with an optional repeat and a duration or distance; the structure is in workout_doc. A bare
# repeat count on a line of its own ("4x", the head of a block of steps) is structure too (2026-10-15: live plan
# notes read "Endurance: 4x | 4x" once the steps under it were dropped).
_STEP_LINE_RE = re.compile(r'^\s*(?:(?:\d+\s*[x\u00d7]\s*)?-?\s*\d+(?:[.,]\d+)?\s*(?:(?:s|sec|secs|m|min|mins|h|hr|hrs|km|mi|w)(?:\d+\s*(?:m|min|mins|s|sec|secs|\'|"))?\b|[\'"])|\d+\s*[x\u00d7]\s*$)', re.I)
_COACH_TICK_DEFAULT = {1: 'WTF?', 2: 'Not great', 3: 'Seen', 4: 'Good', 5: 'Amazing'}


def plain_text(value):
    """A passage as plain text: HTML stripped (imported race events carry <p><strong>...</strong></p>), entities
    unescaped, whitespace normalised; '' for None."""
    import html as _html
    s = str(value or '')
    if '<' in s and '>' in s:
        s = _HTML_TAG_RE.sub(' ', s.replace('</p>', '\n').replace('<br>', '\n').replace('<br/>', '\n').replace('<li>', '\n- '))
    s = _html.unescape(s)
    lines = [' '.join(ln.split()) for ln in s.replace('\r', '\n').split('\n')]
    return '\n'.join(ln for ln in lines if ln).strip()


def _is_step_line(line):
    return bool(_STEP_LINE_RE.match(line))


def plan_prose(description):
    """A planned workout's description without its structured step lines: the prose that remains ('' when the
    description is steps alone). An activity's own note that is only steps is treated the same."""
    text = plain_text(description)
    kept = [ln for ln in text.split('\n') if ln.strip() and not _is_step_line(ln)]
    return '\n'.join(kept).strip()


def _local_day_time(value, tz_name=None):
    """A date-time string from the API as (local day, HH:MM): a UTC or offset-bearing stamp is moved into the
    subject's time zone when one is known; a naive stamp is taken as local."""
    s = str(value or '').strip()
    if not s:
        return '', ''
    try:
        ts = pd.to_datetime(s)
        if ts.tzinfo is not None and tz_name:
            ts = ts.tz_convert(tz_name)
        return ts.strftime('%Y-%m-%d'), ts.strftime('%H:%M')
    except Exception:                                   # noqa: BLE001
        return s[:10], (s[11:16] if len(s) >= 16 and s[10] == 'T' else '')


def _inclusive_end(start_local, end_local):
    """The API's end_date_local is exclusive (a one-day event ends at 00:00 the next day): the last day of the
    span, or '' for a one-day entry."""
    try:
        a = pd.to_datetime(str(start_local)[:10]).normalize()
        b = pd.to_datetime(str(end_local)).normalize()
        if b <= a + timedelta(days=1):
            return ''
        return (b - timedelta(days=1)).strftime('%Y-%m-%d')
    except Exception:                                   # noqa: BLE001
        return ''


def _custom_text_fields(custom_items):
    """The custom fields whose values are words: {code: (name, type)} for INPUT_FIELD (the wellness form) and
    ACTIVITY_FIELD items of type text or select. Values ride on the records under the item's content.code."""
    out = {'wellness': {}, 'activity': {}}
    for it in custom_items or []:
        c = it.get('content') if isinstance(it.get('content'), dict) else {}
        code, ftype = c.get('code'), str(c.get('type') or '').lower()
        if not code or ftype not in ('text', 'select'):
            continue
        if it.get('type') == 'INPUT_FIELD':
            out['wellness'][code] = (it.get('name') or code, ftype)
        elif it.get('type') == 'ACTIVITY_FIELD':
            out['activity'][code] = (it.get('name') or code, ftype)
    return out


def fetch_calendar(session, base_url, start_date, end_date):
    """The calendar of a window, every category (one call); (events, '') or ([], a sentence saying why not)."""
    try:
        r = get_with_retry(session, f"{base_url}/athlete/0/events", params={'oldest': start_date, 'newest': end_date}, timeout=60)
        r.raise_for_status()
        return (r.json() or []), ''
    except Exception as e:                                  # noqa: BLE001
        return [], f"the calendar entries could not be fetched ({type(e).__name__}: {str(e)[:120]})"


PLAN_COLUMNS = ['event_id', 'date', 'name', 'type', 'author_id', 'activity_id', 'compliance', 'planned_duration_sec', 'planned_load',
                'planned_distance_m', 'load_target', 'time_target', 'distance_target', 'prose', 'steps', 'workout_doc', 'availability', 'tags']


def planned_workouts_frame(events, activities):
    """The planned workouts of a window as a table (2026-10-15): one row per WORKOUT entry on the calendar - its day,
    name and sport, who set it, the activity it was paired with (and that activity's compliance, as Intervals scores
    it), the plan's numbers (duration, load, distance, the targets), the prose, the step lines as written (the lines
    the context's plan_note leaves out) and the structured workout as JSON. A planned workout with no paired activity
    is one that was not done - the skipped sessions are the rows with an empty activity_id."""
    paired, compliance = {}, {}
    for act in activities or []:
        if isinstance(act, dict) and act.get('paired_event_id') is not None:
            paired[str(act['paired_event_id'])] = str(act.get('id') or '')
            compliance[str(act['paired_event_id'])] = act.get('compliance')
    rows = []
    for ev in events or []:
        if not isinstance(ev, dict) or str(ev.get('category') or '') != 'WORKOUT':
            continue
        eid = str(ev.get('id') or '')
        text = plain_text(ev.get('description'))
        steps = [ln.strip() for ln in text.split('\n') if ln.strip() and _is_step_line(ln)]
        doc = ev.get('workout_doc')
        avail = str(ev.get('training_availability') or '')
        rows.append({'event_id': eid, 'date': str(ev.get('start_date_local') or '')[:10], 'name': plain_text(ev.get('name')), 'type': str(ev.get('type') or ''),
                     'author_id': str(ev.get('created_by_id') or ''), 'activity_id': paired.get(eid, ''), 'compliance': compliance.get(eid),
                     'planned_duration_sec': ev.get('moving_time'), 'planned_load': ev.get('icu_training_load'), 'planned_distance_m': ev.get('distance'),
                     'load_target': ev.get('load_target'), 'time_target': ev.get('time_target'), 'distance_target': ev.get('distance_target'),
                     'prose': plan_prose(ev.get('description')), 'steps': '\n'.join(steps),
                     'workout_doc': json.dumps(doc, ensure_ascii=False) if doc not in (None, '', {}, []) else '',
                     'availability': '' if avail in ('', 'NORMAL') else avail, 'tags': '|'.join(str(t) for t in (ev.get('tags') or []))})
    df = pd.DataFrame(rows, columns=PLAN_COLUMNS)
    if len(df):
        df = df.sort_values(['date', 'event_id']).reset_index(drop=True)
    return df


def fetch_context_rows(session, base_url, activities, wellness_records, start_date, end_date, job_id=None, athlete=None, store=None, refresh=False,
                       events=None, events_failed='', offline=False, coach_ids=None):
    """The passages of a window (docs/CONTEXT_DESIGN.md §3.1). `activities` is the window's activity list as the API
    returned it; `wellness_records` the wellness JSON (a list of dicts, one per day); `athlete` the subject's record
    (GET /athlete/0: id, timezone, coach_ticks, custom_items) or None. Calls made here: the calendar events once, the
    messages of every activity with a chat (one call each), one chat's members for the roles. With a `store`
    (2026-10-15) the chat of an older, unchanged activity is taken from it instead of fetched, and every chat fetched
    is kept there; `refresh` fetches them all. With `events` (the calendar the loader fetched already, 2026-10-15) the
    calendar is not fetched again (`events_failed` is its failure sentence, if any). Returns (rows, report) where
    report = {'passages': n, 'kinds': {...}, 'calls': n, 'messages_reused': n, 'failed': [...]} and a failed call is a sentence."""
    rows, failed, calls = [], [], 0
    athlete = athlete or {}
    subject_id = str(athlete.get('id') or '')
    tz_name = athlete.get('timezone') or None
    ticks = {t.get('id'): t.get('text') for t in (athlete.get('coach_ticks') or []) if isinstance(t, dict) and t.get('id') is not None}
    custom = _custom_text_fields(athlete.get('custom_items') or [])
    act_days = {str(a.get('id') or ''): _local_day_time(a.get('start_date_local'))[0] for a in activities or [] if isinstance(a, dict)}

    def progress(msg):
        if job_id and job_id in intervals_jobs:
            intervals_jobs[job_id]['message'] = msg

    def add(kind, date, text, **extra):
        text = (plain_text(text) if kind != 'plan_note' else (text or '')).strip()
        if not text or not date:
            return
        row = {k: '' for k in CONTEXT_COLUMNS}
        row.update({'kind': kind, 'date': date[:10], 'text': text, 'chars': len(text), 'private': False})
        row.update(extra)
        if row.get('activity_id') and not row.get('activity_date'):
            row['activity_date'] = act_days.get(str(row['activity_id']), '')
        rows.append(row)

    def role_of(author_id, coach_ids):
        a = str(author_id or '')
        if a and a == subject_id:
            return 'subject'
        return 'coach' if a in coach_ids else 'other'

    # --- who is a coach: one chat's members by role or flag (the same coaching group for every activity), fetched
    # first so the calendar's authors are told apart too - and, since a live load (2026-10-14) marked every coach
    # 'other', whoever created the planned workouts on the calendar and is not the subject
    with_chat = [a for a in activities or [] if isinstance(a, dict) and a.get('icu_chat_id') is not None]
    coach_ids, roles_seen = set(str(c) for c in (coach_ids or [])), {}
    if with_chat and not offline:                            # from the store alone (2026-10-29): the coaches as the record kept them
        try:
            calls += 1
            r = session.get(f"{base_url}/chats/{with_chat[0]['icu_chat_id']}", timeout=30)
            r.raise_for_status()
            for m in (r.json() or {}).get('members') or []:
                if not isinstance(m, dict):
                    continue
                roles_seen[str(m.get('athlete_id') or '')] = f"{m.get('role')}{'/coach' if m.get('coach') else ''}"
                if (m.get('role') == 'COACH' or m.get('coach')) and m.get('athlete_id'):
                    coach_ids.add(str(m['athlete_id']))
        except Exception as e:                              # noqa: BLE001
            failed.append(f"the chat's members could not be fetched ({type(e).__name__}); the coaches are told by the plan's authors alone")

    # --- the calendar: notes, the plans' prose, the status entries, the events' tags -----------------------------
    paired = {}                                             # event id -> activity id (the activity's paired_event_id)
    for act in activities or []:
        if isinstance(act, dict) and act.get('paired_event_id') is not None:
            paired[str(act['paired_event_id'])] = str(act.get('id') or '')
    if events is None:
        progress('Fetching calendar entries...')
        calls += 1
        events, events_failed = fetch_calendar(session, base_url, start_date, end_date)
    if events_failed:
        failed.append(events_failed)
    events = events or []
    for ev in events:                                       # the plan's authors are coaches (the subject's own workouts aside)
        if isinstance(ev, dict) and str(ev.get('category') or '') in ('WORKOUT', 'PLAN') and ev.get('created_by_id') and str(ev['created_by_id']) != subject_id:
            coach_ids.add(str(ev['created_by_id']))
    for ev in events:
        if not isinstance(ev, dict):
            continue
        cat = str(ev.get('category') or '')
        day = str(ev.get('start_date_local') or '')[:10]
        end = _inclusive_end(ev.get('start_date_local'), ev.get('end_date_local')) if ev.get('end_date_local') else ''
        eid = str(ev.get('id') or '')
        common = dict(event_id=eid, source_id=eid, author_id=str(ev.get('created_by_id') or ''), author_name='',
                      author_role=role_of(ev.get('created_by_id'), coach_ids), private=bool(ev.get('hide_from_athlete')), end_date=end)
        name, desc = plain_text(ev.get('name')), ev.get('description')
        if cat == 'NOTE':
            body = plain_text(desc)
            add('day_note', day, (name + ('\n' + body if body and body != name else '')) if name else body, **common)
        elif cat == 'WORKOUT':
            prose = plan_prose(desc)
            if prose:
                add('plan_note', day, (name + ': ' + prose) if name else prose, activity_id=paired.get(eid, ''), **common)
        elif cat in CONTEXT_STATUS_CATEGORIES:
            body = plain_text(desc)
            add('status', day, cat + (': ' + name if name else '') + (('\n' + body) if body and body != name else ''), **common)
        for tag in ev.get('tags') or []:
            add('tag', day, str(tag), **dict(common, source_id=f"{eid}#{tag}"))

    # --- the activities: their own notes, tags, ticks, custom fields -------------------------------------------
    for act in activities or []:
        if not isinstance(act, dict):
            continue
        aid = str(act.get('id') or '')
        day, _t = _local_day_time(act.get('start_date_local'))
        own = dict(activity_id=aid, author_id=subject_id, author_name='', author_role='subject')
        note = plan_prose(act.get('description'))           # a note that is only a workout structure is not a note
        if note:
            add('activity_note', day, note, source_id=aid, **own)
        for tag in act.get('tags') or []:
            add('tag', day, str(tag), source_id=f"{aid}#{tag}", **own)
        tick = act.get('coach_tick')
        if tick is not None:
            try:
                tv = int(tick)
                wording = ticks.get(tv) or _COACH_TICK_DEFAULT.get(tv) or ''
                add('coach_tick', day, f"coach tick {tv} of 5" + (f": {wording}" if wording else ''), source_id=f"{aid}#tick",
                    activity_id=aid, author_id='', author_name='', author_role='coach')
            except (TypeError, ValueError):
                pass
        for code, (fname, ftype) in custom['activity'].items():
            val = act.get(code)
            if val not in (None, '', []):
                add('custom_field', day, f"{fname}: {val}", source_id=f"{aid}#{code}", **own)

    # --- the wellness entries: the day's comment, custom text and select fields --------------------------------
    for w in wellness_records or []:
        if not isinstance(w, dict):
            continue
        day = str(w.get('id') or w.get('date') or '')[:10]
        own = dict(author_id=subject_id, author_name='', author_role='subject')
        if w.get('comments'):
            add('wellness_note', day, w.get('comments'), source_id=day, **own)
        for code, (fname, ftype) in custom['wellness'].items():
            val = w.get(code)
            if val not in (None, '', []):
                add('custom_field', day, f"{fname}: {val}", source_id=f"{day}#{code}", **own)

    # --- the messages under activities with a chat: fetched for a recent or changed activity, from the store for
    # an older unchanged one (its chat has settled; a refresh fetches every one again) -----------------------------
    reused = 0
    for i, act in enumerate(with_chat, 1):
        aid = str(act.get('id') or '')
        msgs = None
        if store is not None and not refresh and (offline or store.messages_fresh(act)):
            msgs = store.get_messages(aid)
            if msgs is not None:
                reused += 1
        if msgs is None and offline:                        # from the store alone: a chat the store lacks is not fetched
            failed.append(f"the chat of activity {aid} is not in the store")
            continue
        if msgs is None:
            progress(f'Fetching messages {i}/{len(with_chat)}...' + (f' ({reused} from the store)' if reused else ''))
            try:
                calls += 1
                r = session.get(f"{base_url}/activity/{aid}/messages", params={'limit': 100}, timeout=30)
                r.raise_for_status()
                msgs = r.json() or []
            except Exception as e:                              # noqa: BLE001
                failed.append(f"the messages of activity {aid} could not be fetched ({type(e).__name__})")
                continue
            if store is not None and isinstance(msgs, list):
                store.put_messages(act, msgs)
        for m in msgs:
            if not isinstance(m, dict) or m.get('deleted') or m.get('type') not in ('TEXT', 'NOTE'):
                continue
            day, hhmm = _local_day_time(m.get('created'), tz_name)
            add('activity_message' if m.get('type') == 'TEXT' else 'activity_private_note', day, m.get('content'),
                time=hhmm, activity_id=aid, source_id=str(m.get('id') or ''), author_id=str(m.get('athlete_id') or ''),
                author_name=str(m.get('name') or ''), author_role=role_of(m.get('athlete_id'), coach_ids),
                private=(m.get('type') == 'NOTE'))

    # --- order and ids: by day, then time, then kind, then source id; C.1 ... C.n stable for the load -----------
    order = {k: i for i, k in enumerate(CONTEXT_KIND_ORDER)}
    rows.sort(key=lambda r: (r['date'], r.get('time') or '', order.get(r['kind'], 99), str(r.get('source_id'))))
    for n, r in enumerate(rows, 1):
        r['id'] = f"C.{n}"
    mark_copies(rows)
    kinds = {}
    for r in rows:
        kinds[r['kind']] = kinds.get(r['kind'], 0) + 1
    return rows, {'passages': len(rows), 'kinds': kinds, 'calls': calls, 'messages_reused': reused, 'failed': failed,
                  'activities_with_chat': len(with_chat), 'subject_id': subject_id, 'coach_ids': sorted(coach_ids), 'chat_roles': roles_seen}


def mark_copies(rows, min_chars=COPY_MIN_CHARS):
    """Mark each passage whose text (whitespace normalised, at least min_chars long) repeats an earlier passage's word
    for word with that passage's id in copy_of; the first writing keeps copy_of empty. Rows in their final order."""
    first = {}
    for r in rows:
        t = re.sub(r'\s+', ' ', str(r.get('text') or '')).strip()
        if len(t) < min_chars:
            continue
        if t in first:
            r['copy_of'] = first[t]
        else:
            first[t] = r['id']
    return rows


def context_frame(rows):
    """The context table as a DataFrame with the columns of §3.1 in order (empty when there are no rows)."""
    return pd.DataFrame(rows, columns=CONTEXT_COLUMNS)


# ----------------------------------------------------------------------------------------------------------------
# The rider profile (2026-10-16, docs/RIDER_PROFILE_DESIGN.md): the settings the data is read against - the subject's
# measurements, the thresholds and zones per sport, the custom zone sets and the custom fields' meanings - as one
# long-form file of the load, and the time in the custom zones per activity as another. Everything is the account's
# own: the rows are the record's keys and the custom items it defines, so an account without custom items gets the
# standard rows alone and nothing here names one coach's fields. A whitelist, never the record minus a few fields:
# the record carries the e-mail, the names, the Strava id and the API key itself.
# ----------------------------------------------------------------------------------------------------------------
PROFILE_COLUMNS = ['section', 'sport_types', 'key', 'value', 'unit', 'low', 'high', 'note']
ZONE_TIMES_COLUMNS = ['activity_id', 'start_date_local', 'type', 'set_code', 'set_name', 'stream', 'zone_id', 'zone_name', 'low', 'high', 'secs']
_PROFILE_SPORT_KEYS = (('ftp', 'W'), ('indoor_ftp', 'W'), ('lthr', 'bpm'), ('max_hr', 'bpm'), ('threshold_pace', 'm/s'), ('w_prime', 'J'), ('p_max', 'W'),
                       ('sweet_spot_min', '%FTP'), ('sweet_spot_max', '%FTP'))
_PROFILE_MODEL_KEYS = (('criticalPower', 'model_cp', 'W'), ('wPrime', 'model_w_prime', 'J'), ('pMax', 'model_p_max', 'W'), ('ftp', 'model_ftp', 'W'))
_FIELD_ITEM_FILES = {'INTERVAL_FIELD': 'the intervals file', 'INPUT_FIELD': 'the wellness file', 'ACTIVITY_FIELD': 'the summary file'}
# The platform's subjective wellness scales (2026-10-18): 1 to 4, a bigger number worse - the developer turned sleep quality,
# mood and motivation round in October 2020 "so a bigger number is worse", to match soreness, fatigue and stress (the
# Intervals.icu forum, threads 1504 and 19416), and our probe of the live account agrees (stress at 1 on 113 of 116 days,
# injury on 101, motivation on all). The labels changed with that turn, so a row carries the direction, not the labels.
# Nothing told the analyst which end was good: a run read sleep quality the wrong way round, another refused to read it.
_WELLNESS_SCALE_KEYS = ('sleepQuality', 'soreness', 'fatigue', 'stress', 'mood', 'motivation', 'injury')
_WELLNESS_SCALE_NOTE = "the wellness file's subjective scales, by the platform's convention: a bigger number is worse, 1 the good end"


def _num(value):
    """A number as it is, or None for anything else (the record keeps None for a setting that is not set)."""
    return value if isinstance(value, (int, float)) and not isinstance(value, bool) else None


def option_pairs(options):
    """A select item's options as [(value, text)]: the API keeps them as {value, text, ...} objects; an older or a
    hand-made definition may keep bare texts, which stand for themselves."""
    out = []
    for o in options or []:
        if isinstance(o, dict):
            if o.get('text') is None and o.get('value') is None:
                continue
            out.append((o.get('value'), str(o.get('text') if o.get('text') is not None else o.get('value'))))
        elif o is not None:
            out.append((o, str(o)))
    return out


def _option_text(pairs):
    """The options as a reader meets them in a note: '1 Recovery | 2 Endurance', or 'None | Mild' for bare texts."""
    parts = []
    for v, t in pairs:
        n = _num(v)
        tag = str(int(n)) if n is not None and float(n).is_integer() else (str(v) if v is not None else '')
        parts.append(f"{tag} {t}".strip() if tag and tag != t else t)
    return ' | '.join(parts)


def field_definitions(custom_items, item_type):
    """The account's custom fields of one kind as {code: (name, type, option pairs)} - INTERVAL_FIELD for the interval
    records, INPUT_FIELD for the wellness records, ACTIVITY_FIELD for the activity records (2026-10-16, patch 0183).
    The values ride on the records under the code; a select's are decoded with the pairs."""
    out = {}
    for it in custom_items or []:
        c = it.get('content') if isinstance(it, dict) and isinstance(it.get('content'), dict) else None
        if not c or it.get('type') != item_type or not c.get('code'):
            continue
        ftype = str(c.get('type') or '').lower()
        out[str(c['code'])] = (str(it.get('name') or c['code']), ftype, option_pairs(c.get('options')) if ftype == 'select' else [])
    return out


def decode_select(value, pairs):
    """A select's value as (text, number): the option's text for its number, the number for its text (the API returns
    the text; a number entered by hand is read too); a value outside the options is kept as text with no number; a
    select whose options are bare texts has no numbers."""
    if value is None or (isinstance(value, float) and value != value):
        return None, None
    n_value = _num(value)
    for v, t in pairs:
        n = _num(v)
        if n is not None and n_value is not None and float(n_value) == float(n):
            return t, n
    for v, t in pairs:
        if str(value) == t:
            return t, _num(v)
    return str(value), None


def custom_columns(record, fields):
    """The custom fields' values of one record as columns: the code's column with the value - a select's option text -
    and `<code>_value` with a select's number, for the codes the account defines that carry a value on the record."""
    out = {}
    for code, (_name, ftype, pairs) in (fields or {}).items():
        if not isinstance(record, dict) or record.get(code) is None:
            continue
        if ftype == 'select' and pairs:
            text, number = decode_select(record[code], pairs)
            out[code] = text
            if number is not None:
                out[f'{code}_value'] = number
        else:
            out[code] = record[code]
    return out


def _zone_rows(sport_types, prefix, bounds, names, unit, note_top=''):
    """One row per zone from the record's upper bounds: a zone runs from the bound before it (0 for the first) to its
    own; a bound of 999 is the open top."""
    rows, low = [], 0
    for i, b in enumerate(bounds or [], 1):
        b = _num(b)
        if b is None:
            continue
        name = str(names[i - 1]) if names and i - 1 < len(names) and names[i - 1] is not None else ''
        top = b >= 999
        note = name + (' · the open top' if top else '')
        if i == 1 and note_top:
            note = (note + ' · ' if note else '') + note_top
        rows.append({'section': 'zone', 'sport_types': sport_types, 'key': f'{prefix}_{i}', 'value': b, 'unit': unit, 'low': low, 'high': '' if top else b, 'note': note})
        low = b
    return rows


def _custom_items_of(athlete, item_type):
    return [it for it in (athlete or {}).get('custom_items') or [] if isinstance(it, dict) and it.get('type') == item_type and isinstance(it.get('content'), dict)]


def profile_frame(athlete, today=None):
    """The profile as a long-form table (PROFILE_COLUMNS): the subject's measurements (section `subject`), the thresholds
    per sport group (`sport`), the standard zones with their bounds (`zone`), the custom zone sets (`custom_zone`, one
    row per zone, keyed `set:zone`), the custom fields' meanings (`custom_field`, keyed by the code the values ride
    under in the other files) and the subjective wellness scales the account tracks, with the end that is good (`scale`).
    Nothing identifying: the date of birth becomes an age."""
    a = athlete if isinstance(athlete, dict) else {}
    rows = []
    weight = _num(a.get('icu_weight')) if _num(a.get('icu_weight')) is not None else _num(a.get('weight'))
    if weight is not None:
        rows.append({'section': 'subject', 'key': 'weight', 'value': weight, 'unit': 'kg', 'note': "the record's current weight; the daily weight is in the wellness file"})
    if _num(a.get('height')) is not None:
        # the record keeps the height in metres whatever the display preference says (2026-10-16: a profile read "1.9 CM")
        rows.append({'section': 'subject', 'key': 'height', 'value': a['height'], 'unit': 'm', 'note': ''})
    if _num(a.get('icu_resting_hr')) is not None:
        rows.append({'section': 'subject', 'key': 'resting_hr', 'value': a['icu_resting_hr'], 'unit': 'bpm', 'note': "the record's resting HR; the daily one is in the wellness file"})
    dob = str(a.get('icu_date_of_birth') or '')[:10]
    if re.match(r'^\d{4}-\d{2}-\d{2}$', dob):
        try:
            d = datetime.strptime(dob, '%Y-%m-%d').date()
            t = today or datetime.now(timezone.utc).date()
            age = t.year - d.year - ((t.month, t.day) < (d.month, d.day))
            rows.append({'section': 'subject', 'key': 'age', 'value': age, 'unit': 'years', 'note': 'from the date of birth, which stays out of the file'})
        except ValueError:
            pass
    for key in ('sex', 'timezone'):
        if a.get(key) not in (None, ''):
            rows.append({'section': 'subject', 'key': key, 'value': str(a[key]), 'unit': '', 'note': ''})
    # the subjective wellness scales the account tracks (its form's `icu_wellness_keys`), with the platform's direction -
    # an account that tracks none has no row (2026-10-18)
    tracked = [str(k) for k in (a.get('icu_wellness_keys') or []) if str(k) in _WELLNESS_SCALE_KEYS]
    scale_rows = [{'section': 'scale', 'key': k, 'value': '1-4', 'unit': '', 'low': 1, 'high': 4, 'note': _WELLNESS_SCALE_NOTE}
                  for k in dict.fromkeys(tracked)]
    zones_by_id = {str(it.get('id')): it for it in _custom_items_of(a, 'ZONES')}
    fields_by_id = {str(it.get('id')): it for it in _custom_items_of(a, 'INTERVAL_FIELD') + _custom_items_of(a, 'INPUT_FIELD') + _custom_items_of(a, 'ACTIVITY_FIELD')}
    set_sports, field_sports = {}, {}
    for group in a.get('sportSettings') or []:
        if not isinstance(group, dict):
            continue
        types = '|'.join(str(t) for t in (group.get('types') or []) if t)
        for key, unit in _PROFILE_SPORT_KEYS:
            if _num(group.get(key)) is None or (key.startswith('sweet_spot') and not group[key]):     # a sweet spot of 0 is not set
                continue
            rows.append({'section': 'sport', 'sport_types': types, 'key': key, 'value': group[key], 'unit': unit, 'note': ''})
        model = group.get('mmp_model') if isinstance(group.get('mmp_model'), dict) else {}
        for mkey, key, unit in _PROFILE_MODEL_KEYS:
            if _num(model.get(mkey)) is not None:
                rows.append({'section': 'sport', 'sport_types': types, 'key': key, 'value': model[mkey], 'unit': unit,
                             'note': "from the power-duration model fitted on the record (mmp_model); model_ftp is its estimate of the FTP"})
        ftp = _num(group.get('ftp'))
        rows += _zone_rows(types, 'hr_zone', group.get('hr_zones'), group.get('hr_zone_names'), 'bpm',
                           "the bounds are the record's upper bounds: a zone runs from the one before up to its own")
        prows = _zone_rows(types, 'power_zone', group.get('power_zones'), group.get('power_zone_names'), '%FTP',
                           "percent of the FTP; a zone runs from the bound before up to its own, 999 is the open top")
        for r in prows:
            if ftp:
                lo, hi = round(float(r['low']) * ftp / 100), (round(float(r['high']) * ftp / 100) if r['high'] != '' else '')
                r['note'] = (r['note'] + ' · ' if r['note'] else '') + (f"{lo}-{hi} W" if hi != '' else f"over {lo} W") + f" at FTP {ftp}"
        rows += prows
        rows += _zone_rows(types, 'pace_zone', group.get('pace_zones'), group.get('pace_zone_names'), '%threshold_pace',
                           "percent of the threshold pace; a zone runs from the bound before up to its own")
        for zid in group.get('custom_zones_ids') or []:
            set_sports.setdefault(str(zid), []).append(types)
        for fid in list(group.get('custom_field_ids') or []) + list(group.get('activity_field_ids') or []):
            field_sports.setdefault(str(fid), []).append(types)
    for zid, it in zones_by_id.items():
        c = it['content']
        set_code, set_name = str(c.get('code') or it.get('name') or zid), str(it.get('name') or c.get('name') or c.get('code') or zid)
        stream = str(c.get('stream_type') or '')
        desc = str(it.get('description') or '').strip()
        updated = str(it.get('updated') or '')[:10]            # when the set was last defined: a zone's bounds before that day were another definition's
        types = '|'.join(set_sports.get(zid, []))
        for z in c.get('zones') or []:
            if not isinstance(z, dict):
                continue
            rows.append({'section': 'custom_zone', 'sport_types': types, 'key': f"{set_code}:{z.get('id')}", 'value': str(z.get('name') or ''), 'unit': stream,
                         'low': z.get('start') if z.get('start') is not None else '', 'high': z.get('end') if z.get('end') is not None else '',
                         'note': f"set '{set_name}'" + (f" · defined as it stands on {updated}" if updated else '') + (f" · {desc}" if desc else '') + " · time in it per activity is in the custom zone times file"})
    for fid, it in fields_by_id.items():
        c = it['content']
        code = c.get('code')
        if not code:
            continue
        ftype = str(c.get('type') or '').lower()
        pairs = option_pairs(c.get('options')) if ftype == 'select' else []
        note = f"{ftype or 'field'} · '{it.get('name') or code}'" + (f" · options: {_option_text(pairs)}" if pairs else '') + f" · on {_FIELD_ITEM_FILES.get(it.get('type'), 'the data')} under this code"
        rows.append({'section': 'custom_field', 'sport_types': '|'.join(field_sports.get(fid, [])), 'key': str(code), 'value': str(it.get('type')), 'unit': str(c.get('units') or ''), 'note': note})
    rows += scale_rows                                          # after the custom fields: the file's sections keep their order
    # every column filled before the frame is built: a column of numbers and blanks stays as written (NaN would make
    # the numbers floats - 0.0 for a bound of 0)
    return pd.DataFrame([{c: (r[c] if r.get(c) is not None else '') for c in PROFILE_COLUMNS} for r in rows], columns=PROFILE_COLUMNS)


def custom_zone_times_frame(activities, custom_items):
    """Time in every custom zone per activity (ZONE_TIMES_COLUMNS), from the activity records' `custom_zones` with the
    names from the account's ZONES items; None when the account defines no custom zone set (no file is written then)."""
    sets = {}
    for it in custom_items or []:
        c = it.get('content') if isinstance(it, dict) and isinstance(it.get('content'), dict) else None
        if not c or it.get('type') != 'ZONES':
            continue
        code = str(c.get('code') or it.get('name') or it.get('id'))
        sets[code] = (str(it.get('name') or c.get('name') or code), str(c.get('stream_type') or ''),
                      {str(z.get('id')): str(z.get('name') or '') for z in (c.get('zones') or []) if isinstance(z, dict)})
    if not sets:
        return None
    rows = []
    for act in activities or []:
        for entry in act.get('custom_zones') or []:
            if not isinstance(entry, dict):
                continue
            code = str(entry.get('code') or '')
            set_name, stream, names = sets.get(code, (code, '', {}))
            for z in entry.get('zones') or []:
                if not isinstance(z, dict):
                    continue
                rows.append({'activity_id': act.get('id'), 'start_date_local': act.get('start_date_local'), 'type': act.get('type'), 'set_code': code, 'set_name': set_name,
                             'stream': stream, 'zone_id': z.get('id'), 'zone_name': names.get(str(z.get('id')), ''), 'low': z.get('start'), 'high': z.get('end'), 'secs': z.get('secs')})
    df = pd.DataFrame(rows, columns=ZONE_TIMES_COLUMNS)
    if len(df):
        df['start_date_local'] = pd.to_datetime(df['start_date_local'], errors='coerce')
        df = df.sort_values(['start_date_local', 'set_code'], ascending=[False, True], kind='stable')
    return df


CODES_COLUMNS = ['id', 'code', 'tone', 'quote', 'status', 'coder', 'codebook_version', 'direction', 'basis', 'about', 'day']   # as the app writes the codes file (analyst/context.py)


def dataset_columns(user_dir, folder):
    """The columns of each window file a load writes from the athlete's store, by file prefix (2026-10-29: the dialog
    shows every dataset's columns, not only those the store's records happen to carry): made the way a load makes the
    files, over what the store holds - the summary over the activity list's entries with the account's activity fields,
    the wellness file over the log's days; the laps file's columns are its fixed ones plus the account's interval fields
    under their codes; the context, plan, codes, profile and zones files have fixed columns (the zones file only when
    the account defines a custom zone set)."""
    st = Store(user_dir, folder)
    snap = st.newest_profile()
    custom = (snap[1] if snap else {}).get('custom_items') or []
    out = {}
    try:
        entries = st.feed('entries').within('0000-00-00', '9999-99-99', mark_used=False)
        if entries:
            out['activity_summary'] = [str(c) for c in create_activity_summary(entries, field_definitions(custom, 'ACTIVITY_FIELD')).columns]
        if any(r.get('laps_fetched') for r in st.manifest().values()):
            cols = list(process_interval_data({'icu_intervals': [{}]}, 0)[0])
            for code, (_name, ftype, pairs) in field_definitions(custom, 'INTERVAL_FIELD').items():
                cols.append(code)
                if ftype == 'select' and any(_num(v) is not None for v, _t in pairs):
                    cols.append(f'{code}_value')
            out['activity_intervals'] = cols
        days = st.feed('wellness').within('0000-00-00', '9999-99-99', mark_used=False)
        if days:
            out['wellness_data'] = [str(c) for c in wellness_frame(days, fields=field_definitions(custom, 'INPUT_FIELD')).columns]
    except Exception as e:                                  # noqa: BLE001 - the dialog shows what could be made
        log_info(f"the columns of {folder} could not all be made: {e}")
    out.update({'context_notes': list(CONTEXT_COLUMNS), 'planned_workouts': list(PLAN_COLUMNS), 'context_codes': list(CODES_COLUMNS), 'rider_profile': list(PROFILE_COLUMNS),
                'custom_zone_times': list(ZONE_TIMES_COLUMNS) if any(isinstance(it, dict) and it.get('type') == 'ZONES' for it in custom) else []})
    return out


def save_aux_dataset(df, dataset_type, user_id, start_date, end_date, subdir=''):
    """Save auxiliary dataset to filesystem. With `subdir` - the load's folder: the subject's views/, <source>/<athlete
    id>/views (2026-10-29), the mark of the key that loaded it before the subject was known (2026-10-11) - the file
    goes under datasets/<user>/<subdir>/, so two subjects' loads of the same window do not overwrite each other; the
    same window asked twice writes the same file once."""
    
    # Create user-specific directory
    executor_datasets_dir = os.path.join('datasets', user_id, subdir) if subdir else os.path.join('datasets', user_id)
    os.makedirs(executor_datasets_dir, exist_ok=True)
    
    # Create descriptive filename - simplified format
    date_range = f"{start_date.replace('-', '')}_to_{end_date.replace('-', '')}"
    
    # Map dataset types to cleaner names
    type_mapping = {
        'summary': 'activity_summary',
        'wellness': 'wellness_data',
        'intervals': 'activity_intervals',
        'context': 'context_notes',             # the passages (2026-10-13, docs/CONTEXT_DESIGN.md)
        'codes': 'context_codes',               # the model's reading of them, written by the app
        'plan': 'planned_workouts',             # the prescription: the calendar's planned workouts with their numbers and steps (2026-10-15)
        'rider': 'rider_profile',               # the settings the data is read against (2026-10-16, docs/RIDER_PROFILE_DESIGN.md)
        'zones': 'custom_zone_times'            # time in the account's custom zones per activity, written beside the profile when any are defined
    }
    clean_type = type_mapping.get(dataset_type, dataset_type)
    
    filename = f"{clean_type}_{date_range}.csv"
    
    filepath = os.path.join(executor_datasets_dir, filename)
    
    # Save DataFrame
    df.to_csv(filepath, index=False)
    
    return filepath

### Endura API

@app.route('/endura/get_races', methods=['GET'])
def endura_get_races():
    """Get list of races from Endura API"""
    api_key = request.headers.get('X-API-Key')
    
    if not api_key:
        return jsonify({'error': 'No API key provided'}), 401
    
    try:
        log_info("Fetching races from Endura")
        
        response = requests.get(
            'https://team-hub.co.uk/endura_api/getraces',
            headers={'Authorization': f'Bearer {api_key}'},
            timeout=10
        )
        
        if response.status_code == 401:
            return jsonify({'error': 'Invalid API key'}), 401
        
        response.raise_for_status()
        races = response.json()
        
        log_info(f"Retrieved {len(races)} races from Endura")
        
        return jsonify({'races': races}), 200
        
    except requests.exceptions.RequestException as e:
        log_info(f"Error fetching races from Endura: {str(e)}")
        return jsonify({'error': f'Failed to fetch races: {str(e)}'}), 500


@app.route('/endura/load_race_data', methods=['POST'])
def endura_load_race_data():
    """Fetch and process Endura race data"""
    data = request.json
    
    api_key = data.get('api_key')
    df_id = data.get('df_id')
    race_id = data.get('race_id')
    aux_datasets = data.get('aux_datasets', ['profile'])
    user_id = data.get('user_id', 'default')
    
    if not all([api_key, df_id, race_id]):
        return jsonify({'error': 'Missing required parameters'}), 400
    
    try:
        log_info(f"Fetching Endura data for race_id: {race_id}")
        
        # Fetch race data from Endura
        response = requests.get(
            f'https://team-hub.co.uk/endura_api/getracedata?raceid={race_id}',
            headers={'Authorization': f'Bearer {api_key}'},
            timeout=30
        )
        
        if response.status_code == 401:
            return jsonify({'error': 'Invalid API key'}), 401
            
        response.raise_for_status()
        
        race_data = response.json()
        
        # Process primary data
        primary_records = []
        for record in race_data.get('primary_data', []):
            # Rename euid to athlete_id
            if 'euid' in record:
                record['athlete_id'] = record.pop('euid')
            primary_records.append(record)
        
        # Create DataFrame from primary data
        primary_df = pd.DataFrame(primary_records)
        
        # Remove columns that are all zeros, nulls, or 0.0
        if not primary_df.empty:
            # Identify columns to drop
            cols_to_drop = []
            for col in primary_df.columns:
                if col in ['athlete_id', 'timestamp']:  # Never drop these key columns
                    continue
                    
                # Check if column contains only 0, 0.0, or null values
                unique_vals = primary_df[col].dropna().unique()
                if len(unique_vals) == 0:  # All nulls
                    cols_to_drop.append(col)
                elif len(unique_vals) == 1 and unique_vals[0] in [0, 0.0]:  # All zeros
                    cols_to_drop.append(col)
                elif all(v in [0, 0.0] for v in unique_vals):  # Mix of 0 and 0.0
                    cols_to_drop.append(col)
            
            if cols_to_drop:
                log_info(f"Dropping {len(cols_to_drop)} columns with no useful data: {cols_to_drop[:5]}...")  # Log first 5
                primary_df = primary_df.drop(columns=cols_to_drop)
            
            # Reorder columns: athlete_id first, timestamp second, then others
            cols = primary_df.columns.tolist()
            ordered_cols = []
            
            # Add athlete_id first
            if 'athlete_id' in cols:
                ordered_cols.append('athlete_id')
                cols.remove('athlete_id')
            
            # Add timestamp second
            if 'timestamp' in cols:
                ordered_cols.append('timestamp')
                cols.remove('timestamp')
            
            # Add remaining columns
            ordered_cols.extend(sorted(cols))  # Sort remaining for consistency
            
            primary_df = primary_df[ordered_cols]
            
            # Sort by athlete_id and timestamp
            if 'athlete_id' in primary_df.columns and 'timestamp' in primary_df.columns:
                primary_df = primary_df.sort_values(['athlete_id', 'timestamp'])
        
        # Add metadata for caching
        metadata = {
            'source': 'endura',
            'race_id': race_id,
            'race_title': race_data.get('race_title', 'Unknown Race'),
            'race_date': race_data.get('race_date', 'Unknown Date'),
            'athletes_count': primary_df['athlete_id'].nunique() if 'athlete_id' in primary_df.columns else 0
        }
        
        # Cache the primary DataFrame
        df_cache.put(df_id, primary_df, metadata)
        
        # Process auxiliary datasets
        executor_datasets_dir = os.path.join('datasets', user_id)
        os.makedirs(executor_datasets_dir, exist_ok=True)
        
        aux_filepaths = []
        
        # Process profile data (always included)
        if 'profile' in aux_datasets and 'profile_data' in race_data:
            profile_records = []
            for record in race_data.get('profile_data', []):
                if 'euid' in record:
                    record['athlete_id'] = record.pop('euid')
                profile_records.append(record)
            
            if profile_records:
                profile_df = pd.DataFrame(profile_records)
                
                # Reorder columns: athlete_id first
                if 'athlete_id' in profile_df.columns:
                    cols = profile_df.columns.tolist()
                    cols.remove('athlete_id')
                    profile_df = profile_df[['athlete_id'] + cols]
                
                profile_path = os.path.join(executor_datasets_dir, f'athlete_profiles_race_{race_id}.csv')
                profile_df.to_csv(profile_path, index=False)
                aux_filepaths.append(profile_path)
        
        # Process turns
        if 'turns' in aux_datasets and 'turns' in race_data:
            turns_df = pd.DataFrame(race_data['turns'])
            
            # Reorder columns: turn_turn_name first, turn_time second
            if not turns_df.empty:
                cols = turns_df.columns.tolist()
                ordered_cols = []
                
                # Add turn_turn_name first
                if 'turn_turn_name' in cols:
                    ordered_cols.append('turn_turn_name')
                    cols.remove('turn_turn_name')
                
                # Add turn_time second
                if 'turn_time' in cols:
                    ordered_cols.append('turn_time')
                    cols.remove('turn_time')
                
                # Add remaining columns
                ordered_cols.extend(cols)
                
                turns_df = turns_df[ordered_cols]
            
            turns_path = os.path.join(executor_datasets_dir, f'race_turns_race_{race_id}.csv')
            turns_df.to_csv(turns_path, index=False)
            aux_filepaths.append(turns_path)
        
        # Process climbs (already good as is)
        if 'climbs' in aux_datasets and 'climbs' in race_data:
            climbs_df = pd.DataFrame(race_data['climbs'])
            climbs_path = os.path.join(executor_datasets_dir, f'race_climbs_race_{race_id}.csv')
            climbs_df.to_csv(climbs_path, index=False)
            aux_filepaths.append(climbs_path)
        
        # Process waymarkers (already good as is)
        if 'waymarkers' in aux_datasets and 'waymarkers' in race_data:
            waymarkers_df = pd.DataFrame(race_data['waymarkers'])
            waymarkers_path = os.path.join(executor_datasets_dir, f'race_waymarkers_race_{race_id}.csv')
            waymarkers_df.to_csv(waymarkers_path, index=False)
            aux_filepaths.append(waymarkers_path)
        
        log_info(f"Endura data processed successfully: {primary_df.shape}, {len(cols_to_drop) if 'cols_to_drop' in locals() else 0} empty columns removed")
        
        return jsonify({
            'df_id': df_id,
            'shape': list(primary_df.shape),
            'columns': primary_df.columns.tolist(),
            'aux_datasets': aux_filepaths,
            'race_title': race_data.get('race_title', 'Unknown Race')
        }), 200
        
    except requests.exceptions.RequestException as e:
        log_info(f"Error fetching Endura data: {str(e)}")
        return jsonify({'error': f'Failed to fetch Endura data: {str(e)}'}), 500
    except Exception as e:
        log_info(f"Error processing Endura data: {str(e)}")
        return jsonify({'error': f'Failed to process data: {str(e)}'}), 500
    
#### HELPER FUNCTIONS ####

def serialize_df(df):
    buffer = io.BytesIO()
    pq.write_table(pa.Table.from_pandas(df), buffer)
    compressed = zlib.compress(buffer.getvalue())
    return base64.b64encode(compressed).decode('utf-8')

def deserialize_df(df_str):
    decompressed = zlib.decompress(base64.b64decode(df_str))
    buffer = io.BytesIO(decompressed)
    return pq.read_table(buffer).to_pandas()

def filter_exec_traceback(code, patch_code, full_traceback, exception_type, exception_value):
    # Calculate offset from monkey patch
    patch_offset = len(patch_code.split('\n')) - 1
    
    # Split the full traceback and code into lines
    tb_lines = full_traceback.split('\n')
    code_lines = code.split('\n')
    
    # Find the line numbers from traceback and adjust for patch offset
    error_lines = []
    for line in tb_lines:
        if '<string>' in line:
            line_num = int(line.split(', line ')[1].split(',')[0]) - patch_offset
            error_lines.append(line_num)
    
    if error_lines:
        actual_error_line = error_lines[0]
        
        # Get the relevant code snippet for context
        start_line = max(0, actual_error_line - 3)
        end_line = min(len(code_lines), actual_error_line + 2)
        relevant_code = []
        for i, line in enumerate(code_lines[start_line:end_line], start=start_line+1):
            if i == actual_error_line:
                relevant_code.append(f"{i}: --> {line}")
            else:
                relevant_code.append(f"{i}:     {line}")
        relevant_code = '\n'.join(relevant_code)
        
        filtered_traceback = f"Error occurred in the following code snippet:\n\n{relevant_code}\n\n"
        filtered_traceback += f"Error on line {actual_error_line}:\n"
        filtered_traceback += f"{exception_type}: {exception_value}\n\n"
        
        filtered_traceback += "Traceback (most recent call last):\n"
        
        # Group traceback lines
        traceback_groups = []
        current_group = []
        for line in tb_lines:
            if '<string>' in line or exception_type in line:
                if current_group and 'File "<string>"' in current_group[0]:
                    traceback_groups.append(current_group)
                current_group = [line]
            elif current_group:
                current_group.append(line)
        if current_group:
            traceback_groups.append(current_group)
        
        # Process groups adjusting line numbers
        for group in traceback_groups:
            for line in group:
                if '<string>' in line:
                    original_line_num = int(line.split(', line ')[1].split(',')[0])
                    adjusted_line_num = original_line_num - patch_offset
                    # Replace the line number in the traceback
                    line = line.replace(f'line {original_line_num}', f'line {adjusted_line_num}')
                    filtered_traceback += line + '\n'
                    if 0 <= adjusted_line_num - 1 < len(code_lines):
                        filtered_traceback += "    " + code_lines[adjusted_line_num - 1].strip() + '\n'
                elif exception_type in line and 'raise' in line:
                    filtered_traceback += "    " + line + '\n'
        
        if not filtered_traceback.strip().endswith(str(exception_value)):
            filtered_traceback += f"{exception_type}: {exception_value}\n"
    else:
        filtered_traceback = full_traceback
    
    # Truncate to 1000 characters
    if len(filtered_traceback) > 1000:
        filtered_traceback = filtered_traceback[:1000] + f"\n[...] (truncated to 1000 characters)\n"

    return filtered_traceback

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint for container monitoring"""
    try:
        # Basic health checks without complex path operations
        current_time = datetime.now().isoformat()
        
        # Simple test to verify pandas is working
        import pandas as pd
        import numpy as np
        test_df = pd.DataFrame({'test': [1, 2, 3]})
        test_result = len(test_df) == 3
        
        # Check if we can access basic directories
        app_dir_exists = os.path.exists('/app')
        
        # Get actual container RAM allocation
        total_ram_gb = get_container_ram_gb()
        
        return jsonify({
            'status': 'healthy',
            'build': EXECUTOR_BUILD,
            'timestamp': current_time,
            'cache_size': len(df_cache.cache),
            'test_passed': test_result,
            'app_directory': app_dir_exists,
            'ram_gb': total_ram_gb,  # Add this line
            'kernel_service': KERNEL_SERVICE,
            'sandbox': _sandbox_facts(),           # the box as seen from inside, for the reach report (2026-10-28)
            'libraries': {
                'pandas': pd.__version__,
                'numpy': np.__version__
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'unhealthy',
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 503

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)